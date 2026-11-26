"""Save and restore LLM-extracted clauses, so rebuilding the database does not repeat paid API calls.

  export: kb.mandate_clause rows with extractor like 'llm:claude-%' (not the interview rows) and the GAIA-text rows of
          kb.extraction_log -> data/snapshot/<date>/llm_clauses.csv, llm_extraction_log.csv
  import: load them back (skipping providers that no longer exist), add one kb.extraction_log row per web-research attempt
          from data/snapshot/<date>/web_enrichment.jsonl (including attempts that found nothing), set fields_found,
          then re-apply category priors.
"""
import csv, json, os, sys
from common import local, snapshot_dir
import build_clauses

COLS = ["canonical_id", "field", "polarity", "value_term", "value_min", "value_max", "value_text", "slot", "state", "as_of",
        "captured_at", "confidence", "source_kind", "evidence_quote", "evidence_url", "extractor", "validated_by", "validated_at"]
LOGCOLS = ["canonical_id", "extractor", "n_kept", "n_rejected", "input_tokens", "output_tokens", "note", "ran_at"]   # GAIA-text attempts
WHERE = "extractor like 'llm:claude-%%' and extractor <> 'llm:claude-sonnet-subagent'"
DDL = ("create table if not exists kb.extraction_log (attempt_id bigint generated always as identity primary key, "
       "canonical_id text not null, extractor text, n_findings int, n_kept int, n_rejected int, fields_found text[], "
       "input_tokens int, output_tokens int, note text, ran_at timestamptz default now())")
TEXT_ONLY = "extractor not like '%%:web%%'"     # web attempts are rebuilt from web_enrichment.jsonl, the source of truth

def export(snap):
    with local() as c, open(os.path.join(snap, "llm_clauses.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(COLS)
        n = 0
        for r in c.execute(f"select {', '.join(COLS)} from kb.mandate_clause where {WHERE.replace('%%', '%')} order by clause_id"):
            w.writerow(["" if v is None else v for v in r]); n += 1
        c.execute(DDL)
        with open(os.path.join(snap, "llm_extraction_log.csv"), "w", newline="") as g:
            w2 = csv.writer(g); w2.writerow(LOGCOLS)
            for r in c.execute(f"select {', '.join(LOGCOLS)} from kb.extraction_log where {TEXT_ONLY.replace('%%', '%')} order by ran_at, canonical_id"):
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
        idmap = dict(cur.execute("select source_canonical_id,canonical_id from gaia.provider_id_map").fetchall())
        n = 0
        for r in csv.DictReader(open(path, newline="")):
            source = r["canonical_id"]
            r["canonical_id"] = idmap.get(source, source)
            if r["canonical_id"] not in ids: continue
            cur.execute(f"insert into kb.mandate_clause ({', '.join(COLS)},source_scope_key) values ({', '.join(['%s'] * (len(COLS)+1))})",
                        [r[k] if r[k] != "" else None for k in COLS]+[source]); n += 1
        cur.execute("""update kb.mandate_clause m set scope_type=s.scope_type,country_scope=s.country_scope
                       from gaia.provider_source_scope s where m.source_scope_key=s.source_scope_key""")
        lp = os.path.join(snap, "llm_extraction_log.csv")
        if os.path.exists(lp):
            for r in csv.DictReader(open(lp, newline="")):
                r["canonical_id"] = idmap.get(r["canonical_id"],r["canonical_id"])
                if r["canonical_id"] in ids:
                    cur.execute(f"insert into kb.extraction_log ({', '.join(LOGCOLS)}) values ({', '.join(['%s'] * len(LOGCOLS))})",
                                [r[k] if r[k] != "" else None for k in LOGCOLS])
        nw = load_web_attempts(cur, snap, ids, idmap)
        set_fields_found(cur)
        build_clauses.apply_priors(cur)
    print(f"restored {n} LLM clauses; {nw} web-research attempts logged")


def web_attempt_row(rec):
    """One web_enrichment.jsonl line -> kb.extraction_log values."""
    ext = "llm:claude-sonnet-5-5:web-subagent" if rec.get("by") == "subagent" else "llm:claude-sonnet-5-5:web"
    f = rec.get("findings") or []
    kept = rec.get("clauses_kept") or 0
    note = "nothing found" if not f else "findings, none usable" if not kept else None
    return (rec["canonical_id"], ext, len(f), kept, sum(1 for x in f if not x.get("verified")), note, rec.get("ran_at"))


def load_web_attempts(cur, snap, ids, idmap=None):
    path = os.path.join(snap, "web_enrichment.jsonl")
    if not os.path.exists(path):
        return 0
    n = 0
    for line in open(path):
        if not line.strip():
            continue
        rec = json.loads(line)
        rec["canonical_id"] = (idmap or {}).get(rec["canonical_id"],rec["canonical_id"])
        if rec["canonical_id"] in ids:
            cur.execute("insert into kb.extraction_log (canonical_id, extractor, n_findings, n_kept, n_rejected, note, ran_at) "
                        "values (%s,%s,%s,%s,%s,%s,%s)", web_attempt_row(rec)); n += 1
    return n


def set_fields_found(cur):
    """Attempts that kept nothing found nothing; otherwise the fields of that provider's clauses from the same extractor
    (a provider has at most one successful attempt per extractor so far, so this is exact)."""
    cur.execute("update kb.extraction_log set fields_found = '{}' where fields_found is null and coalesce(n_kept, 0) = 0")
    cur.execute("""update kb.extraction_log l set fields_found = coalesce((select array_agg(distinct c.field::text order by c.field::text)
                   from kb.mandate_clause c where c.canonical_id = l.canonical_id and c.extractor = l.extractor), '{}')
                   where l.fields_found is null""")

if __name__ == "__main__":
    snap = snapshot_dir()
    (export if sys.argv[1] == "export" else load)(snap)
