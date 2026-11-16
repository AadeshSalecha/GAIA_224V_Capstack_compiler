"""Pick the held-out deals, remove them from the evaluation database and rebuild the clauses that came from deals.

Test set: disclosed deals with a resolved investor, a mapped instrument and a country in the vocabulary;
at most 5 per investor (chosen by a hash of the row id, so the choice is fixed), so one prolific DFI
cannot dominate. Writes eval/results/heldout_deals.csv.
"""
import csv, os
from evaldb import RESULTS
import psycopg, common, build_clauses

PICK = """
select * from (
  select d.deal_history_id, d.investor_id, p.name as investor, p.category, d.counterparty_name, d.country, t.term_id as country_term,
         d.instrument_term, d.amount_usd, d.amount_suspect, d.deal_year, d.source,
         count(*) over (partition by d.investor_id) as investor_deals_total,
         row_number() over (partition by d.investor_id order by md5(d.deal_history_id::text)) as rn
  from gaia.deal_history d
  join gaia.provider p on p.canonical_id = d.investor_id and p.is_capital_provider
  join kb.vocab_term t on t.kind = 'geography' and lower(t.label) = lower(d.country)
  where d.instrument_term is not null
) x where rn <= 5 order by deal_history_id
"""

with common.local() as c:
    assert c.info.dbname.endswith("_eval")
    cur = c.cursor()
    # the copy must still hold every deal of the main database (a second run would hold out deals twice)
    with psycopg.connect(common.LOCAL_DB_URL.rstrip("/")[:-len("_eval")]) as main:
        n_main = main.execute("select count(*) from gaia.deal_history").fetchone()[0]
    if cur.execute("select count(*) from gaia.deal_history").fetchone()[0] != n_main:
        raise SystemExit("deal history already reduced; recreate the evaluation database first (scripts/make_eval_db.sh)")
    cur.execute(PICK)
    cols = [d.name for d in cur.description]
    rows = cur.fetchall()
    with open(os.path.join(RESULTS, "heldout_deals.csv"), "w", newline="") as f:
        w = csv.writer(f); w.writerow(cols); w.writerows(rows)
    cur.execute("delete from gaia.deal_history where deal_history_id = any(%s)", ([r[0] for r in rows],))
    # A quote from desk or web research about the investor can describe the held-out deal itself. Remove every such
    # clause from this copy: any clause of a held-out investor whose quote names that deal's counterparty.
    leak = 0
    for r in rows:
        inv, cp = r[1], (r[4] or "")
        names = {n.strip().lower() for n in (cp, cp.split("(")[0], cp.split("/")[0]) if len(n.strip()) >= 5}
        for n in names:
            leak += cur.execute("delete from kb.mandate_clause where canonical_id = %s and extractor <> 'import' "
                                "and position(%s in lower(coalesce(evidence_quote, ''))) > 0", (inv, n)).rowcount
    print("clauses removed because their quote names a held-out counterparty:", leak)
    print("held out", len(rows), "deals from", len({r[1] for r in rows}), "investors; remaining deals:",
          cur.execute("select count(*) from gaia.deal_history").fetchone()[0])
build_clauses.main()      # rebuilds regulatory, deal-history and GAIA-field clauses, then category priors
with common.local() as c:
    print("observed_deal clauses now:", c.execute("select count(*) from kb.mandate_clause_current where source_kind = 'observed_deal'").fetchone()[0],
          "| current clauses:", c.execute("select count(*) from kb.mandate_clause_current").fetchone()[0])
