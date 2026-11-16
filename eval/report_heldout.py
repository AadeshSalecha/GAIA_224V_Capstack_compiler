"""Summarise eval/results/heldout_ranks.csv into eval/results/heldout_summary.csv and print it."""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaldb import RESULTS

deals = {d["deal_history_id"]: d for d in csv.DictReader(open(os.path.join(RESULTS, "heldout_deals.csv")))}
rows = list(csv.DictReader(open(os.path.join(RESULTS, "heldout_ranks.csv"))))
def group(d):
    n = int(d["investor_deals_total"])
    return "frequent (10+ deals)" if n >= 10 else "occasional (4-9)" if n >= 4 else "rare (1-3)"
judge_ids = {r["deal_history_id"] for r in rows if r["system"] == "llm_judge"}
order = ["popularity_overall", "popularity_country", "rules_only", "full_dealcount_0.05", "full", "abl_no_missing_policy", "abl_no_shortlist",
         "abl_trust_unvalidated", "llm_judge", "rag", "llm_web", "agent"]
out = []
def summarise(label, keep):
    for s in order:
        rs = [r for r in rows if r["system"] == s and keep(deals[r["deal_history_id"]], r)]
        if not rs:
            continue
        ranks = [int(r["rank"]) if r["rank"] else None for r in rs]
        rec = lambda k: round(sum(1 for x in ranks if x and x <= k) / len(ranks), 3)
        out.append({"subset": label, "system": s, "n_deals": len(rs), "recall@5": rec(5), "recall@10": rec(10), "recall@20": rec(20),
                    "recall@50": rec(50), "recall@100": rec(100), "recall@300": rec(300), "MRR": round(sum(1 / x for x in ranks if x) / len(ranks), 3),
                    "mean_seconds": round(sum(float(r["seconds"]) for r in rs) / len(rs), 1)})
summarise("all deals", lambda d, r: True)
for g in ("frequent (10+ deals)", "occasional (4-9)", "rare (1-3)"):
    summarise(g, lambda d, r, g=g: group(d) == g)
summarise("DFI disclosures", lambda d, r: d["source"] == "dfi_dashboard")
summarise("dossier deals", lambda d, r: d["source"] == "gaia_dossier")
# the LLM baselines ran on the first deals of the test half: compare every system on exactly those deals
for label, sysname in (("RAG subset", "rag"), ("LLM-judge subset", "llm_judge"), ("web and agent subset", "agent")):
    ids = {r["deal_history_id"] for r in rows if r["system"] == sysname}
    if ids:
        summarise(label, lambda d, r, ids=ids: r["deal_history_id"] in ids)
with open(os.path.join(RESULTS, "heldout_summary.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0].keys())); w.writeheader(); w.writerows(out)
last = None
for o in out:
    if o["subset"] != last:
        print(f"\n{o['subset']}  (n={o['n_deals']})"); last = o["subset"]
    print(f"  {o['system']:<24} R@5 {o['recall@5']:.3f}  R@10 {o['recall@10']:.3f}  R@20 {o['recall@20']:.3f}  R@50 {o['recall@50']:.3f}  R@100 {o['recall@100']:.3f}  R@300 {o['recall@300']:.3f}  MRR {o['MRR']:.3f}  {o['mean_seconds']}s")
