# Batch ca3: 2 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst with a database of about 4,700 capital providers and a web search tool. Find the capital providers most likely to fill one slot of a deal's capital stack: those that provide this instrument, in this country or region, for this kind of asset, at about this size. Query the database with run_sql (several focused queries; the schema is below), check the strongest candidates on the web if useful, then stop. You have at most 12 turns.
Finish with ONLY a JSON array (no prose, no code fence) of up to 25 objects, best first: [{"canonical_id": "<id from gaia.provider>", "name": "<name>", "reason": "<one or two sentences: why it fits, citing what the database or the web showed>"}]

Postgres, read-only. Main tables (others exist but are not needed):
gaia.provider(canonical_id text pk, name, category, home_market (one of 11 markets or null), is_global bool, is_capital_provider bool -- only rows with true are candidates, description, mandate_text, website, min_check_raw, max_check_raw, aum_raw)
gaia.provider_alias(canonical_id, alias, alias_norm -- lower-case, punctuation removed)
gaia.deal_history(investor_id -> provider, investor_name, counterparty_name, country text e.g. 'Vietnam', sector_raw, role_raw, instrument_term, amount_usd, deal_year, source)
kb.vocab_term(term_id e.g. 'geo:vietnam','sector:mob_e2w','instr:senior_debt','ccy:vnd', kind geography|sector|instrument|currency, label, parent_id)
kb.vocab_ancestor(term_id, ancestor_id, depth) -- closure table: ancestor_id covers term_id (depth 0 = itself)
kb.mandate_clause_current(clause_id, canonical_id, field geography|sector|instrument|currency|ticket_usd|tenor_years|exclusion, polarity allows|only|excludes, value_term, value_min, value_max, value_text, slot -- instrument the clause applies to, null = all, state observed|imputed, confidence, source_kind, evidence_quote, validated_at)
kb.provider_mandate_json(canonical_id, mandate jsonb) -- all current clauses of a provider grouped by field
A clause value matches a deal value when it equals it or is an ancestor of it (use kb.vocab_ancestor). 'allows' = evidence it does this; 'only' = restricted to these values; 'excludes' = never. Imputed clauses are category defaults, not evidence.

## ANSWER FORMAT (every task)

The system prompt asks for a JSON array; put that array in `items`, and also report `sql_queries`, `searches`, `urls` and `evidence`. Your only database tool is the command under SQL COMMAND (it stands for run_sql).
JSON schema: {"$defs":{"AgentItem":{"properties":{"canonical_id":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"description":"The provider's canonical_id from gaia.provider.","title":"Canonical Id"},"name":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"description":"The provider's name.","title":"Name"},"reason":{"description":"One or two sentences: why it fits, citing what the database or the web showed.","title":"Reason","type":"string"}},"required":["reason"],"title":"AgentItem","type":"object"}},"properties":{"items":{"description":"The JSON array the system prompt asks for (up to 25, best first).","items":{"$ref":"#/$defs/AgentItem"},"title":"Items","type":"array"},"sql_queries":{"description":"Every SQL query you ran through eval/sql_ro.py, in order.","items":{"type":"string"},"title":"Sql Queries","type":"array"},"searches":{"description":"Every web search query you ran, in order (empty if none).","items":{"type":"string"},"title":"Searches","type":"array"},"urls":{"description":"Every URL you opened or relied on (empty if none).","items":{"type":"string"},"title":"Urls","type":"array"},"evidence":{"description":"Verbatim excerpts of web results you relied on (SQL results are logged by the wrapper; no need to copy them); empty if no web search.","title":"Evidence","type":"string"}},"required":["items","sql_queries","searches","urls","evidence"],"title":"AgentAnswer","type":"object"}

## TASK task_id: casestudy/xsolar/agent/0

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/xsolar/agent/0" --hide "xsolar" "<one SQL query>"

### USER
Capital-stack slot: Senior debt. Size: about USD 3.0 million. Tenor: 8 years. Country of the project: Vietnam. Sector: Commercial and industrial solar, Behind-the-meter storage.

Deal brief:
XSolar is a Vietnam-based developer-owner of commercial rooftop solar for small and medium businesses (gyms, hotels, retail, offices, F&B chains) in Ho Chi Minh City. It sells a zero-capex subscription/lease: customers pay at a 15-35% discount to the grid tariff, and XSolar owns the assets and the contracted cash flows (about 5.75-year weighted contract term, 25-year asset life). Battery storage (about 1 MWh live, partner-funded and asset-light) and an energy-efficiency software line are upside outside the core.

Track record (June 2026): about 130 live rooftops, about 6 MWp solar, about 1 MWp added per month, EBITDA-positive since Q1-2026, no payment defaults reported. Capex is about USD 252/kWp. Targets are about 76 MWp by 2027 and about 390 MWp by 2031. Solar is also being built through a 49%-owned, consolidated JV with a listed strategic partner (about 20 MWp pipeline).

The raise: about USD 19M over roughly 18 months across debt and equity, with amounts "open, to be structured". A seed equity round of USD 1.6M has already closed (June 2026).
- Senior project debt: near-term draw of up to about USD 3M this year; the model assumes long-term debt at about 70% of capex, 8-year tenor, about 10% interest, with a principal grace period in 2026-27. Facility currency is not stated for new debt (existing local facilities are in VND; the model is in USD).
- Equity (Series A): USD 6M in Q1-2027 and USD 8M in Q1-2028 per the model; the summary gives no separate equity figure.
- Optional: direct investment in storage assets, terms not stated.
Use of proceeds: mainly new rooftop capex. Guarantees, mezzanine and grants: not stated.


## TASK task_id: casestudy/xsolar/agent/1

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/xsolar/agent/1" --hide "xsolar" "<one SQL query>"

### USER
Capital-stack slot: Equity (direct). Size: about USD 8.0 million. Country of the project: Vietnam. Sector: Commercial and industrial solar, Behind-the-meter storage.

Deal brief:
XSolar is a Vietnam-based developer-owner of commercial rooftop solar for small and medium businesses (gyms, hotels, retail, offices, F&B chains) in Ho Chi Minh City. It sells a zero-capex subscription/lease: customers pay at a 15-35% discount to the grid tariff, and XSolar owns the assets and the contracted cash flows (about 5.75-year weighted contract term, 25-year asset life). Battery storage (about 1 MWh live, partner-funded and asset-light) and an energy-efficiency software line are upside outside the core.

Track record (June 2026): about 130 live rooftops, about 6 MWp solar, about 1 MWp added per month, EBITDA-positive since Q1-2026, no payment defaults reported. Capex is about USD 252/kWp. Targets are about 76 MWp by 2027 and about 390 MWp by 2031. Solar is also being built through a 49%-owned, consolidated JV with a listed strategic partner (about 20 MWp pipeline).

The raise: about USD 19M over roughly 18 months across debt and equity, with amounts "open, to be structured". A seed equity round of USD 1.6M has already closed (June 2026).
- Senior project debt: near-term draw of up to about USD 3M this year; the model assumes long-term debt at about 70% of capex, 8-year tenor, about 10% interest, with a principal grace period in 2026-27. Facility currency is not stated for new debt (existing local facilities are in VND; the model is in USD).
- Equity (Series A): USD 6M in Q1-2027 and USD 8M in Q1-2028 per the model; the summary gives no separate equity figure.
- Optional: direct investment in storage assets, terms not stated.
Use of proceeds: mainly new rooftop capex. Guarantees, mezzanine and grants: not stated.

