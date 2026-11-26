"""Run the pipeline for one deal: intake -> shortlist (SQL) -> verdict (Z3) -> rank -> explain.

Systems (run.match_run.system), for the evaluator:
  satir_verdict  the full pipeline (default)
  rules_only     the SQL shortlist ranking only; no solver, no LLM
  llm_judge      an LLM judges each of the top shortlisted providers
Ablations are config flags on satir_verdict: no_missing_policy, no_shortlist, trust_unvalidated.
Ranking weights can be overridden with config["weights"], e.g. {"weights": {"tenor_years": 2}}.

CLI:
  python -m capstack.pipeline --brief-file brief.txt [--system satir_verdict] [--top-k 300] [--no-llm-explain]
  python -m capstack.pipeline --deal-json deal.json      # skip the LLM intake; see deal_from_json()
"""
import argparse, json, os, sys, time
from typing import Literal
from pydantic import BaseModel
from psycopg.types.json import Jsonb
from .db import connect, Vocab
from . import intake as intake_mod, shortlist as shortlist_mod, verdict as verdict_mod, explain as explain_mod

DEFAULT_SLOTS = ["instr:senior_debt", "instr:subordinated_debt", "instr:equity", "instr:guarantee"]
CLAUSE_COLS = ["clause_id", "canonical_id", "field", "polarity", "value_term", "value_min", "value_max", "value_text",
               "slot", "state", "as_of", "confidence", "source_kind", "evidence_quote", "evidence_url", "validated_at",
               "source_scope_key", "scope_type", "country_scope"]


def deal_from_json(d, vocab):
    """Structured deal, no LLM: {"name", "brief"?, "country": term, "sectors": [terms],
    "slots": [{"instrument": term, "amount_usd": n | [lo, hi], "tenor_years": n | [lo, hi], "currency": term}]}"""
    facts = []
    def rng(v):
        return (v[0], v[1]) if isinstance(v, (list, tuple)) else (v, v)
    if d.get("country"):
        facts.append({"slot": None, "field": "geography", "value_term": d["country"]})
    for s in d.get("sectors", []):
        facts.append({"slot": None, "field": "sector", "value_term": s})
    for s in d.get("slots", []):
        i = s["instrument"]
        facts.append({"slot": i, "field": "instrument", "value_term": i})
        if s.get("amount_usd") is not None:
            lo, hi = rng(s["amount_usd"]); facts.append({"slot": i, "field": "ticket_usd", "value_min": lo, "value_max": hi})
        if s.get("tenor_years") is not None:
            lo, hi = rng(s["tenor_years"]); facts.append({"slot": i, "field": "tenor_years", "value_min": lo, "value_max": hi})
        if s.get("currency"):
            facts.append({"slot": i, "field": "currency", "value_term": s["currency"]})
    for f in facts:
        if f.get("value_term") and f["value_term"] not in vocab.kind:
            raise ValueError(f"unknown term {f['value_term']}")
        f.setdefault("value_term", None); f.setdefault("value_min", None); f.setdefault("value_max", None)
        f["state"], f["evidence_quote"] = "observed", None
    return d.get("name", "deal"), facts


def save_deal(cur, name, brief, facts, slots):
    deal_id = cur.execute("insert into run.deal (name, brief) values (%s, %s) returning deal_id", (name, brief)).fetchone()[0]
    for f in facts:
        cur.execute("""insert into run.deal_fact (deal_id, slot, field, value_term, value_min, value_max, state, evidence_quote)
                       values (%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (deal_id, f["slot"], f["field"], f["value_term"], f["value_min"], f["value_max"], f["state"], f["evidence_quote"]))
    # record what the brief left unresolved, per slot
    whole = {f["field"] for f in facts if f["slot"] is None}
    for fld in ("geography", "sector"):
        if fld not in whole:
            cur.execute("insert into run.deal_fact (deal_id, slot, field, state) values (%s, null, %s, 'unresolved')", (deal_id, fld))
    for s in slots:
        have = {f["field"] for f in facts if f["slot"] == s}
        for fld in ("ticket_usd", "tenor_years", "currency"):
            if fld not in have:
                cur.execute("insert into run.deal_fact (deal_id, slot, field, state) values (%s,%s,%s,'unresolved')", (deal_id, s, fld))
    return deal_id


def slot_facts(facts, slot):
    out = [f for f in facts if f["slot"] in (None, slot) and f["state"] != "unresolved" and f["field"] != "instrument"]
    out.append({"slot": slot, "field": "instrument", "value_term": slot, "value_min": None, "value_max": None})
    return out


def load_clauses(cur, ids):
    by = {i: [] for i in ids}
    q = f"select {', '.join(CLAUSE_COLS)} from kb.mandate_clause_current where canonical_id = any(%s)"
    for r in cur.execute(q, (list(ids),)).fetchall():
        d = dict(zip(CLAUSE_COLS, r))
        by[d["canonical_id"]].append(d)
    return by


def provider_info(cur, ids):
    cols = ["canonical_id", "name", "category", "home_market", "is_global", "in_focus_cohort", "website", "is_verified"]
    return {r[0]: dict(zip(cols, r)) for r in cur.execute(
        f"select {', '.join(cols)} from gaia.provider where canonical_id = any(%s)", (list(ids),)).fetchall()}


def describe_deal(facts, vocab):
    geo = [vocab.name(f["value_term"]) for f in facts if f["field"] == "geography" and f["value_term"]]
    sec = [vocab.name(f["value_term"]) for f in facts if f["field"] == "sector" and f["value_term"]]
    return f"{', '.join(sec) or 'sector not stated'} in {', '.join(geo) or 'a country not stated'}"


def describe_slot(facts, slot, vocab):
    bits = [vocab.name(slot)]
    for f in facts:
        if f["slot"] != slot or f["state"] == "unresolved":
            continue
        if f["field"] in ("ticket_usd", "tenor_years"):
            bits.append(verdict_mod.fmt_range(f["field"], f["value_min"], f["value_max"]))
        elif f["field"] == "currency":
            bits.append(vocab.name(f["value_term"]))
    return ", ".join(bits)


class Judgement(BaseModel):
    verdict: Literal["eligible", "ineligible", "inconclusive"]
    score: float
    rationale: str


JUDGE_SYSTEM = ("You judge whether a capital provider could fill one slot of a deal, from the provider's recorded mandate only. "
                "Return a verdict, a fit score from 0 to 1, and a two-sentence rationale. Missing information is not a reason to reject.")
JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "claude-opus-5-5")


def judge_user(deal_text, slot_label, provider, mandate):
    """The user message of one LLM-judge call (also used by eval/offline.py, which hands the call to another model)."""
    return f"Deal: {deal_text}\nSlot: {slot_label}\nProvider: {json.dumps(provider, default=str)}\nMandate: {json.dumps(mandate, default=str)}"


def llm_judge(deal_text, slot_label, provider, mandate, client):
    """Baseline: an LLM decides from the provider's mandate JSON, with no solver."""
    resp = client.messages.parse(
        model=JUDGE_MODEL, max_tokens=4000, system=JUDGE_SYSTEM,
        messages=[{"role": "user", "content": judge_user(deal_text, slot_label, provider, mandate)}],
        output_format=Judgement)
    return resp.parsed_output, resp.usage


def explain_traces(top, info):
    """What the LLM explanation of one slot is given: the solver trace of each of the top results."""
    return [{"canonical_id": r["canonical_id"], "name": info[r["canonical_id"]]["name"],
             "category": info[r["canonical_id"]]["category"], "verdict": r["verdict"],
             "fields": explain_mod.readable(r["fields"]), "assumptions": r["assumptions"],
             "pivotal": r["pivotal"], "restrictions": explain_mod.readable_list(r["restrictions"])} for r in top]


def run(brief=None, deal=None, system="satir_verdict", config=None, top_k=300, explain_top=8, llm_explain=True, conn=None,
        commit=True):
    """Run one deal. Give `brief` (text; uses the LLM intake) or `deal` (dict; see deal_from_json).
    Returns a JSON-serialisable dict and writes run.deal, run.deal_fact, run.match_run and run.match_result
    (commit=False rolls those rows back: nothing is written to the database)."""
    config = dict(config or {})
    weights = verdict_mod.field_weights(config)      # raises on a bad weight before any work is done
    own = conn is None
    conn = conn or connect()
    t0 = time.time()
    try:
        cur = conn.cursor()
        vocab = Vocab(cur)
        dropped, notes = [], []
        if deal is not None:
            name, facts = deal_from_json(deal, vocab)
            brief_text = deal.get("brief") or json.dumps(deal)
        else:
            name, facts, dropped, _ = intake_mod.parse_brief(brief, vocab)
            brief_text = brief
        slots = list(dict.fromkeys(f["slot"] for f in facts if f["slot"]))
        if not slots:
            slots = DEFAULT_SLOTS
            notes.append("The brief names no capital-stack slot, so the four common slots are shown; nothing about size, tenor or currency is assumed.")
        deal_id = save_deal(cur, name, brief_text, facts, slots)
        run_id = cur.execute("insert into run.match_run (system, config, model) values (%s,%s,%s) returning match_run_id",
                             (system, Jsonb({**config, "top_k": top_k}),
                              intake_mod.MODEL if deal is None else None)).fetchone()[0]
        all_facts = facts
        out_slots, to_explain, pending = [], [], []
        client = None
        for slot in slots:
            ts = time.time()
            sl = shortlist_mod.shortlist(cur, deal_id, slot)
            with cur.copy("copy run.match_result (match_run_id, deal_id, slot, canonical_id, stage, rank, score) from stdin") as cp:
                for r in sl:
                    cp.write_row((run_id, deal_id, slot, r["canonical_id"], "shortlist", r["rank"], r["score"]))
            sf = slot_facts(all_facts, slot)
            head = sl if (config.get("no_shortlist") or system == "rules_only") else sl[:top_k]
            ids = [r["canonical_id"] for r in head]
            info = provider_info(cur, ids)
            results = []
            if system == "rules_only":
                for r in head[:top_k]:
                    results.append({"canonical_id": r["canonical_id"], "verdict": None, "score": r["score"], "rank": r["rank"],
                                    "n_assumptions": None, "assumptions": [], "pivotal": [], "fields": {}, "restrictions": [],
                                    "rationale": f"Shortlist rank {r['rank']}: {r['n_supported']} deal fields supported by observed evidence."})
            elif system == "llm_judge":
                import anthropic
                client = client or anthropic.Anthropic()
                n_judge = int(config.get("judge_top", 20))
                mand = dict(cur.execute("select canonical_id, mandate from kb.provider_mandate_json where canonical_id = any(%s)",
                                        (ids[:n_judge],)).fetchall())
                for r in head[:n_judge]:
                    j, _ = llm_judge(describe_deal(all_facts, vocab), describe_slot(all_facts, slot, vocab),
                                     info[r["canonical_id"]], mand.get(r["canonical_id"], {}), client)
                    if j is None:
                        continue
                    results.append({"canonical_id": r["canonical_id"], "verdict": j.verdict, "score": round(float(j.score), 4),
                                    "n_assumptions": 0, "assumptions": [], "pivotal": [], "fields": {}, "restrictions": [],
                                    "rationale": j.rationale})
                results.sort(key=lambda x: (verdict_mod.VERDICT_ORDER[x["verdict"]], -x["score"]))
            else:
                clauses = load_clauses(cur, ids)
                short = {r["canonical_id"]: r for r in head}
                for cid in ids:
                    res = verdict_mod.decide(clauses[cid], sf, slot, vocab, config)
                    res["canonical_id"] = cid
                    res["shortlist_rank"] = short[cid]["rank"]
                    res["n_deals"] = short[cid]["n_deals"]
                    res["rank_burden"] = verdict_mod.rank_burden(res["assumption_weight"], res["n_deals"], weights)
                    results.append(res)
                results.sort(key=verdict_mod.rank_key)
                for res in results:
                    res["rationale"] = explain_mod.template(res)
                if llm_explain and explain_top and results:
                    top = results[:explain_top]
                    traces = explain_traces(top, info)
                    to_explain.append((slot, top, traces))
            ms = int((time.time() - ts) * 1000)
            pending.append((slot, sl, results, ms))

        if to_explain:      # one LLM call per slot, in parallel; the template rationale stays if a call fails
            from concurrent.futures import ThreadPoolExecutor
            import anthropic
            client = client or anthropic.Anthropic()
            def one(job):
                slot, top, traces = job
                texts, _ = explain_mod.llm_rationales(describe_deal(all_facts, vocab), describe_slot(all_facts, slot, vocab), traces, client)
                return top, texts
            with ThreadPoolExecutor(len(to_explain)) as ex:
                for fut in [ex.submit(one, j) for j in to_explain]:
                    try:
                        top, texts = fut.result()
                        for r in top:
                            if texts.get(r["canonical_id"]):
                                r["rationale"], r["rationale_by"] = texts[r["canonical_id"]], explain_mod.MODEL
                    except Exception as e:
                        notes.append(f"LLM explanation unavailable for one slot ({type(e).__name__}); showing template rationales.")

        for slot, sl, results, ms in pending:
            info = provider_info(cur, [r["canonical_id"] for r in results])
            for i, res in enumerate(results, 1):
                res["rank"] = i
                res["provider"] = info.get(res["canonical_id"], {})
            cur.executemany("""update run.match_result set stage = 'verdict', verdict = %s, rank = %s, score = %s,
                               assumptions = %s, pivotal = %s, rationale = %s, latency_ms = %s
                               where match_run_id = %s and deal_id = %s and slot = %s and canonical_id = %s""",
                            [(res["verdict"], res["rank"], res["score"], Jsonb(res["assumptions"]), Jsonb(res["pivotal"]),
                              res["rationale"], ms, run_id, deal_id, slot, res["canonical_id"]) for res in results])
            counts = {}
            for res in results:
                counts[res["verdict"] or "ranked"] = counts.get(res["verdict"] or "ranked", 0) + 1
            out_slots.append({"slot": slot, "label": describe_slot(all_facts, slot, vocab), "shortlisted": len(sl),
                              "judged": len(results), "counts": counts, "results": results})
        conn.commit() if commit else conn.rollback()
        return {"deal_id": deal_id, "match_run_id": run_id, "system": system, "name": name,
                "summary": describe_deal(all_facts, vocab),
                "facts": [{**f, "label": vocab.name(f["value_term"]) if f.get("value_term") else None} for f in all_facts],
                "dropped_facts": dropped, "notes": notes, "weights": weights, "slots": out_slots, "seconds": round(time.time() - t0, 1)}
    finally:
        if own:
            conn.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--brief-file")
    ap.add_argument("--deal-json")
    ap.add_argument("--system", default="satir_verdict", choices=["satir_verdict", "rules_only", "llm_judge"])
    ap.add_argument("--top-k", type=int, default=300)
    ap.add_argument("--show", type=int, default=10)
    ap.add_argument("--no-llm-explain", action="store_true")
    ap.add_argument("--config", default="{}", help='JSON, e.g. {"no_missing_policy": true}')
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    a = ap.parse_args()
    kw = dict(system=a.system, top_k=a.top_k, config=json.loads(a.config), llm_explain=not a.no_llm_explain)
    if a.deal_json:
        res = run(deal=json.load(open(a.deal_json)), **kw)
    else:
        res = run(brief=open(a.brief_file).read() if a.brief_file else sys.stdin.read(), **kw)
    if a.json:
        print(json.dumps(res, default=str, indent=1)); return
    print(f"Deal {res['deal_id']} '{res['name']}': {res['summary']}  [{res['seconds']}s]")
    for n in res["notes"] + res["dropped_facts"]:
        print("  note:", n)
    for s in res["slots"]:
        print(f"\n== {s['label']}  (shortlisted {s['shortlisted']}, judged {s['judged']}, {s['counts']})")
        for r in s["results"][:a.show]:
            p = r["provider"]
            print(f" {r['rank']:>3}. {p.get('name','?')[:48]:<48} {p.get('category','')[:28]:<28} {str(r['verdict']):<12} "
                  f"assume={r['n_assumptions']} score={r['score']}")
            print(f"      {r['rationale'][:300]}")


if __name__ == "__main__":
    main()
