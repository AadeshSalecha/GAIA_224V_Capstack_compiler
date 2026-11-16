"""Tests 5 and 4b on the data-room briefs (data/private/eval_datarooms/*_brief.txt), using the full local database.

For each brief: read it once with the intake model, then give the same parsed deal to all six systems.
  pooled grading  pool every system's top 10 per slot; a different model grades each provider 0-3 without knowing
                  which system proposed it; report mean grade, precision@10 (grade >= 2) and nDCG@10 per system
  known names     where do the funders named in the data room rank?
  grounding       for the top 8 per slot, is every claim in the written rationale supported by the evidence the
                  system was given? (full pipeline: the solver trace; LLM judge: the provider's mandate record)
Run: EVAL_USE_MAIN=1 .venv/bin/python eval/casestudy.py     (costs API money: about 450 judge calls, 900 grader calls)
     .venv/bin/python eval/casestudy.py --add-systems llm_web,rag,agent [--briefs xsolar] [--slots 1]
         runs only the named LLM baselines (eval/baselines.py) on every cached brief and adds them to its
         casestudy_run_<slug>.json; systems already in the cache are kept and not re-run. Then re-grade.
"""
import csv, glob, json, math, os, sys, time
os.environ["EVAL_USE_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaldb import RESULTS, ROOT
from concurrent.futures import ThreadPoolExecutor
import llm
from llm import parse, facts_to_deal, Relevance, Claims
import common
from capstack import pipeline, intake, explain
from capstack.db import connect, Vocab

PRIV = os.path.join(ROOT, "data", "private", "eval_datarooms")
SYSTEMS = {"full": ("satir_verdict", {}, 300), "rules_only": ("rules_only", {}, 100000), "llm_judge": ("llm_judge", {"judge_top": 20}, 300),
           "abl_no_missing_policy": ("satir_verdict", {"no_missing_policy": True}, 300),
           "abl_no_shortlist": ("satir_verdict", {"no_shortlist": True}, 300),
           "abl_trust_unvalidated": ("satir_verdict", {"trust_unvalidated": True}, 300)}
GRADE_SYS = """You are a climate-finance analyst screening capital providers for one slot of a deal. Grade how plausible it is that this provider would fill the slot, from the deal brief and the provider record below, using what you know about the institution as well.
3 = strong candidate: evidence it provides this instrument, in this country or region, for this kind of asset or borrower, at about this size.
2 = plausible candidate: the right kind of institution for this instrument and geography, nothing against it.
1 = weak: could in principle, but the market, size, instrument or sector focus is off.
0 = not a candidate: wrong kind of institution, clearly outside its mandate, or not a capital provider.
Give the grade and a one-sentence reason."""
CLAIM_SYS = """You check whether a written rationale is supported by the evidence it was written from. Split the rationale into its distinct factual claims about the provider or about how the deal fits it. Count the claims (n_claims), how many are directly supported by the evidence or the deal description (n_supported), and how many the evidence contradicts (n_contradicted). A claim that the evidence neither supports nor contradicts counts in neither. List up to three unsupported claims verbatim."""


import threading
_solver_lock = threading.Lock()      # Z3 crashes when called from several threads at once


def retry(fn, *a, **k):
    for i in range(6):
        try:
            if k.get("system") == "llm_judge":
                return fn(*a, **k)
            with _solver_lock:
                return fn(*a, **k)
        except Exception as e:
            if "Operational" not in type(e).__name__ or i == 5:
                raise
            time.sleep(45)


def run_brief(path):
    slug = os.path.basename(path).replace("_brief.txt", "")
    brief = open(path).read()
    cache = os.path.join(PRIV, f"casestudy_run_{slug}.json")
    if os.path.exists(cache):         # a finished brief is not paid for twice
        return json.load(open(cache)), brief
    with connect() as c:
        vocab = Vocab(c.cursor())
    name, facts, dropped, u = intake.parse_brief(brief, vocab, llm.client)
    llm.count("intake", u)
    deal = facts_to_deal(name, facts)
    deal["brief"] = brief
    out = {"slug": slug, "name": name, "deal": {k: v for k, v in deal.items() if k != "brief"}, "dropped": dropped, "systems": {}}
    for sname, (system, config, top_k) in SYSTEMS.items():
        res = retry(pipeline.run, deal=deal, system=system, config=config, top_k=top_k, llm_explain=(sname == "full"))
        out["summary"] = res["summary"]
        out["systems"][sname] = system_slots(res)
    json.dump(out, open(cache, "w"), default=str)
    return json.load(open(cache)), brief


def hide_terms(o):
    """Names of the data room's own company, withheld from the agent's SQL rows."""
    return [h for h in {o["slug"].replace("_", " "), (o["name"] or "").lower().split(" assetco")[0].strip()} if len(h) >= 4]


def baseline_slot(o, s, name, r):
    """One slot of an LLM baseline (eval/baselines.py result r) in the cache shape; s is the same slot of `full`."""
    # The full database holds this company's own past deals (its current lenders). A system that reads them
    # finds "the answer" by looking the company up; flag it so the known-names result can be read with care.
    seen = " ".join([r.get("evidence") or ""] + [it.get("evidence") or "" for it in r["items"][:50]])
    company_seen = bool(common.norm(o["name"])) and f" {common.norm(o['name'])} " in f" {common.norm(seen)} "
    return {"slot": s["slot"], "label": s["label"], "counts": None, "order": r["order"], "company_seen": company_seen,
            "unresolved": r["unresolved"], "searches": r["searches"], "usd": r["usd"], "seconds": r["seconds"],
            "top": [{"canonical_id": it["canonical_id"], "rank": i + 1, "verdict": None, "rationale": it.get("reason"),
                     "rationale_by": name, "name": it["name"], "given_name": it.get("given_name"),
                     "evidence": (it.get("evidence") or r.get("evidence") or "")[:20000]}
                    for i, it in enumerate(r["items"][:10])]}


def system_slots(res):
    """The slots of one pipeline result (pipeline.run) in the cache shape: the full order and the top 10."""
    return [{"slot": s["slot"], "label": s["label"], "counts": s["counts"],
             "order": [r["canonical_id"] for r in s["results"]],
             "top": [{k: r.get(k) for k in ("canonical_id", "rank", "verdict", "rationale", "rationale_by", "fields",
                                            "assumptions", "pivotal", "restrictions", "n_assumptions")}
                     | {"name": r["provider"].get("name"), "category": r["provider"].get("category"),
                        "home_market": r["provider"].get("home_market")} for r in s["results"][:10]]}
            for s in res["slots"]]


def add_systems(names, briefs=None, max_slots=None):
    """Run the LLM baselines on the cached data-room runs and store their top 10 in the same shape as the others."""
    import baselines
    paths = sorted(glob.glob(os.path.join(PRIV, "casestudy_run_*.json")))
    for path in paths:
        o = json.load(open(path))
        if briefs and o["slug"] not in briefs:
            continue
        brief = open(os.path.join(PRIV, f"{o['slug']}_brief.txt")).read()
        deal = o["deal"]
        changed = False
        # the agent must not find the deal's own company (and so its current lenders) in the database
        baselines.HIDE = hide_terms(o)
        for name in names:
            if name in o["systems"]:
                continue
            slots = []
            for s in o["systems"]["full"][:max_slots or None]:
                slot = next((x for x in deal["slots"] if x["instrument"] == s["slot"]), {"instrument": s["slot"]})
                r = baselines.run(name, deal, slot, brief=brief)
                # The full database holds this company's own past deals (its current lenders). A system that reads them
                # finds "the answer" by looking the company up; flag it so the known-names result can be read with care.
                slots.append(baseline_slot(o, s, name, r))
                print(o["slug"], s["label"], name, f"{r['seconds']}s", f"${r['usd']:.3f}", "top3:", [t["name"] for t in slots[-1]["top"][:3]],
                      "unresolved:", r["unresolved"][:5], "company seen:", slots[-1]["company_seen"], flush=True)
            o["systems"][name] = slots
            changed = True
        if changed and max_slots:      # a partial (smoke) run is never written into the cache
            json.dump({n: o["systems"][n] for n in names}, open(os.path.join(PRIV, f"smoke_{o['slug']}.json"), "w"), default=str, indent=1)
        elif changed:
            json.dump(o, open(path, "w"), default=str)
    runs = [json.load(open(p)) for p in paths]
    json.dump(runs, open(os.path.join(PRIV, "casestudy_runs.json"), "w"), default=str, indent=1)
    print("cost", json.dumps(baselines.cost))


def provider_context(cur, cid):
    row = cur.execute("select name, category, home_market, is_global, left(description, 700), left(mandate_text, 500) from gaia.provider where canonical_id = %s", (cid,)).fetchone()
    mand = cur.execute("select mandate from kb.provider_mandate_json where canonical_id = %s", (cid,)).fetchone()
    info = dict(zip(["name", "category", "home_market", "is_global", "description", "mandate_text"], row))
    return info, (mand[0] if mand else {})


def grounding(runs, cur, ctx):
    """Is every claim in a written rationale supported by the evidence its writer was given (in full)?"""
    jobs = []
    for o in runs:
        for sname in [x for x in ("full", "llm_judge", "llm_web", "rag", "agent") if x in o["systems"]]:
            for s in o["systems"][sname]:
                for r in s["top"][:8]:
                    if sname == "full":
                        if not r.get("rationale_by"):
                            continue
                        ev = {"verdict": r["verdict"], "fields": explain.readable(r["fields"]), "assumptions": r["assumptions"],
                              "pivotal": r["pivotal"], "restrictions": explain.readable_list(r["restrictions"])}
                    elif sname == "llm_judge":
                        info, mand = ctx.get(r["canonical_id"]) or provider_context(cur, r["canonical_id"])
                        ev = {"provider": info, "mandate": mand}
                    else:                 # LLM baselines: the search results, SQL rows or retrieved record they saw
                        if not r.get("rationale"):
                            continue
                        ev = {"evidence": r.get("evidence") or ""}
                    jobs.append((o["slug"], s["slot"], sname, r, o["summary"] + "; slot: " + s["label"], ev))
    def check(job):
        slug, slot, sname, r, deal, ev = job
        c = parse("grader_grounding", CLAIM_SYS, f"DEAL: {deal}\n\nEVIDENCE GIVEN TO THE WRITER\n{json.dumps(ev, default=str)[:120000]}\n\nRATIONALE\n{r['rationale']}", Claims)
        return [slug, slot, sname, r["canonical_id"], r["name"], c.n_claims, c.n_supported, c.n_contradicted, " | ".join(c.unsupported_examples), r["rationale"]] if c else None
    with ThreadPoolExecutor(8) as ex:
        rows = [x for x in ex.map(check, jobs) if x]
    with open(os.path.join(RESULTS, "grounding.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["dataroom", "slot", "system", "canonical_id", "provider", "n_claims", "n_supported", "n_contradicted", "unsupported_examples", "rationale"])
        w.writerows(rows)
    for sname in sorted({r[2] for r in rows}):
        rs = [r for r in rows if r[2] == sname]
        print(f"grounding {sname:<10} rationales {len(rs)}  claims {sum(r[5] for r in rs)}  supported {sum(r[6] for r in rs)}  contradicted {sum(r[7] for r in rs)}  fully supported {sum(r[5] == r[6] for r in rs)}")
    return rows


def known_names(runs, cur, out_dir=PRIV):
    """Where do the funders named in the data rooms rank, per system? Writes casestudy_known.csv."""
    alias = {}
    for cid, a in cur.execute("select canonical_id, alias_norm from gaia.provider_alias").fetchall():
        alias.setdefault(a, cid)
    for cid, n in cur.execute("select canonical_id, name from gaia.provider").fetchall():
        alias.setdefault(common.norm(n), cid)
    canon = {"xsolar": "xsolar", "solshare bangladesh": "solshare", "solshare": "solshare"}
    known = []
    for r in csv.DictReader(open(os.path.join(PRIV, "known_providers.csv"))):
        slug = canon.get(r["dataroom"].strip().lower(), r["dataroom"].strip().lower())
        o = next((x for x in runs if x["slug"] == slug), None)
        if not o:
            continue
        cid = alias.get(common.norm(r["provider_name"]))
        rec = {"dataroom": slug, "provider_name": r["provider_name"], "relation": r["relation"], "canonical_id": cid or ""}
        for sname in [x for x in ("full", "rules_only", "llm_judge", "llm_web", "rag", "agent") if x in o["systems"]]:
            ranks = [s["order"].index(cid) + 1 for s in o["systems"][sname] if cid and cid in s["order"]]
            rec[f"best_rank_{sname}"] = min(ranks) if ranks else ""
        known.append(rec)
    cols = list(dict.fromkeys(k for rec in known for k in rec))      # every system that any data room has
    with open(os.path.join(out_dir, "casestudy_known.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, cols, restval=""); w.writeheader(); w.writerows(known)
    return known


def main():
    if "--add-systems" in sys.argv:
        arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
        add_systems(arg("--add-systems").split(","), briefs=arg("--briefs") and arg("--briefs").split(","),
                    max_slots=arg("--slots") and int(arg("--slots")))
        return
    if sys.argv[1:] == ["--grounding-only"]:      # re-grade from the saved runs; no system is re-run
        runs = json.load(open(os.path.join(PRIV, "casestudy_runs.json")))
        with connect() as conn:
            grounding(runs, conn.cursor(), {})
        json.dump(llm.usage, open(os.path.join(RESULTS, "grounding_usage.json"), "w"), indent=1)
        return
    paths = sorted(glob.glob(os.path.join(PRIV, "*_brief.txt")))
    with ThreadPoolExecutor(3) as ex:
        runs = list(ex.map(run_brief, paths))
    briefs = {o["slug"]: b for o, b in runs}
    runs = [o for o, _ in runs]
    json.dump(runs, open(os.path.join(PRIV, "casestudy_runs.json"), "w"), default=str, indent=1)

    conn = connect(); cur = conn.cursor()
    # ---- pooled grading
    pool = {}
    for o in runs:
        for sname, slots in o["systems"].items():
            for s in slots:
                for r in s["top"]:
                    pool.setdefault((o["slug"], s["slot"], r["canonical_id"]), s["label"])
    ctx = {cid: provider_context(cur, cid) for cid in {k[2] for k in pool}}
    def grade(key):
        slug, slot, cid = key
        info, mand = ctx[cid]
        g = parse("grader_relevance", GRADE_SYS, f"DEAL BRIEF\n{briefs[slug]}\n\nSLOT TO FILL: {pool[key]}\n\nPROVIDER\n{json.dumps(info, default=str)}\n\n"
                  f"RECORDED MANDATE EVIDENCE\n{json.dumps(mand, default=str)[:7000]}", Relevance)
        return key, g
    with ThreadPoolExecutor(8) as ex:
        grades = {k: g for k, g in ex.map(grade, list(pool)) if g}
    with open(os.path.join(RESULTS, "casestudy_grades.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["dataroom", "slot", "canonical_id", "provider", "grade", "reason", "proposed_by"])
        for (slug, slot, cid), g in sorted(grades.items()):
            by = [sn for o in runs if o["slug"] == slug for sn, sl in o["systems"].items() for s in sl if s["slot"] == slot
                  and cid in [r["canonical_id"] for r in s["top"]]]
            w.writerow([slug, slot, cid, ctx[cid][0]["name"], g.grade, g.reason, "|".join(by)])
    metrics = []
    for o in runs:
        slots = [s["slot"] for s in o["systems"]["full"]]
        for slot in slots:
            ideal = sorted((g.grade for (sl, st, _), g in grades.items() if sl == o["slug"] and st == slot), reverse=True)[:10]
            idcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(ideal)) or 1
            for sname, sl in o["systems"].items():
                top = next(s for s in sl if s["slot"] == slot)["top"]
                gs = [grades[(o["slug"], slot, r["canonical_id"])].grade for r in top if (o["slug"], slot, r["canonical_id"]) in grades]
                if not gs:
                    continue
                metrics.append({"dataroom": o["slug"], "slot": slot, "system": sname, "n": len(gs), "mean_grade": round(sum(gs) / len(gs), 3),
                                "precision@10": round(sum(g >= 2 for g in gs) / len(gs), 3), "strong@10": sum(g == 3 for g in gs),
                                "ndcg@10": round(sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gs)) / idcg, 3)})
    with open(os.path.join(RESULTS, "casestudy_metrics.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, list(metrics[0].keys())); w.writeheader(); w.writerows(metrics)

    # ---- known names from the data rooms
    known = known_names(runs, cur)

    # ---- grounding of written rationales
    rows = grounding(runs, cur, ctx)
    conn.close()
    json.dump(llm.usage, open(os.path.join(RESULTS, "casestudy_usage.json"), "w"), indent=1)
    print("usage", llm.usage)
    for sname in SYSTEMS:
        ms = [m for m in metrics if m["system"] == sname]
        print(f"{sname:<24} slots {len(ms)}  mean grade {sum(m['mean_grade'] for m in ms)/len(ms):.2f}  P@10 {sum(m['precision@10'] for m in ms)/len(ms):.2f}  nDCG@10 {sum(m['ndcg@10'] for m in ms)/len(ms):.2f}")
    res = [k for k in known if k["canonical_id"]]
    print("known names:", len(known), "resolved to a provider:", len(res))


if __name__ == "__main__":
    main()
