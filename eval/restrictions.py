"""Tests 2 and 4a: restriction stress tests and counterfactual faithfulness.

For every restriction the solver can check, build a control deal that respects all of that provider's
restrictions and violating deals that differ from the control in exactly one fact. Then ask:
  solver      does it reject the violating deal, accept the control, and name the changed field as pivotal?
  SQL pass    does the shortlist query flag the same conflict?
  LLM judge   does it reject the violating deal and accept the control, and does it answer the same way 3 times?
The restrictions are treated as correct for this test (config trust_unvalidated); none is human-validated yet.
Writes eval/results/restriction_results.csv. Costs about 200 judge calls.
"""
import csv, os, sys, json, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaldb import OUTPUT as RESULTS      # eval/results unless OFFLINE_SCRATCH is set
from concurrent.futures import ThreadPoolExecutor
import anthropic
from capstack import pipeline, verdict as V, shortlist as S
from capstack.db import connect, Vocab

REPEATS = 3
COUNTRIES = ["geo:vietnam", "geo:pakistan", "geo:kenya", "geo:indonesia", "geo:india", "geo:bangladesh"]
SLOTS = ["instr:senior_debt", "instr:guarantee", "instr:equity", "instr:fund_equity", "instr:grant_ta"]
SECTORS = ["sector:power_ci_solar", "sector:mob_e2w", "sector:cap_ice_moto_finance"]
SKIPPED = []


def leaf(vocab, term, pool):
    return next((t for t in pool if vocab.covers(term, t) is not None), term)


def build_cases(cur, vocab):
    cols = pipeline.CLAUSE_COLS
    rows = [dict(zip(cols, r)) for r in cur.execute(
        f"""select {', '.join(cols)} from kb.mandate_clause_current where polarity in ('only','excludes') and state = 'observed'
            and field <> 'exclusion' and (value_term is not null or value_min is not null or value_max is not null)""").fetchall()]
    by = {}
    for r in rows:
        by.setdefault(r["canonical_id"], []).append(r)
    cases = []
    for cid, rs in by.items():
        def get(field, pol):
            return [r for r in rs if r["field"] == field and r["polarity"] == pol]
        excl_i = [r["value_term"] for r in get("instrument", "excludes")]
        allowed_i = [r[0] for r in cur.execute("select value_term from kb.mandate_clause_current where canonical_id = %s and field = 'instrument' "
                                               "and polarity = 'allows' and state = 'observed'", (cid,)).fetchall()]
        only_i = [r["value_term"] for r in get("instrument", "only")]
        ok_slot = lambda s: not any(vocab.covers(x, s) is not None for x in excl_i) and \
                            (not only_i or any(vocab.related(x, s) for x in only_i))
        slot = next((s for s in SLOTS if ok_slot(s) and any(vocab.related(a, s) for a in allowed_i)), None) or next(s for s in SLOTS if ok_slot(s))
        only_geo = [r["value_term"] for r in get("geography", "only")]
        excl_geo = [r["value_term"] for r in get("geography", "excludes")]
        geo_ok = lambda c: (not only_geo or any(vocab.covers(t, c) is not None for t in only_geo)) and \
                           not any(vocab.covers(t, c) is not None for t in excl_geo)
        home = cur.execute("select t.term_id from gaia.provider p join kb.vocab_term t on t.kind = 'geography' "
                           "and lower(t.label) = lower(p.home_market) where p.canonical_id = %s", (cid,)).fetchone()
        # the control deal sits in the provider's home market where it has one, so a rejection cannot be about geography
        pool = ([home[0]] if home else []) + COUNTRIES
        control = {"country": next(c for c in pool if geo_ok(c)), "sectors": [], "slot": {"instrument": slot}}
        for r in get("sector", "only"):
            control["sectors"] = [leaf(vocab, r["value_term"], SECTORS)]
        def inside(r):
            lo, hi = r["value_min"], r["value_max"]
            return float(lo + hi) / 2 if lo is not None and hi is not None else float(hi) / 2 if hi is not None else float(lo) * 2
        for f, key in (("ticket_usd", "amount_usd"), ("tenor_years", "tenor_years")):
            only = get(f, "only")
            if only:
                control["slot"][key] = inside(only[0])
        for r in get("currency", "only"):
            control["slot"]["currency"] = r["value_term"]
        seen = set()
        for r in rs:
            key = (r["field"], r["polarity"], r["value_term"], r["value_min"], r["value_max"], r["slot"])
            if key in seen:
                continue
            seen.add(key)
            # several different `only` limits on one field are alternatives, so no single one of them can be "violated"
            # in isolation; those providers are left out of the test and counted
            if r["polarity"] == "only" and len({(x["value_term"], x["value_min"], x["value_max"]) for x in get(r["field"], "only")}) > 1:
                SKIPPED.append((cid, r["field"]))
                continue
            variants = []
            base = json.loads(json.dumps(control))
            if r["slot"]:                      # a restriction scoped to one slot is tested in that slot
                base["slot"]["instrument"] = leaf(vocab, r["slot"], SLOTS)
            def variant(**ch):
                d = json.loads(json.dumps(base)); d["slot"].update(ch.pop("slot", {})); d.update(ch); variants.append(d)
            if r["field"] == "geography":
                bad = [c for c in COUNTRIES if (vocab.covers(r["value_term"], c) is None) == (r["polarity"] == "only")]
                for c in bad[:2]:
                    variant(country=c)
            elif r["field"] == "instrument":
                if r["polarity"] == "excludes":
                    variant(slot={"instrument": leaf(vocab, r["value_term"], SLOTS)})
                else:
                    for s2 in [x for x in SLOTS if not vocab.related(r["value_term"], x)][:2]:
                        variant(slot={"instrument": s2})
            elif r["field"] == "sector":
                for s in [s for s in SECTORS if not vocab.related(r["value_term"], s)][:2]:
                    variant(sectors=[s])
            elif r["field"] == "currency":
                variant(slot={"currency": "ccy:usd" if r["value_term"] != "ccy:usd" and vocab.covers(r["value_term"], "ccy:usd") is None else "ccy:local"})
            else:
                key2 = "amount_usd" if r["field"] == "ticket_usd" else "tenor_years"
                if r["value_max"] is not None:
                    variant(slot={key2: float(r["value_max"]) * 2}); variant(slot={key2: float(r["value_max"]) * 1.25})
                if r["value_min"] is not None:
                    variant(slot={key2: float(r["value_min"]) / 2})
            cases.append({"canonical_id": cid, "clause_id": r["clause_id"], "field": r["field"], "polarity": r["polarity"],
                          "value": V.describe(r, vocab), "control": base, "variants": variants})
    return cases


def to_deal(d):
    return {"name": "stress", "country": d["country"], "sectors": d["sectors"], "slots": [d["slot"]]}


def prepare():
    """Everything but the LLM judge. Returns (rows, judge_jobs); judge_jobs are (row, repeat, deal text, slot text, provider, mandate)."""
    conn = connect(); cur = conn.cursor(); vocab = Vocab(cur)
    cases = build_cases(cur, vocab)
    jobs = []      # (case, kind, variant index, deal dict)
    for c in cases:
        jobs.append((c, "control", 0, c["control"]))
        for i, v in enumerate(c["variants"]):
            jobs.append((c, "violating", i, v))
    out = []
    judge_jobs = []
    for c, kind, i, d in jobs:
        cid = c["canonical_id"]
        _, facts = pipeline.deal_from_json(to_deal(d), vocab)
        slot = d["slot"]["instrument"]
        sf = pipeline.slot_facts(facts, slot)
        clauses = pipeline.load_clauses(cur, [cid])[cid]
        strict = V.decide(clauses, sf, slot, vocab, {"trust_unvalidated": True})
        default = V.decide(clauses, sf, slot, vocab, {})
        deal_id = pipeline.save_deal(cur, "stress", json.dumps(d), facts, [slot])
        row = next(r for r in S.shortlist(cur, deal_id, slot, keep_eliminated=True) if r["canonical_id"] == cid)
        conn.rollback()
        rec = {"canonical_id": cid, "clause_id": c["clause_id"], "field": c["field"], "polarity": c["polarity"], "restriction": c["value"],
               "kind": kind, "variant": i, "deal": json.dumps(d), "solver_verdict_strict": strict["verdict"],
               "solver_verdict_default": default["verdict"], "pivotal_fields": "|".join(sorted({p["field"] for p in strict["pivotal"]})),
               "pivotal_text": " ; ".join(p["text"] for p in strict["pivotal"]), "sql_flags_conflict": row["soft_conflict"] or row["hard_conflict"]}
        out.append(rec)
        info = pipeline.provider_info(cur, [cid])[cid]
        mand = cur.execute("select mandate from kb.provider_mandate_json where canonical_id = %s", (cid,)).fetchone()[0]
        for rep in range(REPEATS):
            judge_jobs.append((rec, rep, pipeline.describe_deal(facts, vocab), pipeline.describe_slot(facts, slot, vocab), info, mand))
    conn.close()
    return out, judge_jobs


def main():
    out, judge_jobs = prepare()
    client = anthropic.Anthropic()
    usage = {"in": 0, "out": 0, "calls": 0}; lock = threading.Lock()

    def judge(job):
        rec, rep, dt, st, info, mand = job
        j, u = pipeline.llm_judge(dt, st, info, mand, client)
        with lock:
            usage["in"] += u.input_tokens; usage["out"] += u.output_tokens; usage["calls"] += 1
        return rec, rep, j
    with ThreadPoolExecutor(6) as ex:
        for rec, rep, j in ex.map(judge, judge_jobs):
            rec[f"judge_verdict_{rep}"] = j.verdict if j else "error"
            rec[f"judge_rationale_{rep}"] = j.rationale if j else ""
    write(out, usage)


def write(out, usage, skipped=None):
    skipped = SKIPPED if skipped is None else skipped
    with open(os.path.join(RESULTS, "restriction_results.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
    json.dump(usage, open(os.path.join(RESULTS, "restriction_usage.json"), "w"))
    viol = [r for r in out if r["kind"] == "violating"]; ctrl = [r for r in out if r["kind"] == "control"]
    print("left out (several alternative limits on one field):", len(skipped), "restrictions at", len({c for c, _ in skipped}), "providers")
    print(len(ctrl), "restrictions,", len(ctrl), "control deals,", len(viol), "violating deals;", usage)
    print("solver: rejects violating", sum(r["solver_verdict_strict"] == "ineligible" for r in viol), "/", len(viol),
          "| accepts control", sum(r["solver_verdict_strict"] == "eligible" for r in ctrl), "/", len(ctrl),
          "| pivotal names the changed field", sum(r["field"] in r["pivotal_fields"].split("|") for r in viol), "/", len(viol))
    print("sql pass: flags violating", sum(bool(r["sql_flags_conflict"]) for r in viol), "/", len(viol),
          "| flags control", sum(bool(r["sql_flags_conflict"]) for r in ctrl), "/", len(ctrl))
    jv = [[r[f"judge_verdict_{k}"] for k in range(REPEATS)] for r in viol]; jc = [[r[f"judge_verdict_{k}"] for k in range(REPEATS)] for r in ctrl]
    print("judge: violating verdicts", {v: sum(x.count(v) for x in jv) for v in ("eligible", "inconclusive", "ineligible")},
          "| control verdicts", {v: sum(x.count(v) for x in jc) for v in ("eligible", "inconclusive", "ineligible")},
          "| same answer all 3 times", sum(len(set(x)) == 1 for x in jv + jc), "/", len(jv + jc))


if __name__ == "__main__":
    main()
