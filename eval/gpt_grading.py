"""Hand the grading to a judge from a different model family (GPT, run through Codex), then score its answers.

The systems under test use Claude, so a Claude grader may share their blind spots. This script removes Claude from the
grading loop: it writes self-contained, blind grading tasks to data/private/grading/, an outside agent (see
docs/evaluation.md, Blind grading) writes one answer per task, and `score` turns the answers into the same metrics as before.

  .venv/bin/python eval/gpt_grading.py export     write the task files (re-run after new systems produce output)
  .venv/bin/python eval/gpt_grading.py score      read the answer files, write eval/results/gpt_*.csv, print a summary

Three task types, each a JSONL file of tasks plus a JSONL file of answers with the same task_id:
  relevance  case studies: is this provider a plausible candidate for this slot of this data-room deal? (0-3)
  grounding  is every claim in this written rationale supported by the evidence its writer was given?
  heldout    held-out deals: is this provider a plausible candidate for this past deal? (0-3). Lets a system get credit
             for a right answer that is not the one historical investor.
Which system proposed what lives only in _key.json, which the grader must not read. Task order is shuffled.
"""
import csv, glob, json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("EVAL_USE_MAIN", "1")
from evaldb import RESULTS, ROOT

PRIV = os.path.join(ROOT, "data", "private")
DR = os.path.join(PRIV, "eval_datarooms")
OUT = os.path.join(PRIV, "grading")
TOP_DIR = os.path.join(PRIV, "heldout_top")

RUBRIC = """You are a climate-finance analyst screening capital providers for one slot of a deal. Grade how plausible it is that this provider would fill the slot, from the deal description and the provider record, using what you know about the institution as well.
3 = strong candidate: evidence it provides this instrument, in this country or region, for this kind of asset or borrower, at about this size.
2 = plausible candidate: the right kind of institution for this instrument and geography, nothing against it.
1 = weak: could in principle, but the market, size, instrument or sector focus is off.
0 = not a candidate: wrong kind of institution, clearly outside its mandate, or not a capital provider.
Give the grade and a one-sentence reason."""
CLAIMS = """You check whether a written rationale is supported by the evidence it was written from. Split the rationale into its distinct factual claims about the provider or about how the deal fits it. Count the claims (n_claims), how many are directly supported by the evidence or the deal description (n_supported), and how many the evidence contradicts (n_contradicted). A claim that the evidence neither supports nor contradicts counts in neither. List up to three unsupported claims verbatim."""


def _provider_ctx(cur, cid):
    row = cur.execute("select name, category, home_market, is_global, left(description, 700), left(mandate_text, 500) "
                      "from gaia.provider where canonical_id = %s", (cid,)).fetchone()
    if not row:
        return {"name": cid}, {}
    mand = cur.execute("select mandate from kb.provider_mandate_json where canonical_id = %s", (cid,)).fetchone()
    return dict(zip(["name", "category", "home_market", "is_global", "description", "mandate_text"], row)), (mand[0] if mand else {})


def _key(r):
    """A provider in a system's list: its canonical_id, or 'name:<name>' when a web baseline named one not in the DB."""
    return r.get("canonical_id") or "name:" + (r.get("name") or "?")


def export():
    from capstack.db import connect
    from capstack import explain
    os.makedirs(OUT, exist_ok=True)
    runs = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(DR, "casestudy_run_*.json")))]
    briefs = {o["slug"]: open(os.path.join(DR, f"{o['slug']}_brief.txt")).read() for o in runs}
    conn = connect(); cur = conn.cursor()
    ctx = {}
    def pctx(k):
        if k not in ctx:
            ctx[k] = _provider_ctx(cur, k) if not k.startswith("name:") else ({"name": k[5:], "note": "not in the database"}, {})
        return ctx[k]
    tasks, key = {"relevance": [], "grounding": [], "heldout": []}, {}

    # relevance: pool every system's top 10 per slot
    pool = {}
    for o in runs:
        for sname, slots in o["systems"].items():
            for s in slots:
                for r in s["top"][:10]:
                    pool.setdefault((o["slug"], s["slot"], _key(r)), {"label": s["label"], "by": set()})["by"].add(sname)
    for (slug, slot, k), v in pool.items():
        info, mand = pctx(k)
        tid = f"rel-{len(key):05d}"
        tasks["relevance"].append({"task_id": tid, "instructions": RUBRIC, "deal_brief": briefs[slug], "slot_to_fill": v["label"],
                                   "provider": info, "recorded_mandate_evidence": json.dumps(mand, default=str)[:7000]})
        key[tid] = {"type": "relevance", "dataroom": slug, "slot": slot, "provider_key": k, "provider": info.get("name"), "proposed_by": sorted(v["by"])}

    # grounding: the top 8 rationales per slot of every system that writes one
    for o in runs:
        for sname, slots in o["systems"].items():
            for s in slots:
                for r in s["top"][:8]:
                    if not r.get("rationale"):
                        continue
                    if sname == "llm_judge":
                        info, mand = pctx(_key(r)); ev = {"provider": info, "mandate": mand}
                    elif r.get("evidence") is not None:          # new baselines store what they saw
                        ev = r["evidence"]
                    elif r.get("rationale_by"):                    # the pipeline: the solver trace
                        ev = {"verdict": r["verdict"], "fields": explain.readable(r["fields"]), "assumptions": r["assumptions"],
                              "pivotal": r["pivotal"], "restrictions": explain.readable_list(r["restrictions"])}
                    else:
                        continue
                    tid = f"gr-{len(key):05d}"
                    tasks["grounding"].append({"task_id": tid, "instructions": CLAIMS, "deal": o["summary"] + "; slot: " + s["label"],
                                               "evidence_given_to_the_writer": json.dumps(ev, default=str)[:120000], "rationale": r["rationale"]})
                    key[tid] = {"type": "grounding", "dataroom": o["slug"], "slot": s["slot"], "system": sname,
                                "provider_key": _key(r), "provider": r.get("name"), "rationale": r["rationale"]}

    # heldout: pool every system's top 10 per deal, if the lists were saved (eval/heldout.py --save-top)
    deals = {r["deal_history_id"]: r for r in csv.DictReader(open(os.path.join(RESULTS, "heldout_deals.csv")))}
    hpool = {}
    for p in sorted(glob.glob(os.path.join(TOP_DIR, "*.jsonl"))):
        sname = os.path.basename(p)[:-6]
        for line in open(p):
            d = json.loads(line)
            for r in d["top"][:10]:
                rr = r if isinstance(r, dict) else {"canonical_id": r}
                hpool.setdefault((str(d["deal_history_id"]), _key(rr)), set()).add(sname)
    for (did, k), by in hpool.items():
        d = deals[did]
        amt = f"USD {float(d['amount_usd']) / 1e6:.1f}M" if d["amount_usd"] and d["amount_suspect"] != "True" else "amount not disclosed"
        info, mand = pctx(k)
        tid = f"ho-{len(key):05d}"
        tasks["heldout"].append({"task_id": tid, "instructions": RUBRIC,
                                 "deal_brief": f"A climate-related financing in {d['country']}: {d['instrument_term'].split(':')[1].replace('_', ' ')}, {amt}"
                                               + (f", {d['deal_year']}" if d["deal_year"] else "") + ".",
                                 "slot_to_fill": d["instrument_term"].split(":")[1].replace("_", " "),
                                 "provider": info, "recorded_mandate_evidence": json.dumps(mand, default=str)[:7000]})
        key[tid] = {"type": "heldout", "deal_history_id": did, "provider_key": k, "provider": info.get("name"),
                    "is_true_investor": k == d["investor_id"], "proposed_by": sorted(by)}
    conn.close()

    rnd = random.Random(224)
    for t, rows in tasks.items():
        rnd.shuffle(rows)
        with open(os.path.join(OUT, f"{t}_tasks.jsonl"), "w") as f:
            for r in rows:
                f.write(json.dumps(r, default=str) + "\n")
        print(f"{t:<10} {len(rows):>5} tasks -> {os.path.relpath(os.path.join(OUT, t + '_tasks.jsonl'), ROOT)}")
    json.dump(key, open(os.path.join(OUT, "_key.json"), "w"), indent=0, default=str)


def _answers(t):
    p = os.path.join(OUT, f"{t}_answers.jsonl")
    if not os.path.exists(p):
        return {}
    out = {}
    for line in open(p):
        if line.strip():
            a = json.loads(line); out[a["task_id"]] = a
    return out


def _ndcg(gs, ideal):
    idcg = sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(ideal)) or 1
    return sum((2 ** g - 1) / math.log2(i + 2) for i, g in enumerate(gs)) / idcg


def _qwk(a, b):
    """Quadratic-weighted Cohen's kappa for two lists of 0-3 grades."""
    n = len(a)
    if not n:
        return float("nan")
    O = [[0] * 4 for _ in range(4)]
    for x, y in zip(a, b):
        O[x][y] += 1
    ra = [sum(O[i]) for i in range(4)]; rb = [sum(O[i][j] for i in range(4)) for j in range(4)]
    num = sum((i - j) ** 2 * O[i][j] for i in range(4) for j in range(4))
    den = sum((i - j) ** 2 * ra[i] * rb[j] / n for i in range(4) for j in range(4))
    return 1 - num / den if den else float("nan")


def score():
    key = json.load(open(os.path.join(OUT, "_key.json")))
    runs = {json.load(open(p))["slug"]: json.load(open(p)) for p in sorted(glob.glob(os.path.join(DR, "casestudy_run_*.json")))}

    # ---- relevance on the data rooms
    rel = _answers("relevance")
    if rel:
        g = {(k["dataroom"], k["slot"], k["provider_key"]): int(rel[t]["grade"]) for t, k in key.items() if k["type"] == "relevance" and t in rel}
        with open(os.path.join(RESULTS, "gpt_casestudy_grades.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["dataroom", "slot", "provider_key", "provider", "grade", "reason", "proposed_by"])
            for t, k in sorted(key.items()):
                if k["type"] == "relevance" and t in rel:
                    w.writerow([k["dataroom"], k["slot"], k["provider_key"], k["provider"], rel[t]["grade"], rel[t].get("reason", ""), "|".join(k["proposed_by"])])
        metrics = []
        for slug, o in runs.items():
            for slot in {s["slot"] for sl in o["systems"].values() for s in sl}:
                ideal = sorted((v for (sl, st, _), v in g.items() if sl == slug and st == slot), reverse=True)[:10]
                for sname, sl in o["systems"].items():
                    s = next((x for x in sl if x["slot"] == slot), None)
                    gs = [g[(slug, slot, _key(r))] for r in (s["top"][:10] if s else []) if (slug, slot, _key(r)) in g]
                    if gs:
                        metrics.append({"dataroom": slug, "slot": slot, "system": sname, "n": len(gs), "mean_grade": sum(gs) / len(gs),
                                        "precision@10": sum(x >= 2 for x in gs) / len(gs), "strong@10": sum(x == 3 for x in gs), "ndcg@10": _ndcg(gs, ideal)})
        with open(os.path.join(RESULTS, "gpt_casestudy_metrics.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, list(metrics[0])); w.writeheader(); w.writerows(metrics)
        print(f"\nCase studies, GPT grader ({len(g)} graded pairs)\n{'system':<24}{'slots':>6}{'mean':>7}{'P@10':>7}{'nDCG@10':>9}")
        for sname in sorted({m["system"] for m in metrics}, key=lambda s: -sum(m["ndcg@10"] for m in metrics if m["system"] == s)):
            ms = [m for m in metrics if m["system"] == sname]
            print(f"{sname:<24}{len(ms):>6}{sum(m['mean_grade'] for m in ms)/len(ms):>7.2f}{sum(m['precision@10'] for m in ms)/len(ms):>7.2f}{sum(m['ndcg@10'] for m in ms)/len(ms):>9.2f}")
        cg = os.path.join(RESULTS, "casestudy_grades.csv")       # only present if a Claude grader was also run
        claude = {(r["dataroom"], r["slot"], r["canonical_id"]): int(r["grade"]) for r in csv.DictReader(open(cg))} if os.path.exists(cg) else {}
        both = [(claude[k], v) for k, v in g.items() if k in claude]
        if both:
            print(f"agreement with the Claude grader on {len(both)} shared pairs: exact {sum(a == b for a, b in both)/len(both):.0%}, "
                  f"within 1 {sum(abs(a - b) <= 1 for a, b in both)/len(both):.0%}, quadratic kappa {_qwk(*zip(*both)):.2f}")

    # ---- grounding
    gr = _answers("grounding")
    if gr:
        rows = [(k, gr[t]) for t, k in sorted(key.items()) if k["type"] == "grounding" and t in gr]
        with open(os.path.join(RESULTS, "gpt_grounding.csv"), "w", newline="") as f:
            w = csv.writer(f); w.writerow(["dataroom", "slot", "system", "provider_key", "provider", "n_claims", "n_supported", "n_contradicted", "unsupported_examples", "rationale"])
            for k, a in rows:
                w.writerow([k["dataroom"], k["slot"], k["system"], k["provider_key"], k["provider"], a["n_claims"], a["n_supported"], a["n_contradicted"],
                            " | ".join(a.get("unsupported_examples") or []), k["rationale"]])
        print(f"\nGrounding, GPT grader\n{'system':<24}{'rationales':>11}{'claims':>8}{'supported':>11}{'contradicted':>13}{'fully supp.':>12}")
        for sname in sorted({k["system"] for k, _ in rows}):
            rs = [a for k, a in rows if k["system"] == sname]
            nc, ns = sum(a["n_claims"] for a in rs), sum(a["n_supported"] for a in rs)
            print(f"{sname:<24}{len(rs):>11}{nc:>8}{ns:>6} ({ns/max(nc,1):.1%}){sum(a['n_contradicted'] for a in rs):>8}{sum(a['n_claims'] == a['n_supported'] for a in rs):>12}")

    # ---- held-out graded relevance
    ho = _answers("heldout")
    if ho:
        g = {(k["deal_history_id"], k["provider_key"]): int(ho[t]["grade"]) for t, k in key.items() if k["type"] == "heldout" and t in ho}
        true = [g[(k["deal_history_id"], k["provider_key"])] for t, k in key.items() if k["type"] == "heldout" and k["is_true_investor"] and t in ho]
        rows = []
        for p in sorted(glob.glob(os.path.join(TOP_DIR, "*.jsonl"))):
            sname = os.path.basename(p)[:-6]
            for line in open(p):
                d = json.loads(line); did = str(d["deal_history_id"])
                gs = [g[(did, _key(r if isinstance(r, dict) else {"canonical_id": r}))] for r in d["top"][:10]
                      if (did, _key(r if isinstance(r, dict) else {"canonical_id": r})) in g]
                ideal = sorted((v for (dd, _), v in g.items() if dd == did), reverse=True)[:10]
                if gs:
                    rows.append({"deal_history_id": did, "system": sname, "n": len(gs), "mean_grade": sum(gs) / len(gs),
                                 "precision@10": sum(x >= 2 for x in gs) / len(gs), "ndcg@10": _ndcg(gs, ideal)})
        with open(os.path.join(RESULTS, "gpt_heldout_graded.csv"), "w", newline="") as f:
            w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
        print(f"\nHeld-out deals, graded relevance of the top 10 (GPT grader, {len(g)} graded pairs)")
        if true:
            print(f"sanity check: the true historical investor got grade >= 2 in {sum(x >= 2 for x in true)}/{len(true)} cases")
        print(f"{'system':<24}{'deals':>6}{'mean':>7}{'P@10':>7}{'nDCG@10':>9}")
        for sname in sorted({r["system"] for r in rows}, key=lambda s: -sum(r["ndcg@10"] for r in rows if r["system"] == s)):
            rs = [r for r in rows if r["system"] == sname]
            print(f"{sname:<24}{len(rs):>6}{sum(r['mean_grade'] for r in rs)/len(rs):>7.2f}{sum(r['precision@10'] for r in rs)/len(rs):>7.2f}{sum(r['ndcg@10'] for r in rs)/len(rs):>9.2f}")
    if not (rel or gr or ho):
        print("No answer files yet in", os.path.relpath(OUT, ROOT))


if __name__ == "__main__":
    {"export": export, "score": score}[sys.argv[1] if len(sys.argv) > 1 else "export"]()
