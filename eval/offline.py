"""Run the evaluation's LLM steps without the API: every model call becomes a task in a file, answered by another agent.

Two phases per stage:
  emit     does all the non-LLM work and writes the model calls as tasks to data/private/llm_tasks/<stage>/tasks.jsonl
           (what consume needs besides the answers goes to state.json in the same directory; workers never read it)
  consume  reads data/private/llm_tasks/<stage>/answers*.jsonl and finishes the stage exactly as if the API had answered.
           A missing or invalid answer never crashes it: the item it belongs to is skipped (or marked) and listed.

  .venv/bin/python eval/offline.py emit <stage> [options]
  .venv/bin/python eval/offline.py consume <stage> [--partial]
  .venv/bin/python eval/offline.py status
  .venv/bin/python eval/offline.py show --tasks <tasks.jsonl> --i N            (for workers: one task, readably)
  .venv/bin/python eval/offline.py put --out <answers shard> --task-id X --json '<answer>' | --file <path> | (stdin)

Stages, in the order they can run (the consistency stages chain: each emit reads the previous consume's output):
  heldout_judge   LLM-judge baseline on a fixed sample of held-out deals (--sample 30 --split test)
  heldout_rag     RAG baseline: retrieval runs here, the rerank of the top 50 is the task
  heldout_web     llm_web baseline: the worker searches the web itself
  heldout_agent   agent baseline: the worker runs read-only SQL itself (eval/sql_ro.py) and may search the web
  casestudy       data-room case studies on the main database: non-LLM systems run here; tasks for llm_judge, rag,
                  llm_web, agent per slot and the full pipeline's written rationales (top 8 per slot)
  restrictions_judge   the LLM judge's three answers per stress-test deal (solver and SQL parts run here)
  consistency_reword -> consistency_intake -> consistency_judge

Answers: one line per task, {"task_id": ..., "answer": {...}}, in answers.jsonl or shards answers_<n>.jsonl. All shards
are read; for a task, the last valid line wins. Answers are validated against the task's schema (pydantic).

OFFLINE_SCRATCH=1 writes tasks, answers, results, top lists and case-study runs under data/private/offline_scratch/
instead (for tests); inputs are still read from the real places.
"""
import argparse, csv, glob, json, os, re, shutil, sys, time
from typing import Optional
from pydantic import BaseModel, Field, ValidationError

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MAIN_STAGES = ("casestudy", "consistency_reword", "consistency_intake", "consistency_judge")
EVAL_STAGES = ("heldout_judge", "heldout_rag", "heldout_web", "heldout_agent", "restrictions_judge")
STAGES = EVAL_STAGES[:4] + ("casestudy", "restrictions_judge") + MAIN_STAGES[1:]
MODEL_LABEL = os.environ.get("OFFLINE_MODEL", "claude-code-subagent")     # recorded as rationale_by for offline rationales
AGENT_QUERY_BUDGET = 12


def _scratch():
    s = os.environ.get("OFFLINE_SCRATCH") or None
    if s:
        s = os.path.join(ROOT, "data", "private", "offline_scratch") if s == "1" else os.path.abspath(s)
    return s


SCRATCH = _scratch()
BASE = os.path.join(SCRATCH or os.path.join(ROOT, "data", "private"), "llm_tasks")
SQL_LOG = os.path.join(BASE, "sql_log")


def stage_dir(stage):
    return os.path.join(BASE, stage)


def safe(task_id):
    return re.sub(r"[^A-Za-z0-9_.-]+", "__", task_id)


# ---------------------------------------------------------------- answer schemas
class Reword(BaseModel):
    text: str = Field(description="The rewritten brief, and nothing else.")


class WebItem(BaseModel):
    name: str = Field(description="The institution's full official name.")
    reason: str = Field(description="One or two sentences: why it fits, from what you found.")


class WebAnswer(BaseModel):
    items: list[WebItem] = Field(description="The JSON array the system prompt asks for (up to 25, best first).")
    searches: list[str] = Field(description="Every web search query you ran, in order.")
    urls: list[str] = Field(description="Every URL you opened or whose search result you relied on.")
    evidence: str = Field(description="Verbatim excerpts (snippets, page text) of the search results and pages you read "
                                      "that the ranking relies on; up to about 8000 characters.")


class AgentItem(BaseModel):
    canonical_id: Optional[str] = Field(None, description="The provider's canonical_id from gaia.provider.")
    name: Optional[str] = Field(None, description="The provider's name.")
    reason: str = Field(description="One or two sentences: why it fits, citing what the database or the web showed.")


class AgentAnswer(BaseModel):
    items: list[AgentItem] = Field(description="The JSON array the system prompt asks for (up to 25, best first).")
    sql_queries: list[str] = Field(description="Every SQL query you ran through eval/sql_ro.py, in order.")
    searches: list[str] = Field(description="Every web search query you ran, in order (empty if none).")
    urls: list[str] = Field(description="Every URL you opened or relied on (empty if none).")
    evidence: str = Field(description="Verbatim excerpts of web results you relied on (SQL results are logged by the "
                                      "wrapper; no need to copy them); empty if no web search.")


def _load(kind):
    sys.path.insert(0, ROOT); sys.path.insert(0, HERE)
    if kind == "judge":
        from capstack.pipeline import Judgement as M
    elif kind == "explain":
        from capstack.explain import Rationales as M
    elif kind == "intake":
        from capstack.intake import DealIntake as M
    elif kind == "rag_rerank":
        from baselines import Rerank as M      # constructs an API client; it is never called
    else:
        M = {"web": WebAnswer, "agent": AgentAnswer, "reword": Reword}[kind]
    return M


class _Models(dict):
    """kind -> pydantic model of the answer: the API steps' own output models wherever the API call had one.
    Loaded on first use (a worker's `put` imports only the one it needs); ["_schema"][kind] is its JSON schema."""
    def __missing__(self, kind):
        if kind == "_schema":
            v = _Schemas()
        else:
            v = _load(kind)
        self[kind] = v
        return v


class _Schemas(dict):
    def __missing__(self, kind):
        self[kind] = v = _MODELS[kind].model_json_schema()
        return v


_MODELS = _Models()


def models():
    return _MODELS


NOTES = {
    "judge": "Answer with one JSON object: verdict, score (0 to 1), rationale.",
    "rag_rerank": "Answer with one JSON object {\"ranking\": [{\"doc\": <record number>, \"reason\": \"...\"}, ...]}: every record number once, best first.",
    "web": "The system prompt asks for a JSON array; put that array in `items`, and also report `searches`, `urls` and `evidence` (verbatim excerpts of what you read).",
    "agent": "The system prompt asks for a JSON array; put that array in `items`, and also report `sql_queries`, `searches`, `urls` and `evidence`. "
             "Your only database tool is the command under SQL COMMAND (it stands for run_sql).",
    "explain": "Answer with one JSON object {\"items\": [{\"canonical_id\": ..., \"rationale\": ...}, ...]}: one item per provider in the input, canonical_id copied exactly.",
    "intake": "Answer with one JSON object in the schema below (a DealIntake). Copy every quote verbatim from the brief.",
    "reword": "The API returned plain text here; put the rewritten brief in `text`.",
}
WEB_RULES = ("Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. "
             "Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA "
             "or any person's name in a query.")


def agent_rules(task_id, db, hide):
    alias = "eval" if db.endswith("_eval") else "main"
    cmd = f'.venv/bin/python eval/sql_ro.py --db {alias} --task "{task_id}"' + (f' --hide "{"|".join(hide)}"' if hide else "") + ' "<one SQL query>"'
    rules = (f"Tools: run_sql = the SQL COMMAND below (read-only, database {db}; returns up to 200 rows as JSON, 10-second timeout), "
             f"at most {AGENT_QUERY_BUDGET} queries for this task (the wrapper counts them and refuses more), plus web search "
             "(at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available "
             "and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, "
             "track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, "
             "countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.")
    return rules, cmd


def make_task(task_id, kind, system, user, tools="none", **extra):
    return {"task_id": task_id, "kind": kind, "system": system, "user": user,
            "answer_schema": models()["_schema"][kind], "tools": tools, "answer_note": NOTES[kind], **extra}


# ---------------------------------------------------------------- task files, answers
WORKER_MD = """# Worker instructions: answering offline LLM tasks

You stand in for the language model in one step of an evaluation. Each task is one model call the evaluation would have
sent to the API. Your answer is used exactly as the API's answer would have been, so answer as that model, not as an
assistant talking to a person.

The orchestrator gives you: `--tasks <tasks.jsonl> --from i --to j --out <answers shard>`.
Answer tasks i, i+1, ..., j-1 (0-based; j is not included). Run every command from the repository root.

## For each task N from i to j-1

1. Read it:
   `.venv/bin/python eval/offline.py show --tasks <tasks.jsonl> --i N`
   Do not open tasks.jsonl itself; `show` prints one task: its id, kind, tools, the SYSTEM prompt, the USER input,
   what the answer must look like (ANSWER) and its JSON schema.
2. Act as the model: SYSTEM is your instructions, USER is the input. Follow TOOL RULES if the task has them.
3. Produce ONLY what ANSWER and the schema ask for: one JSON object, no prose around it.
4. Save it at once, before starting the next task:
   `.venv/bin/python eval/offline.py put --out <answers shard> --task-id '<task_id>' --file <answer.json>`
   Write the answer JSON to a file in your scratchpad first (or pass it inline with `--json '<answer>'` when it has no
   single quotes). `put` checks the schema and appends one line to the shard. If it prints ERROR, fix the answer and
   run `put` again; the last valid line for a task wins.
5. Move on. Answer every task independently, as a fresh call would: do not carry over judgements, names or wording from
   other tasks, and do not try to keep answers consistent across tasks (some tasks are deliberately identical repeats).

## Tools, by the task's `tools` field

- `none`: no tools at all except `offline.py show` and `offline.py put` (and writing your answer file). No web search,
  no database, no reading any other file. Use only the task text and, where the system prompt allows it, what you know.
- `web`: web search and web fetch are allowed (at most 5 searches and 3 page fetches per task). No database, no files.
  Search only for institutions, instruments, countries, sectors and deal terms. Never put the words Hyfin or GAIA, or
  any person's name, in a query. Report every query, the URLs you used and verbatim excerpts in the answer.
- `sql+web`: as `web`, plus the database through the exact SQL COMMAND the task prints (eval/sql_ro.py, which logs each
  query and enforces read-only access, the blocked tables and the 12-query budget for that task_id). Replace only the
  final "<one SQL query>" argument. Never reach the database any other way: no psql, no docker, no Python, no other
  database name, and never drop `--task` or `--hide` from the command.

## Never read

eval/results/, eval/results_archive/, data/private/heldout_top*/, data/private/grading/ (and its _key.json),
any heldout_deals.csv, data/private/eval_datarooms/ (case-study runs, known_providers.csv), any answers*.jsonl
(yours included, beyond what `put` prints), any state.json or result.json, data/private/llm_tasks/sql_log/, and the
evaluation code beyond running the three commands above. These hold the right answers or other systems' answers.

## When you finish

Report back briefly: the range you answered, and any task you could not answer (with the reason).
"""


def ensure_worker_md():
    p = os.path.join(BASE, "WORKER.md")
    if not os.path.exists(p):
        os.makedirs(BASE, exist_ok=True)
        open(p, "w").write(WORKER_MD)


def write_tasks(stage, tasks, state, force=False):
    d = stage_dir(stage)
    os.makedirs(d, exist_ok=True)
    old = glob.glob(os.path.join(d, "answers*.jsonl"))
    if old and not force:
        raise SystemExit(f"{stage}: answer files exist ({len(old)}); consume them, or re-emit with --force (moves them to old_<time>/)")
    logs = glob.glob(os.path.join(SQL_LOG, safe(stage + "/") + "*.jsonl"))      # SQL the agent ran for the old tasks
    if old or logs:
        keep = os.path.join(d, f"old_{time.strftime('%Y%m%d_%H%M%S')}")
        while os.path.exists(keep):
            keep += "_"
        os.makedirs(os.path.join(keep, "sql_log"))
        for p in sorted(set(old + glob.glob(os.path.join(d, "*.json*")))):
            shutil.move(p, keep)
        for p in logs:
            shutil.move(p, os.path.join(keep, "sql_log"))
    with open(os.path.join(d, "tasks.jsonl"), "w") as f:
        for t in tasks:
            f.write(json.dumps(t, default=str) + "\n")
    json.dump(state, open(os.path.join(d, "state.json"), "w"), default=str)
    ensure_worker_md()
    sizes = [len(t["system"]) + len(t["user"]) for t in tasks]
    groups = len({t.get("group") for t in tasks if t.get("group")})
    print(f"{stage}: {len(tasks)} tasks" + (f" in {groups} groups" if groups else "") +
          (f"; system+user chars mean {sum(sizes) // len(sizes)}, max {max(sizes)}" if sizes else "") +
          f"\n  -> {os.path.relpath(os.path.join(d, 'tasks.jsonl'), ROOT)}")
    blocks = []                                   # contiguous runs of one kind: [kind, tools, from, to)
    for i, t in enumerate(tasks):
        if blocks and blocks[-1][0] == t["kind"]:
            blocks[-1][3] = i + 1
        else:
            blocks.append([t["kind"], t["tools"], i, i + 1])
    if len(blocks) > 1:
        for k, tools, i, j in blocks:
            print(f"     tasks {i}-{j - 1}: {k} (tools: {tools})")


def load_tasks(path):
    return [json.loads(l) for l in open(path) if l.strip()]


def load_state(stage):
    p = os.path.join(stage_dir(stage), "state.json")
    if not os.path.exists(p):
        raise SystemExit(f"{stage}: nothing emitted yet ({os.path.relpath(p, ROOT)} missing)")
    return json.load(open(p))


def _natural(p):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", os.path.basename(p))]


def read_answers(stage, tasks=None):
    """Returns (valid {task_id: model instance}, invalid {task_id or file:line: reason}, tasks by id)."""
    d = stage_dir(stage)
    tasks = tasks or load_tasks(os.path.join(d, "tasks.jsonl"))
    by = {t["task_id"]: t for t in tasks}
    M = models()
    valid, invalid = {}, {}
    for path in sorted(glob.glob(os.path.join(d, "answers*.jsonl")), key=_natural):
        for ln, line in enumerate(open(path), 1):
            if not line.strip():
                continue
            where = f"{os.path.basename(path)}:{ln}"
            try:
                a = json.loads(line)
                tid, ans = a["task_id"], a["answer"]
            except Exception as e:
                invalid[where] = f"not a JSON line with task_id and answer ({type(e).__name__})"; continue
            if tid not in by:
                invalid[where] = f"unknown task_id {tid!r}"; continue
            try:
                valid[tid] = M[by[tid]["kind"]].model_validate(ans)
                invalid.pop(tid, None)
            except ValidationError as e:
                if tid not in valid:
                    invalid[tid] = f"{where}: " + str(e).replace("\n", " ")[:300]
    return valid, invalid, by


def report_missing(stage, tasks, valid, invalid, skipped):
    missing = [t["task_id"] for t in tasks if t["task_id"] not in valid]
    print(f"{stage}: {len(tasks)} tasks, {len(valid)} answered, {len(missing)} missing or invalid")
    for k, v in list(invalid.items())[:20]:
        print("  invalid:", k, "-", v)
    if missing:
        print("  missing:", ", ".join(missing[:30]) + (" ..." if len(missing) > 30 else ""))
    if skipped:
        print(f"  skipped because of missing answers ({len(skipped)}):", ", ".join(map(str, skipped[:30])) + (" ..." if len(skipped) > 30 else ""))


def sql_log(task_id):
    p = os.path.join(SQL_LOG, safe(task_id) + ".jsonl")
    return [json.loads(l) for l in open(p) if l.strip()] if os.path.exists(p) else []


# ---------------------------------------------------------------- shared pieces (need the database; imported per stage)
def boot(stage):
    """Point the imports at the right database before anything imports capstack.db."""
    if stage in MAIN_STAGES:
        os.environ["EVAL_USE_MAIN"] = "1"
    else:
        os.environ.pop("EVAL_USE_MAIN", None)
    sys.path.insert(0, HERE)
    import evaldb
    assert (evaldb.SCRATCH or None) == SCRATCH
    from capstack.db import connect
    with connect() as c:
        name = c.info.dbname
    if stage in MAIN_STAGES:
        assert not name.endswith("_eval"), name
    else:
        assert name.endswith("_eval"), f"{stage} must run on the evaluation copy, not {name}"
    return name


def retry(fn, *a, **k):
    """The local Postgres container has crashed under load; wait and retry (as eval/heldout.py does)."""
    for i in range(6):
        try:
            return fn(*a, **k)
        except Exception as e:
            if "Operational" not in type(e).__name__ or i == 5:
                raise
            print("  database error; retrying in 45 s:", str(e)[:120], flush=True)
            time.sleep(45)


def judge_emit(deal, group, tasks, judge_top=20):
    """Run the llm_judge system (SQL shortlist, top 20) with every judge call captured as a task instead of sent.
    Returns the slots: [{slot, label, cands: [{task_id, canonical_id, name, category, home_market}]}] in judging order."""
    from capstack import pipeline
    calls = []

    def capture(deal_text, slot_label, provider, mandate, client):
        calls.append((slot_label, provider, pipeline.judge_user(deal_text, slot_label, provider, mandate)))
        return None, None
    saved = pipeline.llm_judge
    pipeline.llm_judge = capture
    try:
        res = retry(pipeline.run, deal=deal, system="llm_judge", config={"judge_top": judge_top}, top_k=300,
                    llm_explain=False, commit=False)
    finally:
        pipeline.llm_judge = saved
    slots = [{"slot": s["slot"], "label": s["label"], "cands": []} for s in res["slots"]]
    by_label = {s["label"]: (i, s) for i, s in enumerate(slots)}
    for label, prov, user in calls:
        i, s = by_label[label]
        tid = f"{group}/{i}/{len(s['cands']):02d}"
        s["cands"].append({"task_id": tid, "canonical_id": prov["canonical_id"], "name": prov.get("name"),
                           "category": prov.get("category"), "home_market": prov.get("home_market")})
        tasks.append(make_task(tid, "judge", pipeline.JUDGE_SYSTEM, user, group=group))
    return slots, res


def judge_slot(s, valid):
    """Rebuild one llm_judge slot as pipeline.run returns it. Returns (slot result, missing task ids)."""
    from capstack import verdict as V
    results, missing = [], []
    for c in s["cands"]:
        j = valid.get(c["task_id"])
        if j is None:
            missing.append(c["task_id"]); continue
        results.append({"canonical_id": c["canonical_id"], "verdict": j.verdict, "score": round(float(j.score), 4),
                        "n_assumptions": 0, "assumptions": [], "pivotal": [], "fields": {}, "restrictions": [],
                        "rationale": j.rationale,
                        "provider": {k: c.get(k) for k in ("canonical_id", "name", "category", "home_market")}})
    results.sort(key=lambda x: (V.VERDICT_ORDER[x["verdict"]], -x["score"]))     # as pipeline.run (a stable sort)
    counts = {}
    for i, r in enumerate(results, 1):
        r["rank"] = i
        counts[r["verdict"] or "ranked"] = counts.get(r["verdict"] or "ranked", 0) + 1
    return {"slot": s["slot"], "label": s["label"], "judged": len(results), "counts": counts, "results": results}, missing


def web_result(ans, truth):
    """eval/baselines.llm_web's return value from a worker's answer."""
    import baselines as bl
    items = [i.model_dump() for i in ans.items][:25]
    ev = "\n".join([ans.evidence] + [i["reason"] for i in items] + list(ans.urls))
    return bl.finish(items, {"searches": list(dict.fromkeys(ans.searches)), "urls": list(ans.urls)[:60], "evidence": ev[:20000],
                             "leak": bl.leak_check(truth, ev)}, time.time(), "llm_web", 0.0)


def agent_result(ans, task, truth):
    """eval/baselines.agent's return value from a worker's answer and the wrapper's log of the SQL it ran."""
    import baselines as bl
    log = sql_log(task["task_id"])
    if log:
        sql = [(e["query"], e["result"]) for e in log]
    else:                      # the worker did not log through --task: re-run what it says it ran (same wrapper rules)
        bl.HIDE = [h.lower() for h in task.get("hide") or []]
        sql = [(q, bl.run_sql(q)) for q in ans.sql_queries[:AGENT_QUERY_BUDGET]]
        bl.HIDE = []
    corpus = [json.dumps(res, default=str)[:15000] for _, res in sql]
    items = [i.model_dump() for i in ans.items][:25]
    ev = "\n".join(corpus + [ans.evidence] + [i["reason"] for i in items] + list(ans.urls))
    searches = ["sql: " + q[:600] for q, _ in sql] + ["web: " + json.dumps({"query": s})[:300] for s in ans.searches]
    r = bl.finish(items, {"searches": list(dict.fromkeys(searches)), "urls": list(ans.urls)[:60], "evidence": ev[:20000],
                          "leak": bl.leak_check(truth, ev), "turns": len(sql), "sql_logged": bool(log)}, time.time(), "agent", 0.0)
    return r


# ---------------------------------------------------------------- held-out deals
def _heldout_deals(a):
    import heldout
    ds = heldout.deals()
    return heldout.sample_ids(ds, a.split, a.sample) if a.sample else [d for d in ds if a.split is None or heldout.split_of(d) == a.split]


def _upsert_ranks(rows):
    import heldout
    keys = {(r[0], r[1]) for r in rows}
    old = list(csv.reader(open(heldout.OUT))) if os.path.exists(heldout.OUT) else [heldout.COLS]
    keep = [old[0]] + [r for r in old[1:] if (r[0], r[1]) not in keys]
    with open(heldout.OUT, "w", newline="") as f:
        csv.writer(f).writerows(keep + rows)


def _upsert_tops(tops, system):
    import heldout
    os.makedirs(heldout.TOPDIR, exist_ok=True)
    p = os.path.join(heldout.TOPDIR, f"{system}.jsonl")
    ids = {str(t["deal_history_id"]) for t in tops}
    old = [l for l in open(p) if l.strip() and str(json.loads(l)["deal_history_id"]) not in ids] if os.path.exists(p) else []
    with open(p, "w") as f:
        f.writelines(old)
        for t in tops:
            f.write(json.dumps(t, default=str) + "\n")


def emit_heldout(stage, a):
    import heldout
    ds = _heldout_deals(a)
    tasks, state = [], {"deals": {}}
    for n, d in enumerate(ds, 1):
        did = d["deal_history_id"]
        deal = heldout.as_deal(d)
        slot = deal["slots"][0]
        if stage == "heldout_judge":
            slots, _ = judge_emit(deal, f"{stage}/{did}", tasks)
            state["deals"][did] = {"slots": slots}
        else:
            import baselines as bl
            tid = f"{stage}/{did}"
            if stage == "heldout_rag":
                prep = bl.rag_prepare(deal, slot, truth=heldout.truth_of(d))
                tasks.append(make_task(tid, "rag_rerank", bl.RERANK_SYS, prep["user"]))
                state["deals"][did] = {"task_id": tid, "prep": prep}
            elif stage == "heldout_web":
                tasks.append(make_task(tid, "web", bl.WEB_SYS, bl.user_text(deal, slot), tools="web", tool_rules=WEB_RULES))
                state["deals"][did] = {"task_id": tid}
            else:
                from capstack.db import connect
                with connect() as c:
                    db = c.info.dbname
                rules, cmd = agent_rules(tid, db, [])
                tasks.append(make_task(tid, "agent", bl.AGENT_SYS, bl.user_text(deal, slot), tools="sql+web", db=db, hide=[],
                                       tool_rules=rules, sql_command=cmd, query_budget=AGENT_QUERY_BUDGET))
                state["deals"][did] = {"task_id": tid}
        if n % 10 == 0:
            print(" ", n, "/", len(ds), flush=True)
    write_tasks(stage, tasks, state, a.force)


def consume_heldout(stage, a):
    import heldout
    state = load_state(stage)
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, by = read_answers(stage, tasks)
    deals = {d["deal_history_id"]: d for d in heldout.deals()}
    system = {"heldout_judge": "llm_judge", "heldout_rag": "rag", "heldout_web": "llm_web", "heldout_agent": "agent"}[stage]
    rows, tops, skipped = [], [], []
    for did, st in state["deals"].items():
        d = deals.get(did)
        if d is None:
            skipped.append(f"{did} (not in heldout_deals.csv: the held-out set changed since emit)"); continue
        if stage == "heldout_judge":
            res, missing = judge_slot(st["slots"][0], valid)
            results = res["results"]
            if (missing and not a.partial) or not results:     # no answer at all for a deal is not a miss: leave it out
                skipped.append(did); continue
            hit = next((r for r in results if r["canonical_id"] == d["investor_id"]), None)
            rows.append([did, system, hit["rank"] if hit else "", len(results), (hit or {}).get("verdict") or "", 0])
            tops.append({"deal_history_id": did, "system": system, "rank": rows[-1][2], "offline": True,
                         "top": [{"canonical_id": r["canonical_id"], "name": r["provider"].get("name"), "verdict": r.get("verdict"),
                                  "reason": r.get("rationale") or ""} for r in results[:20]]})
            continue
        ans = valid.get(st["task_id"])
        if ans is None:
            skipped.append(did); continue
        import baselines as bl
        if stage == "heldout_rag":
            r = bl.rag_finish(st["prep"], [(it.doc, it.reason) for it in ans.ranking], time.time(), 0.0)
        elif stage == "heldout_web":
            r = web_result(ans, heldout.truth_of(d))
        else:
            r = agent_result(ans, by[st["task_id"]], heldout.truth_of(d))
        row, top = heldout.llm_row_top(d, system, r, 20)
        row[5] = 0
        top["offline"] = True
        rows.append(row); tops.append(top)
    if rows:
        _upsert_ranks(rows)
        _upsert_tops(tops, system)
    report_missing(stage, tasks, valid, invalid, skipped)
    hits = [r for r in rows if r[2] != ""]
    print(f"{system}: wrote {len(rows)} deals to {os.path.relpath(heldout.OUT, ROOT)} and "
          f"{os.path.relpath(os.path.join(heldout.TOPDIR, system + '.jsonl'), ROOT)}; true investor ranked in "
          f"{len(hits)}, top 10 in {sum(int(r[2]) <= 10 for r in hits)}"
          + (f"; leak flagged {sum(bool(t.get('leak')) for t in tops)}" if stage != "heldout_judge" else ""))


# ---------------------------------------------------------------- data-room case studies
def _priv_out():
    from evaldb import ROOT as R
    d = os.path.join(SCRATCH, "eval_datarooms") if SCRATCH else os.path.join(R, "data", "private", "eval_datarooms")
    os.makedirs(d, exist_ok=True)
    return d


def emit_casestudy(stage, a):
    import casestudy as cs, baselines as bl
    from capstack import pipeline, explain
    from capstack.db import connect
    with connect() as c:
        db = c.info.dbname
    tasks, state = [], {"runs": []}
    for path in sorted(glob.glob(os.path.join(cs.PRIV, "casestudy_run_*.json"))):
        o = json.load(open(path))
        if a.briefs and o["slug"] not in a.briefs:
            continue
        slug = o["slug"]
        brief = open(os.path.join(cs.PRIV, f"{slug}_brief.txt")).read()
        deal = json.loads(json.dumps(o["deal"]))
        if a.slots:
            deal["slots"] = deal["slots"][:a.slots]
        run_deal = dict(deal, brief=brief)            # as casestudy.run_brief: the pipeline gets the parsed deal and the brief
        st = {"slug": slug, "name": o["name"], "deal": deal, "dropped": o.get("dropped", []), "systems": {}}
        t0 = time.time()
        for sname, (system, config, top_k) in cs.SYSTEMS.items():
            if sname == "llm_judge":
                slots, res = judge_emit(run_deal, f"{stage}/{slug}/llm_judge", tasks, config["judge_top"])
                st["judge"] = slots
                continue
            # the solver is not thread-safe and the runs here are serial; llm_explain is replaced by the explain tasks
            res = retry(pipeline.run, deal=run_deal, system=system, config=config, top_k=top_k, llm_explain=False, commit=False)
            st["summary"] = res["summary"]
            st["systems"][sname] = cs.system_slots(res)
            if sname == "full":
                st["explain"] = []
                for i, s in enumerate(res["slots"]):
                    top = s["results"][:8]
                    if not top:
                        continue
                    traces = pipeline.explain_traces(top, {r["canonical_id"]: r["provider"] for r in top})
                    tid = f"{stage}/{slug}/explain/{i}"
                    tasks.append(make_task(tid, "explain", explain.SYSTEM, explain.user_content(res["summary"], s["label"], traces)))
                    st["explain"].append({"slot": s["slot"], "task_id": tid, "ids": [r["canonical_id"] for r in top]})
        hide = cs.hide_terms(o)
        st["baselines"] = {"rag": [], "llm_web": [], "agent": []}
        for i, s in enumerate(st["systems"]["full"]):
            slot = next((x for x in deal["slots"] if x["instrument"] == s["slot"]), {"instrument": s["slot"]})
            tid = f"{stage}/{slug}/rag/{i}"
            prep = bl.rag_prepare(deal, slot, brief=brief)
            tasks.append(make_task(tid, "rag_rerank", bl.RERANK_SYS, prep["user"]))
            st["baselines"]["rag"].append({"slot": s["slot"], "task_id": tid, "prep": prep})
            tid = f"{stage}/{slug}/llm_web/{i}"
            tasks.append(make_task(tid, "web", bl.WEB_SYS, bl.user_text(deal, slot, brief), tools="web", tool_rules=WEB_RULES))
            st["baselines"]["llm_web"].append({"slot": s["slot"], "task_id": tid})
            tid = f"{stage}/{slug}/agent/{i}"
            rules, cmd = agent_rules(tid, db, hide)
            tasks.append(make_task(tid, "agent", bl.AGENT_SYS, bl.user_text(deal, slot, brief), tools="sql+web", db=db, hide=hide,
                                   tool_rules=rules, sql_command=cmd, query_budget=AGENT_QUERY_BUDGET))
            st["baselines"]["agent"].append({"slot": s["slot"], "task_id": tid})
        state["runs"].append(st)
        print(f"  {slug}: {len(deal['slots'])} slots, {round(time.time() - t0)} s", flush=True)
    order = {"judge": 0, "explain": 1, "rag_rerank": 2, "web": 3, "agent": 4}     # one block per kind (and so per tools policy)
    tasks.sort(key=lambda t: order[t["kind"]])
    write_tasks(stage, tasks, state, a.force)


def consume_casestudy(stage, a):
    import casestudy as cs
    from capstack.db import connect
    state = load_state(stage)
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, by = read_answers(stage, tasks)
    out_dir = _priv_out()
    if not SCRATCH:          # keep the API-run caches once, before the first overwrite
        keep = os.path.join(out_dir, "archive_api_run")
        if not os.path.exists(keep):
            os.makedirs(keep)
            for p in glob.glob(os.path.join(out_dir, "casestudy_run*.json")) + glob.glob(os.path.join(out_dir, "casestudy_known.csv")):
                shutil.copy2(p, keep)
    skipped, runs = [], []
    for st in state["runs"]:
        slug = st["slug"]
        o = {"slug": slug, "name": st["name"], "deal": st["deal"], "dropped": st["dropped"], "summary": st["summary"], "systems": {}}
        full = json.loads(json.dumps(st["systems"]["full"]))
        for ex in st.get("explain", []):
            ans = valid.get(ex["task_id"])
            if ans is None:
                skipped.append(f"{ex['task_id']} (template rationales kept)"); continue
            texts = {r.canonical_id: r.rationale for r in ans.items}
            s = next(x for x in full if x["slot"] == ex["slot"])
            for r in s["top"]:
                if r["canonical_id"] in ex["ids"] and texts.get(r["canonical_id"]):
                    r["rationale"], r["rationale_by"] = texts[r["canonical_id"]], MODEL_LABEL
        for sname in cs.SYSTEMS:
            if sname == "full":
                o["systems"]["full"] = full
            elif sname == "llm_judge":
                res, miss = [], []
                for s in st["judge"]:
                    r, m = judge_slot(s, valid)
                    if m and not a.partial:
                        miss += m; continue
                    res.append(r)
                if miss:
                    skipped.append(f"{slug} llm_judge ({len(miss)} judge answers missing; system left out)")
                else:
                    o["systems"]["llm_judge"] = cs.system_slots({"slots": res})
            else:
                o["systems"][sname] = st["systems"][sname]
        full_slots = {s["slot"]: s for s in full}
        for name in ("llm_web", "rag", "agent"):
            slots, miss = [], []
            for b in st["baselines"][name]:
                ans = valid.get(b["task_id"])
                if ans is None:
                    miss.append(b["task_id"]); continue
                if name == "rag":
                    import baselines as bl
                    r = bl.rag_finish(b["prep"], [(it.doc, it.reason) for it in ans.ranking], time.time(), 0.0)
                elif name == "llm_web":
                    r = web_result(ans, None)
                else:
                    r = agent_result(ans, by[b["task_id"]], None)
                slots.append(cs.baseline_slot(o, full_slots[b["slot"]], name, r))
            if miss and not a.partial:
                skipped.append(f"{slug} {name} ({len(miss)} slots missing; system left out)")
            elif slots:
                o["systems"][name] = slots
        json.dump(o, open(os.path.join(out_dir, f"casestudy_run_{slug}.json"), "w"), default=str)
        runs.append(o)
        print(f"  {slug}: systems {', '.join(o['systems'])}")
    json.dump(runs, open(os.path.join(out_dir, "casestudy_runs.json"), "w"), default=str, indent=1)
    with connect() as c:
        known = cs.known_names(runs, c.cursor(), out_dir=out_dir)
    report_missing(stage, tasks, valid, invalid, skipped)
    print(f"wrote {len(runs)} case-study runs and casestudy_known.csv ({len(known)} known names) to {os.path.relpath(out_dir, ROOT)}; "
          "grade them with: .venv/bin/python eval/gpt_grading.py export")


# ---------------------------------------------------------------- restriction stress test
def emit_restrictions(stage, a):
    import restrictions as R
    from capstack import pipeline
    out, jobs = R.prepare()
    if a.limit:
        keep = {id(r) for r in out[:a.limit]}
        out = out[:a.limit]
        jobs = [j for j in jobs if id(j[0]) in keep]
    idx = {id(r): i for i, r in enumerate(out)}
    tasks, tjobs = [], []
    # repeat-major order, so contiguous slices of the file give the three repeats of one deal to different workers
    for rep in range(R.REPEATS):
        for rec, rp, dt, stx, info, mand in jobs:
            if rp != rep:
                continue
            tid = f"{stage}/{idx[id(rec)]:04d}/{rep}"
            tasks.append(make_task(tid, "judge", pipeline.JUDGE_SYSTEM, pipeline.judge_user(dt, stx, info, mand)))
            tjobs.append([idx[id(rec)], rep, tid])
    write_tasks(stage, tasks, {"rows": out, "jobs": sorted(tjobs), "skipped": R.SKIPPED}, a.force)


def consume_restrictions(stage, a):
    import restrictions as R
    state = load_state(stage)
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, _ = read_answers(stage, tasks)
    rows, missing_rows = state["rows"], set()
    for i, rep, tid in state["jobs"]:            # deal-major order: same column order as the API version
        j = valid.get(tid)
        rows[i][f"judge_verdict_{rep}"] = j.verdict if j else "missing"
        rows[i][f"judge_rationale_{rep}"] = j.rationale if j else ""
        if not j:
            missing_rows.add(i)
    R.write(rows, {"offline": True, "model": MODEL_LABEL, "answered": len(valid), "tasks": len(tasks)},
            skipped=[tuple(x) for x in state["skipped"]])
    report_missing(stage, tasks, valid, invalid, [f"row {i} (judge verdict written as 'missing')" for i in sorted(missing_rows)])


# ---------------------------------------------------------------- consistency
def _result_path(stage):
    return os.path.join(stage_dir(stage), "result.json")


def emit_reword(stage, a):
    import consistency as C
    tasks = []
    for slug in a.briefs or C.BRIEFS:
        text = open(os.path.join(C.PRIV, f"{slug}_brief.txt")).read()
        for i in (1, 2):
            tasks.append(make_task(f"{stage}/{slug}/{i}", "reword", C.REWORD, f"(Version {i})\n\n{text}"))
    write_tasks(stage, tasks, {"briefs": a.briefs or C.BRIEFS}, a.force)


def consume_reword(stage, a):
    import consistency as C
    state = load_state(stage)
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, _ = read_answers(stage, tasks)
    out, skipped = {}, []
    for slug in state["briefs"]:
        w = [valid.get(f"{stage}/{slug}/{i}") for i in (1, 2)]
        if None in w:
            skipped.append(slug); continue
        out[slug] = [open(os.path.join(C.PRIV, f"{slug}_brief.txt")).read()] + [x.text for x in w]
    json.dump(out, open(_result_path(stage), "w"), indent=1)
    report_missing(stage, tasks, valid, invalid, skipped)
    print(f"wordings for {len(out)} briefs -> {os.path.relpath(_result_path(stage), ROOT)}; next: emit consistency_intake")


def emit_intake(stage, a):
    from capstack import intake
    from capstack.db import connect, Vocab
    p = _result_path("consistency_reword")
    if not os.path.exists(p):
        raise SystemExit("consume consistency_reword first")
    wordings = json.load(open(p))
    with connect() as c:
        system = intake.system_prompt(Vocab(c.cursor()))
    tasks = []
    for slug, ws in wordings.items():
        for i, w in enumerate(ws):           # the original wording is read again too, as in eval/consistency.py
            tasks.append(make_task(f"{stage}/{slug}/{i}", "intake", system, w))
    write_tasks(stage, tasks, {"wordings": wordings}, a.force)


def consume_intake(stage, a):
    import consistency as C
    from llm import facts_to_deal, fact_set
    from capstack import intake
    from capstack.db import connect, Vocab
    state = load_state(stage)
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, _ = read_answers(stage, tasks)
    with connect() as c:
        vocab = Vocab(c.cursor())
    out, skipped = {}, []
    for slug, ws in state["wordings"].items():
        ans = [valid.get(f"{stage}/{slug}/{i}") for i in range(len(ws))]
        if None in ans:
            skipped.append(slug); continue
        parsed = []
        for w, d in zip(ws, ans):
            name, facts, dropped = intake.facts_from_intake(d, w, vocab)
            deal = facts_to_deal(name, facts)
            deal["slots"] = deal["slots"][:a.slots or C.MAX_SLOTS]
            keep = {s["instrument"] for s in deal["slots"]}
            parsed.append({"deal": deal, "facts": sorted([list(f) for f in fact_set(facts) if f[0] is None or f[0] in keep], key=str),
                           "dropped": dropped})
        out[slug] = {"wordings": ws, "parsed": parsed}
    json.dump(out, open(_result_path(stage), "w"), indent=1, default=str)
    report_missing(stage, tasks, valid, invalid, skipped)
    print(f"parsed deals for {len(out)} briefs -> {os.path.relpath(_result_path(stage), ROOT)}; next: emit consistency_judge")


def emit_cons_judge(stage, a):
    from capstack import pipeline
    p = _result_path("consistency_intake")
    if not os.path.exists(p):
        raise SystemExit("consume consistency_intake first")
    parsed = json.load(open(p))
    tasks, state = [], {"briefs": {}}
    for slug, x in parsed.items():
        variants = {"w0": x["parsed"][0]["deal"], "w1": x["parsed"][1]["deal"], "w2": x["parsed"][2]["deal"], "again": x["parsed"][0]["deal"]}
        st = {"full": {}, "judge": {}}
        for v, deal in variants.items():
            res = retry(pipeline.run, deal=deal, system="satir_verdict", config={}, top_k=300, llm_explain=False, commit=False)
            st["full"][v] = {s["slot"]: {"top10": [r["canonical_id"] for r in s["results"][:10]],
                                         "verdicts": {r["canonical_id"]: r["verdict"] for r in s["results"]}} for s in res["slots"]}
            st["judge"][v], _ = judge_emit(deal, f"{stage}/{slug}/{v}", tasks)
        state["briefs"][slug] = st
        print(f"  {slug} done", flush=True)
    write_tasks(stage, tasks, state, a.force)


def consume_cons_judge(stage, a):
    import itertools
    import consistency as C
    state = load_state(stage)
    parsed = json.load(open(_result_path("consistency_intake")))
    tasks = load_tasks(os.path.join(stage_dir(stage), "tasks.jsonl"))
    valid, invalid, _ = read_answers(stage, tasks)
    rows, skipped, words = [], [], []
    for slug, st in state["briefs"].items():
        facts = [{tuple(f) for f in p["facts"]} for p in parsed[slug]["parsed"]]
        judge, miss = {}, []
        for v, slots in st["judge"].items():
            judge[v] = {}
            for s in slots:
                r, m = judge_slot(s, valid)
                miss += m
                judge[v][s["slot"]] = {"top10": [x["canonical_id"] for x in r["results"][:10]],
                                       "verdicts": {x["canonical_id"]: x["verdict"] for x in r["results"]}}
        systems = {"full": st["full"]}
        if miss and not a.partial:
            skipped.append(f"{slug} llm_judge ({len(miss)} answers missing; rows left out)")
        else:
            systems["llm_judge"] = judge
        for sname, runs in systems.items():
            j, v, common, union = C.compare(runs["w0"], runs["again"])
            rows.append([slug, sname, "rerun", "", j, v, common, union])
            for x, y in itertools.combinations(range(3), 2):
                fa, fb = facts[x], facts[y]
                j, v, common, union = C.compare(runs[f"w{x}"], runs[f"w{y}"])
                rows.append([slug, sname, f"paraphrase {x}-{y}", round(len(fa & fb) / len(fa | fb), 3) if fa | fb else "", j, v, common, union])
        words.append({"slug": slug, "wordings": parsed[slug]["wordings"], "facts": [sorted(map(str, f)) for f in facts]})
    import evaldb
    with open(os.path.join(evaldb.OUTPUT, "consistency.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["dataroom", "system", "comparison", "fact_jaccard", "top10_jaccard", "verdict_agreement", "slots_in_common", "slots_total"])
        w.writerows(rows)
    json.dump(words, open(os.path.join(_priv_out(), "consistency_wordings.json"), "w"), indent=1)
    json.dump({"offline": True, "model": MODEL_LABEL}, open(os.path.join(evaldb.OUTPUT, "consistency_usage.json"), "w"))
    report_missing(stage, tasks, valid, invalid, skipped)
    mean = lambda xs: round(sum(xs) / len(xs), 3) if xs else None
    for sname in ("full", "llm_judge"):
        for kind in ("rerun", "paraphrase"):
            rs = [r for r in rows if r[1] == sname and r[2].startswith(kind)]
            if rs:
                print(f"{sname:<10} {kind:<10} top-10 overlap {mean([r[4] for r in rs if r[4] is not None])}  verdict agreement {mean([r[5] for r in rs if r[5] is not None])}"
                      + (f"  fact overlap {mean([r[3] for r in rs if r[3] != ''])}  same slots {sum(r[6] == r[7] for r in rs)}/{len(rs)}" if kind == "paraphrase" else ""))
    print("wrote", os.path.relpath(os.path.join(evaldb.OUTPUT, "consistency.csv"), ROOT))


EMIT = {"heldout_judge": emit_heldout, "heldout_rag": emit_heldout, "heldout_web": emit_heldout, "heldout_agent": emit_heldout,
        "casestudy": emit_casestudy, "restrictions_judge": emit_restrictions, "consistency_reword": emit_reword,
        "consistency_intake": emit_intake, "consistency_judge": emit_cons_judge}
CONSUME = {"heldout_judge": consume_heldout, "heldout_rag": consume_heldout, "heldout_web": consume_heldout, "heldout_agent": consume_heldout,
           "casestudy": consume_casestudy, "restrictions_judge": consume_restrictions, "consistency_reword": consume_reword,
           "consistency_intake": consume_intake, "consistency_judge": consume_cons_judge}


# ---------------------------------------------------------------- worker commands
def show(a):
    tasks = load_tasks(a.tasks)
    if not 0 <= a.i < len(tasks):
        raise SystemExit(f"--i must be 0..{len(tasks) - 1}")
    t = tasks[a.i]
    bar = lambda s: f"\n===== {s} " + "=" * max(0, 60 - len(s))
    print(f"TASK {a.i} of {len(tasks)} (0-based)   task_id: {t['task_id']}   kind: {t['kind']}   tools: {t['tools']}")
    if t.get("tool_rules"):
        print(bar("TOOL RULES") + "\n" + t["tool_rules"])
    if t.get("sql_command"):
        print(bar("SQL COMMAND (your run_sql tool)") + "\n" + t["sql_command"])
    print(bar("SYSTEM (your instructions)") + "\n" + t["system"])
    print(bar("USER (the input)") + "\n" + t["user"])
    print(bar("ANSWER") + "\n" + t["answer_note"] + "\nJSON schema: " + json.dumps(t["answer_schema"], separators=(",", ":")))
    print(bar("SAVE WITH") + f"\n.venv/bin/python eval/offline.py put --out <your shard> --task-id '{t['task_id']}' --file <answer.json>"
          "\n(or --json '<answer>'; put checks the schema and appends one line)")


def put(a):
    tasks_path = a.tasks or os.path.join(os.path.dirname(os.path.abspath(a.out)), "tasks.jsonl")
    if not os.path.exists(tasks_path):
        raise SystemExit(f"ERROR: no tasks file at {tasks_path} (the shard must sit next to tasks.jsonl, or pass --tasks)")
    task = next((t for t in load_tasks(tasks_path) if t["task_id"] == a.task_id), None)
    if task is None:
        raise SystemExit(f"ERROR: task_id {a.task_id!r} is not in {tasks_path}")
    raw = a.json if a.json is not None else open(a.file).read() if a.file else sys.stdin.read()
    try:
        ans = json.loads(raw)
    except json.JSONDecodeError as e:
        raise SystemExit(f"ERROR: the answer is not valid JSON: {e}")
    try:
        m = models()[task["kind"]].model_validate(ans)
    except ValidationError as e:
        raise SystemExit(f"ERROR: the answer does not match the {task['kind']} schema:\n{e}")
    with open(a.out, "a") as f:
        f.write(json.dumps({"task_id": a.task_id, "answer": m.model_dump()}) + "\n")
    print("ok", a.task_id)


def status(a):
    if not os.path.isdir(BASE):
        print("no tasks yet under", os.path.relpath(BASE, ROOT)); return
    print(f"{'stage':<22}{'tasks':>7}{'answered':>10}{'invalid':>9}{'missing':>9}  shards")
    for stage in STAGES:
        p = os.path.join(stage_dir(stage), "tasks.jsonl")
        if not os.path.exists(p):
            continue
        tasks = load_tasks(p)
        valid, invalid, _ = read_answers(stage, tasks)
        shards = len(glob.glob(os.path.join(stage_dir(stage), "answers*.jsonl")))
        print(f"{stage:<22}{len(tasks):>7}{len(valid):>10}{len(invalid):>9}{len(tasks) - len(valid):>9}  {shards}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    for cmd in ("emit", "consume"):
        p = sub.add_parser(cmd)
        p.add_argument("stage", choices=STAGES)
        p.add_argument("--sample", type=int, default=30, help="held-out stages: the first N deals of the split in md5 order (0 = all)")
        p.add_argument("--split", choices=["dev", "test"], default="test")
        p.add_argument("--all-splits", action="store_true", help="held-out stages: both halves")
        p.add_argument("--briefs", help="casestudy / consistency: comma-separated slugs (default: all)")
        p.add_argument("--slots", type=int, default=0, help="casestudy / consistency: only the first N slots of each deal (tests)")
        p.add_argument("--limit", type=int, default=0, help="restrictions_judge: only the first N stress-test deals (tests)")
        p.add_argument("--force", action="store_true", help="emit: move existing answers aside and start over")
        p.add_argument("--partial", action="store_true", help="consume: write items whose answers are incomplete too")
    p = sub.add_parser("status")
    p = sub.add_parser("show")
    p.add_argument("--tasks", required=True)
    p.add_argument("--i", type=int, required=True)
    p = sub.add_parser("put")
    p.add_argument("--out", required=True)
    p.add_argument("--task-id", required=True)
    p.add_argument("--json")
    p.add_argument("--file")
    p.add_argument("--tasks")
    a = ap.parse_args()
    if a.cmd in ("emit", "consume"):
        a.briefs = a.briefs.split(",") if a.briefs else None
        if a.all_splits:
            a.split = None
        boot(a.stage)
        (EMIT if a.cmd == "emit" else CONSUME)[a.stage](a.stage, a)
    else:
        {"status": status, "show": show, "put": put}[a.cmd](a)


if __name__ == "__main__":
    main()
