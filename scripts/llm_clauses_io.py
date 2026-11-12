"""Save and restore LLM-extracted clauses, so rebuilding the database does not repeat paid API calls.

  export: kb.mandate_clause rows with extractor like 'llm:claude-%' (not the interview rows) and kb.extraction_log
          -> data/snapshot/<date>/llm_clauses.csv, llm_extraction_log.csv
  import: load them back (skipping providers that no longer exist), then re-apply category priors.
"""
import csv, os, sys
from common import local, snapshot_dir
import build_clauses

COLS = ["canonical_id", "field", "polarity", "value_term", "value_min", "value_max", "value_text", "slot", "state", "as_of",
        "captured_at", "confidence", "source_kind", "evidence_quote", "evidence_url", "extractor", "validated_by", "validated_at"]
LOGCOLS = ["canonical_id", "extractor", "n_kept", "n_rejected", "input_tokens", "output_tokens", "note", "ran_at"]
WHERE = "extractor like 'llm:claude-%%' and extractor <> 'llm:claude-sonnet-subagent'"
DDL = ("create table if not exists kb.extraction_log (canonical_id text primary key, extractor text, n_kept int, "
       "n_rejected int, input_tokens int, output_tokens int, note text, ran_at timestamptz default now())")

def export(snap):
    with local() as c, open(os.path.join(snap, "llm_clauses.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        n = 0
        for r in c.execute(f"select {', '.join(COLS)} from kb.mandate_clause where {WHERE.replace('%%', '%')} order by clause_id"):
            w.writerow(["" if v is None else v for v in r]); n += 1
        c.execute(DDL)
        with open(os.path.join(snap, "llm_extraction_log.csv"), "w", newline="") as g:
            w2 = csv.writer(g); w2.writerow(LOGCOLS)
            for r in c.execute(f"select {', '.join(LOGCOLS)} from kb.extraction_log"):
                w2.writerow(["" if v is None else v for v in r])
    print(f"exported {n} LLM clauses to {snap}")

def load(snap):
    path = os.path.join(snap, "llm_clauses.csv")
    if not os.path.exists(path):
        print("no llm_clauses.csv in the snapshot; run scripts/extract_mandates.py to create LLM clauses"); return
    with local() as c:
        cur = c.cursor()
        cur.execute(DDL)
        cur.execute(f"delete from kb.mandate_clause where {WHERE}")
        cur.execute("truncate kb.extraction_log")
        ids = {r[0] for r in cur.execute("select canonical_id from gaia.provider").fetchall()}
        n = 0
        for r in csv.DictReader(open(path, newline="")):
            if r["canonical_id"] not in ids: continue
            cur.execute(f"insert into kb.mandate_clause ({', '.join(COLS)}) values ({', '.join(['%s'] * len(COLS))})",
                        [r[k] if r[k] != "" else None for k in COLS]); n += 1
        lp = os.path.join(snap, "llm_extraction_log.csv")
        if os.path.exists(lp):
            for r in csv.DictReader(open(lp, newline="")):
                if r["canonical_id"] in ids:
                    cur.execute(f"insert into kb.extraction_log ({', '.join(LOGCOLS)}) values ({', '.join(['%s'] * len(LOGCOLS))}) on conflict do nothing",
                                [r[k] if r[k] != "" else None for k in LOGCOLS])
        build_clauses.apply_priors(cur)
    print(f"restored {n} LLM clauses")

if __name__ == "__main__":
    snap = snapshot_dir()
    (export if sys.argv[1] == "export" else load)(snap)
