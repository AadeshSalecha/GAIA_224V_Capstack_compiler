"""Export the GAIA tables this project needs from Supabase to CSV. Read-only (SELECT only).

Usage: .venv/bin/python scripts/export_snapshot.py [YYYY-MM-DD]
Writes data/snapshot/<date>/*.csv plus meta.json. Personal-data columns are never selected.
"""
import csv, json, os, sys, datetime
from sb import connect

ROOT = os.path.join(os.path.dirname(__file__), "..")
day = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
only = set(sys.argv[2:])   # optional: export only these tables into an existing snapshot
out = os.path.join(ROOT, "data", "snapshot", day)
os.makedirs(out, exist_ok=True)

EMPTY = "nullif(nullif(nullif(btrim({0}), ''), 'nan'), 'None')"
def sr(key):  # a source_records.row_json text field, cleaned
    return EMPTY.format("row_json->>'%s'" % key)

QUERIES = {
 # all active institutions, no contact / decision-maker / engagement columns
 "institutions": """
   select canonical_id, name, imported_name, investor_type_raw, investor_type_resolved, category_source,
          inferred_country, layer, source_type, source, description, investment_criteria_mandate,
          preference_notes, core_relevant_track_record, structure_mapped, stage_mapped,
          sector_vertical_mapped, target_geography_mapped, min_check_size, max_check_size, aum_usd_b,
          website, website_status, search_volume, consumer_facing, consumer_facing_conf,
          energy_climate, energy_climate_conf, validation_status, tier, family_controlled,
          registry_extras::text as registry_extras, provenance, source_url, updated_at
   from v_institutions where status = 'active'""",
 # every id with its status, so merged-away upstream ids still resolve and orphans can be detected
 "institution_status": "select canonical_id, name, status, merged_into from institutions",
 "aliases": "select canonical_id, alias, alias_norm, kind from institution_aliases",
 "labels": "select label_id, kind, group_name, description from labels",
 "sector_scores": "select canonical_id, run, label_id, p, basis from sector_scores",
 "evidence": "select canonical_id, run, label_id, url, quote, source_type, as_of from evidence",
 "sector_research": "select canonical_id, run, summary from sector_research where summary is not null",
 "dossiers": """
   select id as dossier_id, country, name, canonical_id, role_hint, financing_model, summary, writeup,
          core_products::text as core_products, funding_and_partners::text as funding_and_partners,
          funding_gap_evidence, citations::text as citations, web_verified, non_traditional,
          exclude_reason, tara_outbound::text as tara_outbound
   from cefr_dossiers""",
 "transactions": """
   select txn_key, investor_canonical_id, investor_name, counterparty_name, counterparty_canonical_id,
          role, instrument, amount, currency, country, deal_year, source_url, dossier_id
   from transactions""",
 "role_tags": """
   select canonical_id, cefr_role, role_confidence, relevant_pakistan_p, relevant_bangladesh_p,
          relevant_indonesia_p, relevant_philippines_p, relevant_thailand_p, relevant_vietnam_p,
          relevant_japan_p
   from cefr_role_tags where canonical_id is not null""",
 "category_confidence": """
   select canonical_id, confidence, 'override' as src, created_at from category_overrides
     where canonical_id is not null
   union all
   select canonical_id, confidence, 'llm' as src, created_at from llm_classifications
     where canonical_id is not null""",
 # only the text fields used for backfill and the orphan check; never contact fields
 "source_records": f"""
   select canonical_id, name, inferred_country, layer,
          {sr('Description')} as description,
          {sr('Investment criteria/mandate')} as mandate_text,
          {sr('Preference Notes/Specialization')} as preference_notes,
          {sr('CORE-relevant portfolio/track record')} as track_record,
          {sr('Website')} as website
   from source_records""",
}

meta = {"taken_at": None, "source": "supabase:mpraefffesshegofgfbr", "rows": {}}
with connect() as c:
    meta["taken_at"] = c.execute("select now()").fetchone()[0].isoformat()
    for name, q in QUERIES.items():
        if only and name not in only:
            continue
        cur = c.execute(q)
        cols = [d.name for d in cur.description]
        n = 0
        with open(os.path.join(out, name + ".csv"), "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(cols)
            for row in cur:
                w.writerow(["" if v is None else v for v in row])
                n += 1
        meta["rows"][name] = n
        print(f"{name}: {n}")
mp = os.path.join(out, "meta.json")
if only and os.path.exists(mp):
    old = json.load(open(mp)); old["rows"].update(meta["rows"]); meta = old
json.dump(meta, open(mp, "w"), indent=1)
print("snapshot written to", out)
