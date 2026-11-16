# Batch ca2: 3 tasks from stage casestudy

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

## TASK task_id: casestudy/oyika/agent/1

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/oyika/agent/1" --hide "oyika" "<one SQL query>"

### USER
Capital-stack slot: Equity (direct). Country of the project: Indonesia. Sector: Battery swapping, Electric two-wheelers.

Deal brief:
Deal brief: Oyika Pte. Ltd. (Singapore; operations in Indonesia)

Oyika runs a capital-light Battery-as-a-Service platform for electric two-wheelers used by high-utilisation delivery riders in Indonesia. It does not manufacture bikes or batteries. Riders buy a bike through a licensed local financing partner (about US$60 per month over roughly 36 months) and pay a battery-swap subscription (about US$38 per month). The financing partner originates and holds the rider loans and bears rider credit risk; Oyika owns the swap stations and batteries. The company reports about US$25M invested to date (about US$22M of it equity in 2019-2024), existing swap infrastructure that could serve about 5,000 riders against about 1,000 on the road, and a target of FY2027 group break-even.

What is being raised (a staged green, asset-backed debt facility, in US dollars):
- Pilot tranche: US$600K, about 36-month amortisation, to fund roughly 500 e-bikes through risk-bearing financing partners; gated on 6-12 months of pilot performance.
- Scale tranche: US$5M, 36-month amortisation, drawn down against pilot performance, expandable to US$10M.
- Security: first charge over serial-trackable e-bikes, batteries and swap stations; repayment from rider cash flows. Debt seniority and interest rate are not stated. The stated portfolio yield of about 12% a year is the asset yield, not a facility price.
- A concurrent pre-IPO equity raise is mentioned (amount not stated), along with a possible Catalist listing.

Stage: operating, unit economics described as positive; USD amounts as stated (no separate USD equivalent needed). Facility currency: USD (implied by the US$ amounts; not separately stated).


## TASK task_id: casestudy/solshare/agent/0

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/solshare/agent/0" --hide "solshare" "<one SQL query>"

### USER
Capital-stack slot: Equity (direct). Size: about USD 3.5 million. Currency: US dollar. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

Deal brief:
SOLshare is a Bangladesh-based green utility and technology company (Dhaka operating entity, Singapore parent) working at the nexus of energy and transport. It has two lines: (1) SOLmobility, leasing IoT-enabled lithium (LFP) batteries on pay-as-you-go terms to Bangladesh's electric three-wheeler (rickshaw) drivers and charging garages, with a planned virtual power plant (V2G) layer; and (2) SOLroof, commercial and industrial rooftop solar under OPEX (25-year PPA) or CAPEX models. Reported progress: 25+ MWp solar installed, 55 charging-garage partners, 99.7% portfolio collection rate, a live VPP pilot. A utility MoU and expression of interest cover a 17.8 kWp solar-plus-battery V2G pilot garage in Dhaka, scaling to 10 and then 100+ sites; SOLshare states it finances the pilot at no cost to the utility.

Raise 1 (corporate, pitch deck): USD 3.5M of equity for 20% (USD 17.5M pre-money), 70% for battery procurement and SPV capitalisation. Tenor not applicable; facility currency USD.

Raise 2 (asset financing, financial model): a new SPV ("E3") would own the batteries for a first deployment of 1,000 batteries, requiring about USD 1.22M (USD 1.11M batteries plus about USD 0.11M infrastructure). The model repays the financier from lease collections over 8 quarterly payments (about 2 years): modelled as amortising debt at 11.2% (project IRR 11.9%) or a bullet at 6.2%. Revenue is in BDT, hardware costs in USD, with a BDT/USD assumption of 122.78. The instrument is not formally fixed; debt-like and equity-like structures are shown. Longer-term plan: 1 million batteries and 250 MWp solar by 2030; no total capital requirement stated. Guarantees, mezzanine and grants for this raise: not stated.


## TASK task_id: casestudy/solshare/agent/1

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/solshare/agent/1" --hide "solshare" "<one SQL query>"

### USER
Capital-stack slot: Debt. Size: about USD 1.2 million. Tenor: 2 years. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

Deal brief:
SOLshare is a Bangladesh-based green utility and technology company (Dhaka operating entity, Singapore parent) working at the nexus of energy and transport. It has two lines: (1) SOLmobility, leasing IoT-enabled lithium (LFP) batteries on pay-as-you-go terms to Bangladesh's electric three-wheeler (rickshaw) drivers and charging garages, with a planned virtual power plant (V2G) layer; and (2) SOLroof, commercial and industrial rooftop solar under OPEX (25-year PPA) or CAPEX models. Reported progress: 25+ MWp solar installed, 55 charging-garage partners, 99.7% portfolio collection rate, a live VPP pilot. A utility MoU and expression of interest cover a 17.8 kWp solar-plus-battery V2G pilot garage in Dhaka, scaling to 10 and then 100+ sites; SOLshare states it finances the pilot at no cost to the utility.

Raise 1 (corporate, pitch deck): USD 3.5M of equity for 20% (USD 17.5M pre-money), 70% for battery procurement and SPV capitalisation. Tenor not applicable; facility currency USD.

Raise 2 (asset financing, financial model): a new SPV ("E3") would own the batteries for a first deployment of 1,000 batteries, requiring about USD 1.22M (USD 1.11M batteries plus about USD 0.11M infrastructure). The model repays the financier from lease collections over 8 quarterly payments (about 2 years): modelled as amortising debt at 11.2% (project IRR 11.9%) or a bullet at 6.2%. Revenue is in BDT, hardware costs in USD, with a BDT/USD assumption of 122.78. The instrument is not formally fixed; debt-like and equity-like structures are shown. Longer-term plan: 1 million batteries and 250 MWp solar by 2030; no total capital requirement stated. Guarantees, mezzanine and grants for this raise: not stated.

