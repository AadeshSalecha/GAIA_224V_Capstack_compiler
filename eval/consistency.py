"""Test 3: consistency. Does the answer change when nothing about the deal changes?

  rerun       the same parsed deal, run again
  paraphrase  the same brief reworded twice by another model (same facts, different words and order), re-read by the intake
Measured for the full pipeline and for the LLM-judge baseline (which judges the top 20 of the SQL shortlist):
  facts       Jaccard overlap of the deal facts the intake extracted (paraphrase only)
  top-10      Jaccard overlap of the top-10 provider sets, per slot
  verdicts    share of providers judged in both runs that got the same verdict
Run: .venv/bin/python eval/consistency.py   (costs API money: about 500 judge calls)
"""
import csv, itertools, json, os, sys
os.environ["EVAL_USE_MAIN"] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaldb import RESULTS, ROOT
from concurrent.futures import ThreadPoolExecutor
import llm
from llm import facts_to_deal, fact_set
from capstack import pipeline, intake
from capstack.db import connect, Vocab
from casestudy import retry

PRIV = os.path.join(ROOT, "data", "private", "eval_datarooms")
BRIEFS = ["xsolar", "basigo", "oyika"]
MAX_SLOTS = 2
REWORD = ("Rewrite this deal brief in different words and with the paragraphs and sentences in a different order. Keep every fact, "
          "figure, name, currency, tenor and every 'not stated' exactly as given. Do not add, remove or interpret information. "
          "Return only the rewritten brief.")


def reword(text, i):
    r = llm.client.messages.create(model=llm.GRADER, max_tokens=8000, system=REWORD,
                                   messages=[{"role": "user", "content": f"(Version {i})\n\n{text}"}])
    llm.count("paraphrase", r.usage)
    return "".join(b.text for b in r.content if b.type == "text")


def run_systems(deal):
    out = {}
    for sname, system, config in (("full", "satir_verdict", {}), ("llm_judge", "llm_judge", {"judge_top": 20})):
        res = retry(pipeline.run, deal=deal, system=system, config=config, top_k=300, llm_explain=False)
        out[sname] = {s["slot"]: {"top10": [r["canonical_id"] for r in s["results"][:10]],
                                  "verdicts": {r["canonical_id"]: r["verdict"] for r in s["results"]}} for s in res["slots"]}
    return out


def compare(a, b):
    """Mean top-10 Jaccard and verdict agreement over the slots both runs have."""
    js, agree, n = [], 0, 0
    for slot in set(a) & set(b):
        x, y = set(a[slot]["top10"]), set(b[slot]["top10"])
        js.append(len(x & y) / len(x | y) if x | y else 1)
        for cid in set(a[slot]["verdicts"]) & set(b[slot]["verdicts"]):
            n += 1; agree += a[slot]["verdicts"][cid] == b[slot]["verdicts"][cid]
    return (sum(js) / len(js) if js else None), (agree / n if n else None), len(set(a) & set(b)), len(set(a) | set(b))


def one(slug):
    with connect() as c:
        vocab = Vocab(c.cursor())
    text = open(os.path.join(PRIV, f"{slug}_brief.txt")).read()
    wordings = [text, reword(text, 1), reword(text, 2)]
    parsed = []
    for w in wordings:
        name, facts, dropped, u = intake.parse_brief(w, vocab, llm.client)
        llm.count("intake", u)
        deal = facts_to_deal(name, facts)
        deal["slots"] = deal["slots"][:MAX_SLOTS]
        keep = {s["instrument"] for s in deal["slots"]}
        parsed.append((deal, {f for f in fact_set(facts) if f[0] is None or f[0] in keep}))
    runs = [run_systems(d) for d, _ in parsed]
    again = run_systems(parsed[0][0])
    rows = []
    for sname in ("full", "llm_judge"):
        j, v, common, union = compare(runs[0][sname], again[sname])
        rows.append([slug, sname, "rerun", "", j, v, common, union])
        for a, b in itertools.combinations(range(3), 2):
            fa, fb = parsed[a][1], parsed[b][1]
            j, v, common, union = compare(runs[a][sname], runs[b][sname])
            rows.append([slug, sname, f"paraphrase {a}-{b}", round(len(fa & fb) / len(fa | fb), 3), j, v, common, union])
    return rows, {"slug": slug, "wordings": wordings, "facts": [sorted(map(str, p[1])) for p in parsed]}


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        res = list(ex.map(one, BRIEFS))
    rows = [r for rs, _ in res for r in rs]
    with open(os.path.join(RESULTS, "consistency.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(["dataroom", "system", "comparison", "fact_jaccard", "top10_jaccard", "verdict_agreement", "slots_in_common", "slots_total"])
        w.writerows(rows)
    json.dump([d for _, d in res], open(os.path.join(PRIV, "consistency_wordings.json"), "w"), indent=1)
    json.dump(llm.usage, open(os.path.join(RESULTS, "consistency_usage.json"), "w"), indent=1)
    print("usage", llm.usage)
    mean = lambda xs: round(sum(xs) / len(xs), 3) if xs else None
    for sname in ("full", "llm_judge"):
        for kind in ("rerun", "paraphrase"):
            rs = [r for r in rows if r[1] == sname and r[2].startswith(kind)]
            print(f"{sname:<10} {kind:<10} top-10 overlap {mean([r[4] for r in rs if r[4] is not None])}  verdict agreement {mean([r[5] for r in rs if r[5] is not None])}"
                  + (f"  fact overlap {mean([r[3] for r in rs])}  same slots {sum(r[6] == r[7] for r in rs)}/{len(rs)}" if kind == "paraphrase" else ""))
