"""Batch form of the offline worker protocol (eval/offline.py): one read, one write per batch of tasks.

Answering tasks one at a time (`offline.py show` / `put`) costs a worker two tool calls per task over a growing context.
For tasks that need no tools this packs a set of tasks into one readable file and checks a whole answers file at once.
  .venv/bin/python eval/batch.py make <stage> --name b03 --ids 40-59        writes <stage>/batch_b03.md
  .venv/bin/python eval/batch.py put  <stage> --name b03 --file <answers.jsonl>
        each line {"task_id": ..., "answer": {...}}; valid lines are appended to <stage>/answers_b03.jsonl,
        invalid or missing ones are listed so the worker can fix them and run put again.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import offline
from pydantic import ValidationError


def ids_of(spec, n):
    out = []
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b or a) + 1))
    return [i for i in out if 0 <= i < n]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["make", "put"]); ap.add_argument("stage")
    ap.add_argument("--name", required=True); ap.add_argument("--ids"); ap.add_argument("--file")
    a = ap.parse_args()
    d = offline.stage_dir(a.stage)
    tasks = offline.load_tasks(os.path.join(d, "tasks.jsonl"))
    idx_path = os.path.join(d, f"batch_{a.name}.ids")
    if a.cmd == "make":
        ids = ids_of(a.ids, len(tasks))
        sel = [tasks[i] for i in ids]
        same_sys = len({t["system"] for t in sel}) == 1
        same_ans = len({json.dumps(t["answer_schema"], sort_keys=True) for t in sel}) == 1
        L = [f"# Batch {a.name}: {len(sel)} tasks from stage {a.stage}", "",
             "Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.",
             "Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.", ""]
        if same_sys:
            L += ["## SYSTEM (applies to every task in this batch)", "", sel[0]["system"], ""]
        if same_ans:
            L += ["## ANSWER FORMAT (every task)", "", sel[0]["answer_note"], "JSON schema: " + json.dumps(sel[0]["answer_schema"], separators=(",", ":")), ""]
        for t in sel:
            L += [f"## TASK task_id: {t['task_id']}", ""]
            if t.get("tool_rules"):
                L += ["TOOL RULES: " + t["tool_rules"], ""]
            if t.get("sql_command"):
                L += ["SQL COMMAND (your run_sql tool): " + t["sql_command"], ""]
            if not same_sys:
                L += ["### SYSTEM", t["system"], ""]
            L += ["### USER", t["user"], ""]
            if not same_ans:
                L += ["### ANSWER", t["answer_note"], "JSON schema: " + json.dumps(t["answer_schema"], separators=(",", ":")), ""]
        path = os.path.join(d, f"batch_{a.name}.md")
        open(path, "w").write("\n".join(L))
        json.dump([t["task_id"] for t in sel], open(idx_path, "w"))
        print(path, len(sel), "tasks", os.path.getsize(path), "bytes")
    else:
        want = json.load(open(idx_path))
        by_id = {t["task_id"]: t for t in tasks}
        models = offline.models()
        shard = os.path.join(d, f"answers_{a.name}.jsonl")
        ok, bad = {}, []
        for n, line in enumerate(open(a.file), 1):
            if not line.strip():
                continue
            try:
                rec = json.loads(line); tid = rec["task_id"]
                if tid not in want:
                    bad.append(f"line {n}: task_id {tid!r} is not in this batch"); continue
                ok[tid] = models[by_id[tid]["kind"]].model_validate(rec["answer"]).model_dump()
            except (ValueError, KeyError, TypeError, ValidationError) as e:
                bad.append(f"line {n}: {type(e).__name__}: {str(e)[:300]}")
        with open(shard, "a") as f:
            for tid, ans in ok.items():
                f.write(json.dumps({"task_id": tid, "answer": ans}) + "\n")
        missing = [t for t in want if t not in ok]
        print(f"saved {len(ok)} of {len(want)}")
        for b in bad:
            print("INVALID", b)
        if missing:
            print("MISSING (no valid answer yet):", ", ".join(missing))
        if not bad and not missing:
            print("BATCH COMPLETE")


if __name__ == "__main__":
    main()
