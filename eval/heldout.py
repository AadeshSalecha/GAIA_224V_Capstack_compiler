"""Test 1: held-out deals. For each held-out deal, ask every system "who could fill this slot?" from the deal's
country, instrument and amount only, and record where the investor that actually did the deal ranks.

  python eval/heldout.py                 # the five systems that need no LLM, all deals
  python eval/heldout.py --llm-judge 30  # the LLM-judge baseline on every n-th deal (costs API money)
  python eval/heldout.py --systems llm_web,rag,agent,llm_judge --split test --sample 60 --save-top 20
        # the LLM baselines (eval/baselines.py) on a fixed sample: the first 60 deals of the test half in md5 order of
        # deal_history_id (sample_ids() below). Costs API money. Resumable: (deal, system) pairs already written are skipped.
  python eval/heldout.py --systems full_dealcount_1.6,full,rules_only,popularity_country --split test --sample 60 --save-top 20
        # the same sample's top-20 lists for the cheap systems, for graded-relevance judging later
Writes eval/results/heldout_ranks.csv (one row per deal and system); with --save-top N also
data/private/heldout_top/<system>.jsonl (one line per deal: its top N, with names and reasons where the system gives them).
"""
import argparse, csv, hashlib, json, os, sys, time, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from evaldb import RESULTS, OUTPUT, SCRATCH
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from capstack import pipeline
from capstack.db import connect

SYSTEMS = {   # name -> (system, config, top_k)
    "full": ("satir_verdict", {}, 300),
    "rules_only": ("rules_only", {}, 100000),
    "abl_no_missing_policy": ("satir_verdict", {"no_missing_policy": True}, 300),
    "abl_no_shortlist": ("satir_verdict", {"no_shortlist": True}, 300),
    "abl_trust_unvalidated": ("satir_verdict", {"trust_unvalidated": True}, 300),
}
for lam in (0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2):      # ranking variants: deal-count bonus (tuned on the dev half only)
    SYSTEMS[f"full_dealcount_{lam}"] = ("satir_verdict", {"weights": {"deal_count": lam}}, 300)
OUT = os.path.join(OUTPUT, "heldout_ranks.csv")      # OUTPUT is eval/results unless OFFLINE_SCRATCH is set
LLM_BASELINES = ("llm_web", "rag", "agent")        # eval/baselines.py
TOPDIR = os.path.join(SCRATCH, "heldout_top") if SCRATCH else \
    os.path.abspath(os.path.join(os.path.dirname(RESULTS), "..", "data", "private", "heldout_top"))


def split_of(d):
    """Fixed dev/test halves, by a hash of the row id."""
    import hashlib
    return "dev" if int(hashlib.md5(d["deal_history_id"].encode()).hexdigest(), 16) % 2 == 0 else "test"
COLS = ["deal_history_id", "system", "rank", "n_ranked", "target_verdict", "seconds"]


def deals():
    return list(csv.DictReader(open(os.path.join(RESULTS, "heldout_deals.csv"))))


def as_deal(d):
    slot = {"instrument": d["instrument_term"]}
    if d["amount_usd"] and d["amount_suspect"] != "True":
        slot["amount_usd"] = float(d["amount_usd"])
    return {"name": f"heldout {d['deal_history_id']}", "country": d["country_term"], "slots": [slot]}


def sample_ids(ds, split, n):
    """Fixed sample: the first n deals of one half, ordered by md5 of the deal_history_id."""
    sub = [d for d in ds if split is None or split_of(d) == split]
    return sorted(sub, key=lambda d: hashlib.md5(d["deal_history_id"].encode()).hexdigest())[:n]


_names = {}
def truth_of(d):
    """What the leakage check looks for: the investor's names, the counterparty and the amount."""
    from capstack.db import connect
    if d["investor_id"] not in _names:
        with connect() as c:
            _names[d["investor_id"]] = [r[0] for r in c.execute("select alias from gaia.provider_alias where canonical_id = %s",
                                                                (d["investor_id"],)).fetchall()]
    return {"investor_names": [d["investor"]] + _names[d["investor_id"]], "counterparty": d["counterparty_name"],
            "amount_usd": d["amount_usd"] if d["amount_usd"] and d["amount_suspect"] != "True" else None}


def one_llm(args):
    """One LLM baseline on one deal. Returns (rank row, top list)."""
    d, name, ntop = args
    import baselines as bl
    deal = as_deal(d)
    r = bl.run(name, deal, deal["slots"][0], truth=truth_of(d), heldout=True)
    return llm_row_top(d, name, r, ntop)


def llm_row_top(d, name, r, ntop):
    """The rank row and the saved top list of one LLM baseline result r (eval/baselines.py shape) on deal d."""
    rank = r["order"].index(d["investor_id"]) + 1 if d["investor_id"] in r["order"] else ""
    row = [d["deal_history_id"], name, rank, len(r["order"]), "", r["seconds"]]
    top = {"deal_history_id": d["deal_history_id"], "system": name, "rank": rank, "leak": r["leak"], "usd": r["usd"],
           "unresolved": r["unresolved"], "searches": r["searches"], "urls": r.get("urls", []),
           "top": [{k: it.get(k) for k in ("canonical_id", "name", "given_name", "reason")} for it in r["items"][:ntop or 20]]}
    return row, top


def one(args):
    d, name = args[:2]
    ntop = args[2] if len(args) > 2 else 0
    if name in LLM_BASELINES:
        return one_llm((d, name, ntop))
    system, config, top_k = SYSTEMS[name] if name in SYSTEMS else ("llm_judge", {"judge_top": 20}, 300)
    t = time.time()
    for attempt in range(6):          # the local Postgres container has crashed under load; wait and retry
        try:
            res = pipeline.run(deal=as_deal(d), system=system, config=config, top_k=top_k, llm_explain=False)
            break
        except Exception as e:
            if "Operational" not in type(e).__name__ or attempt == 5:
                raise
            time.sleep(45)
    results = res["slots"][0]["results"]
    hit = next((r for r in results if r["canonical_id"] == d["investor_id"]), None)
    row = [d["deal_history_id"], name, hit["rank"] if hit else "", len(results), (hit or {}).get("verdict") or "", round(time.time() - t, 2)]
    if len(args) == 2:
        return row
    top = {"deal_history_id": d["deal_history_id"], "system": name, "rank": row[2],
           "top": [{"canonical_id": r["canonical_id"], "name": r["provider"].get("name"), "verdict": r.get("verdict"),
                    "reason": r.get("rationale") or ""} for r in results[:ntop]]}
    return row, top


def popularity_top(d, ntop):
    from capstack.db import connect
    with connect() as c:
        rows = c.execute("""select d.investor_id, p.name, count(*) filter (where d.instrument_term = %s), count(*)
                            from gaia.deal_history d join gaia.provider p on p.canonical_id = d.investor_id
                            where lower(d.country) = lower(%s) group by 1, 2 order by 3 desc, 4 desc, 1 limit %s""",
                         (d["instrument_term"], d["country"], ntop)).fetchall()
    return {"deal_history_id": d["deal_history_id"], "system": "popularity_country",
            "top": [{"canonical_id": cid, "name": n, "reason": f"{k} recorded deals in this country with this instrument, {t} in all"}
                    for cid, n, k, t in rows]}


def save_tops(tops):
    os.makedirs(TOPDIR, exist_ok=True)
    for t in tops:
        with open(os.path.join(TOPDIR, f"{t['system']}.jsonl"), "a") as f:
            f.write(json.dumps(t, default=str) + "\n")


def tops_done():
    done = set()
    if os.path.isdir(TOPDIR):
        for fn in os.listdir(TOPDIR):
            for line in open(os.path.join(TOPDIR, fn)):
                t = json.loads(line); done.add((t["deal_history_id"], t["system"]))
    return done


def baselines(ds):
    """Two lookups with no mandate knowledge: most deals overall, and most deals in this country with this instrument."""
    rows = []
    with connect() as c:
        overall = [r[0] for r in c.execute("select investor_id from gaia.deal_history where investor_id is not null "
                                           "group by 1 order by count(*) desc, 1").fetchall()]
        for d in ds:
            rows.append([d["deal_history_id"], "popularity_overall",
                         overall.index(d["investor_id"]) + 1 if d["investor_id"] in overall else "", len(overall), "", 0])
            local = [r[0] for r in c.execute(
                """select investor_id from gaia.deal_history where investor_id is not null and lower(country) = lower(%s)
                   group by 1 order by count(*) filter (where instrument_term = %s) desc, count(*) desc, 1""",
                (d["country"], d["instrument_term"])).fetchall()]
            rows.append([d["deal_history_id"], "popularity_country",
                         local.index(d["investor_id"]) + 1 if d["investor_id"] in local else "", len(local), "", 0])
    return rows


def append(rows):
    new = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(COLS)
        w.writerows(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--llm-judge", type=int, default=0, help="run the LLM-judge baseline on this many deals")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--systems", help="comma-separated system names (default: the five non-LLM systems)")
    ap.add_argument("--split", choices=["dev", "test"], help="only this half of the deals")
    ap.add_argument("--sample", type=int, default=0, help="the first N deals of the (split's) md5 order; a fixed sample")
    ap.add_argument("--save-top", type=int, default=0, help="also save each system's top N per deal to data/private/heldout_top/")
    a = ap.parse_args()
    ds = deals()
    if a.sample:
        ds = sample_ids(ds, a.split, a.sample)
        a.split = None
    if a.limit:
        ds = ds[:a.limit]
    if a.split:
        ds = [d for d in ds if split_of(d) == a.split]
    names = a.systems.split(",") if a.systems else [s for s in SYSTEMS if not s.startswith("full_dealcount")]
    if a.llm_judge:
        usage = {"in": 0, "out": 0, "calls": 0}
        lock = threading.Lock()
        orig = pipeline.llm_judge
        def counted(*args, **kw):
            j, u = orig(*args, **kw)
            with lock:
                usage["in"] += u.input_tokens; usage["out"] += u.output_tokens; usage["calls"] += 1
            return j, u
        pipeline.llm_judge = counted
        step = max(1, len(ds) // a.llm_judge)
        sub = ds[::step][:a.llm_judge]
        with ThreadPoolExecutor(6) as ex:
            rows = list(ex.map(one, [(d, "llm_judge") for d in sub]))
        append(rows)
        print("llm_judge on", len(sub), "deals;", usage)
    elif a.save_top or any(n in LLM_BASELINES or n == "llm_judge" for n in names):
        # LLM baselines and/or top-N lists. Threads (the LLM calls wait on the network; Z3 is locked in verdict.py).
        done = {(r["deal_history_id"], r["system"]) for r in csv.DictReader(open(OUT))} if os.path.exists(OUT) else set()
        tdone = tops_done() if a.save_top else set()
        need = lambda d, s: (d["deal_history_id"], s) not in done or (a.save_top and (d["deal_history_id"], s) not in tdone)
        if "popularity_country" in names:
            if a.save_top:
                save_tops([popularity_top(d, a.save_top) for d in ds if (d["deal_history_id"], "popularity_country") not in tdone])
            names = [n for n in names if n != "popularity_country"]
        jobs = [(d, s, a.save_top or 20) for s in names for d in ds if need(d, s)]
        print(len(jobs), "jobs", flush=True)
        t0 = time.time()
        with ThreadPoolExecutor(a.workers) as ex:
            for i, res in enumerate(ex.map(one, jobs), 1):
                row, top = res
                if (row[0], row[1]) not in done:
                    append([row])
                if a.save_top:
                    save_tops([top])
                print(i, "/", len(jobs), row[1], row[0], "rank", row[2], round(time.time() - t0), "s", flush=True)
        try:
            import baselines as bl
            print("cost", json.dumps(bl.cost))
        except Exception:
            pass
    else:
        done = set()
        if os.path.exists(OUT):       # resume: skip (deal, system) pairs already written
            done = {(r["deal_history_id"], r["system"]) for r in csv.DictReader(open(OUT))}
        # the two popularity lookups, for deals that do not have them yet (the file may exist already, e.g. written
        # first by eval/offline.py consume)
        append(baselines([d for d in ds if (d["deal_history_id"], "popularity_overall") not in done]))
        jobs = [(d, s) for s in names for d in ds if (d["deal_history_id"], s) not in done]
        t0 = time.time()
        with ProcessPoolExecutor(a.workers) as ex:
            buf = []
            for i, row in enumerate(ex.map(one, jobs, chunksize=4), 1):
                buf.append(row)
                if i % 25 == 0:
                    append(buf); buf = []
                    print(i, "/", len(jobs), round(time.time() - t0), "s", flush=True)
            append(buf)
