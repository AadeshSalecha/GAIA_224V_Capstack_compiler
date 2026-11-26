"""Load interview-derived clauses from data/private/interviews/*.csv (git-ignored). See docs/05_interviews.md.

Only the clause, a short quote, the document title and a file id are stored; never document bodies or names.
Rows keep validated_at null, so none of them can eliminate a provider until a human validates them.
"""
import glob, os, csv
from common import ROOT, local
import build_clauses
import genesis

PRIV = os.path.join(ROOT, "data", "private", "interviews")
EXTRACTOR = "llm:claude-sonnet-subagent"
QUARANTINE = {"TARA-01915": "Alterra: the GAIA row is name-only and its identity is unconfirmed (docs/05_interviews.md)"}
FIELDS = {"geography", "sector", "instrument", "currency", "ticket_usd", "tenor_years", "exclusion"}

def rows(pattern):
    for path in sorted(glob.glob(os.path.join(PRIV, pattern))):
        with open(path, newline="", encoding="utf-8") as f:
            yield from csv.DictReader(f)

def num(v):
    try:
        return float(str(v).replace(",", "")) if str(v).strip() else None
    except ValueError:
        return None

def main():
    with local() as c:
        cur = c.cursor()
        cur.execute("delete from kb.mandate_clause where extractor = %s", (EXTRACTOR,))
        cur.execute("delete from kb.source_document where is_private")
        terms = {r[0] for r in cur.execute("select term_id from kb.vocab_term").fetchall()}
        idmap = dict(cur.execute("select source_canonical_id, canonical_id from gaia.provider_id_map").fetchall())
        default_conf = dict(cur.execute("select source_kind::text, default_confidence::text from kb.confidence_rule").fetchall())
        captured = "2026-09-17T00:00:00Z"   # the interview files were generated on this date
        docs, doc_date, log = {}, {}, []
        for d in rows("documents_p*.csv"):
            ref = d["drive_file_id"].strip()
            if not ref:
                continue
            if ref.startswith("granola:"):
                ref_store, cap = ref, "2026-11-11T00:00:00Z"
            else:
                ref_store, cap = "drive:" + ref, captured
            doc_id = cur.execute("""insert into kb.source_document (kind, title, ref, doc_date, captured_at, is_private, notes)
                                    values (%s,%s,%s,%s,%s,true,%s) returning source_document_id""",
                                 (d["kind"], d["title"], ref_store, d["doc_date"] or None, cap, d["note"] or None)).fetchone()[0]
            docs[ref], doc_date[ref] = doc_id, d["doc_date"] or None
            cid = idmap.get(d["canonical_id"].strip())
            if not cid:
                log.append(f"no provider for document '{d['title']}' ({d['institution']}); no clauses")
            elif d["is_capital_provider"].strip().lower() == "true":
                genesis.upsert_aliases(cur, [(cid,d["institution"],"interview_name")])
        n = skipped = 0
        for r in rows("clauses_p*.csv"):
            cid = idmap.get(r["canonical_id"].strip())
            field, pol = r["field"].strip(), r["polarity"].strip()
            vt, slot = r["value_term"].strip() or None, r["slot"].strip() or None
            vmin, vmax, vtext = num(r["value_min"]), num(r["value_max"]), r["value_text"].strip() or None
            if not cid or field not in FIELDS or pol not in ("allows", "only", "excludes") \
                    or (vt and vt not in terms) or (slot and slot not in terms) \
                    or all(v is None for v in (vt, vmin, vmax, vtext)):
                skipped += 1
                log.append(f"skipped clause: {r['institution']} {field} {pol} {vt or vtext or ''}")
                continue
            ref = r["drive_file_id"].strip()
            if ref and ref not in docs:   # e.g. Dhamana's secondary facts cite the Drive file, which has no document row yet
                docs[ref] = cur.execute("""insert into kb.source_document (kind, title, ref, captured_at, is_private, notes)
                                           values (%s,%s,%s,%s,true,%s) returning source_document_id""",
                                        (r["source_kind"], f"Drive notes for {r['institution']}", "drive:" + ref, captured,
                                         "Hyfin Drive notes; secondary source")).fetchone()[0]
            kind = r["source_kind"].strip()
            conf = r["confidence"].strip() or default_conf[kind]
            state = "quarantined" if cid in QUARANTINE else "observed"
            cur.execute("""insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max, value_text,
                           slot, state, as_of, captured_at, confidence, source_kind, source_document_id, evidence_quote, extractor,
                           source_scope_key)
                           values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                        (cid, field, pol, vt, vmin, vmax, (vtext or "") + (f" [{r['note']}]" if r["note"].strip() else "") or None,
                         slot, state, r["as_of"].strip() or doc_date.get(ref), captured, conf, kind, docs.get(ref),
                         r["evidence_quote"].strip() or None, EXTRACTOR,r["canonical_id"].strip()))
            n += 1
        for cid, why in QUARANTINE.items():
            log.append(f"quarantined all clauses for {cid}: {why}")
        build_clauses.apply_priors(cur)
        cur.execute("""update kb.mandate_clause m set scope_type=s.scope_type,country_scope=s.country_scope
                       from gaia.provider_source_scope s where m.source_scope_key=s.source_scope_key
                       and m.extractor=%s""", (EXTRACTOR,))
        print(f"interview clauses loaded: {n}, skipped: {skipped}, documents: {len(docs)}")
        for line in log:
            print("  ", line)
        for row in cur.execute("""select polarity, state, count(*), count(distinct canonical_id) from kb.mandate_clause
                                  where extractor = %s group by 1,2 order by 1""", (EXTRACTOR,)).fetchall():
            print("  ", *row)

if __name__ == "__main__":
    main()
