# Batch ca1: 3 tasks from stage casestudy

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

## TASK task_id: casestudy/ci_solar_fund/agent/1

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/ci_solar_fund/agent/1" --hide "ci solar fund|off-grid renewable energy ii (ore ii)" "<one SQL query>"

### USER
Capital-stack slot: Grant / technical assistance. Country of the project: Asia. Sector: Commercial and industrial solar.

Deal brief:
Deal brief: Off-grid Renewable Energy II (ORE II), C&I Solar Fund for Bangladesh and Nepal

ORE II is a EUR 20M equity fund managed by OneTrueValue. It invests in energy service companies (ESCOs) that finance rooftop solar for commercial and industrial clients, with a special focus on the textile and garment industry, under power purchase agreements with no upfront client cost. Geography targets: about 50% Bangladesh, 10-20% Nepal and 30-40% a third South or South-East Asian country. The manager reports an existing portfolio of about 12MW across 30 C&I projects in Nepal and 4MW across 9 projects in Bangladesh (first project financed in 2024), a prior EUR 2M fund (ORE I) described as done, and a pipeline of about 60 projects (35MW) in Nepal and 25 projects (45MW) in Bangladesh. The fund aims for 40MW of rooftop solar over three years, and for about 80MW under management in total.

What is being raised:
- Fund equity: EUR 20M, in euros. EUR 1M raised so far; first close at EUR 10M. USD equivalent: not stated.
- Fund term: 10 years (5-year investment period plus 5-year harvest). Targeted net IRR to investors: 11-13% in EUR. Fees: 2% management fee on deployed capital, 20% carry above a 7% hurdle.
- Investment instrument: equity only, with majority stakes in each ESCO. The ESCOs are expected to refinance with local bank debt; amounts and tenors of that debt are not stated.
- A grant-funded technical assistance facility and impact-linked finance are described; amounts not stated.
- A possible Phase III fund of an additional EUR 40M is mentioned.

Stage: fund in first-close fundraising, with operating assets already in place.


## TASK task_id: casestudy/gridless/agent/0

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/gridless/agent/0" --hide "gridless" "<one SQL query>"

### USER
Capital-stack slot: Debt. Size: about USD 5.0 million. Currency: US dollar. Country of the project: Africa. Sector: Mini-grids, Distributed and utility power.

Deal brief:
Deal brief: Gridless (Kenya-based; operations in Africa)

Gridless places containerised bitcoin-mining units on rural renewable power plants (mainly micro-hydro, with geothermal and biomass also mentioned) whose output is otherwise stranded or under-used. Revenue is shared 70% to Gridless and 30% to the energy partner. The deck reports 3MW across six sites in Kenya, Malawi and Zambia, cumulative capacity of 8MW by 2025 after adding sites in Guinea and the DR Congo, and a plan of 16MW in 2026 and 26MW by 2028. Stated 2025 mining revenue is $1.2M, with a net loss of $0.5M.

Next stage: Gridless intends to build and own the power generation itself, using a separate vehicle (Outpost Power) "to access traditional project financing". A separate pilot brief describes a 75kW solar plus 373kWh storage microgrid in Korr, Kenya, anchored by a 10kW AI-inference server and about 30kW of bitcoin mining, with total capex of about $369,000 and year-one EBITDA of about $6,000. How the pilot is to be funded is not stated.

What is being raised:
- Convertible note (equity-linked, instrument at corporate level): $5M, in USD. Use of funds: $0.5M general operations, $1.25M new mining operations, $3.25M owned energy development. Tenor, interest rate, discount and conversion terms: not stated.
- Project-level financing for owned energy (via the separate vehicle): amount, instrument and tenor not stated.
- Korr pilot ($369,000 capex): instrument, tenor and facility currency not stated.

Stage: operating sites in several countries, loss-making, raising corporate growth capital before moving into asset ownership. USD equivalent: amounts are given in USD.


## TASK task_id: casestudy/oyika/agent/0

TOOL RULES: Tools: run_sql = the SQL COMMAND below (read-only, database gaia224v; returns up to 200 rows as JSON, 10-second timeout), at most 12 queries for this task (the wrapper counts them and refuses more), plus web search (at most 5 searches). Never reach the database any other way (no psql, docker or Python). These are not available and the wrapper refuses queries that mention them: the run schema (run.*), gaia.dossier, gaia.evidence, track_record, research_summary, pg_* catalogs and information_schema. Web queries: institutions, instruments, countries, sectors and deal terms only; never the words Hyfin or GAIA or any person's name.

SQL COMMAND (your run_sql tool): .venv/bin/python eval/sql_ro.py --db main --task "casestudy/oyika/agent/0" --hide "oyika" "<one SQL query>"

### USER
Capital-stack slot: Debt. Size: USD 5.0 million to USD 10.0 million. Tenor: 3 years. Currency: US dollar. Country of the project: Indonesia. Sector: Battery swapping, Electric two-wheelers.

Deal brief:
Deal brief: Oyika Pte. Ltd. (Singapore; operations in Indonesia)

Oyika runs a capital-light Battery-as-a-Service platform for electric two-wheelers used by high-utilisation delivery riders in Indonesia. It does not manufacture bikes or batteries. Riders buy a bike through a licensed local financing partner (about US$60 per month over roughly 36 months) and pay a battery-swap subscription (about US$38 per month). The financing partner originates and holds the rider loans and bears rider credit risk; Oyika owns the swap stations and batteries. The company reports about US$25M invested to date (about US$22M of it equity in 2019-2024), existing swap infrastructure that could serve about 5,000 riders against about 1,000 on the road, and a target of FY2027 group break-even.

What is being raised (a staged green, asset-backed debt facility, in US dollars):
- Pilot tranche: US$600K, about 36-month amortisation, to fund roughly 500 e-bikes through risk-bearing financing partners; gated on 6-12 months of pilot performance.
- Scale tranche: US$5M, 36-month amortisation, drawn down against pilot performance, expandable to US$10M.
- Security: first charge over serial-trackable e-bikes, batteries and swap stations; repayment from rider cash flows. Debt seniority and interest rate are not stated. The stated portfolio yield of about 12% a year is the asset yield, not a facility price.
- A concurrent pre-IPO equity raise is mentioned (amount not stated), along with a possible Catalist listing.

Stage: operating, unit economics described as positive; USD amounts as stated (no separate USD equivalent needed). Facility currency: USD (implied by the US$ amounts; not separately stated).

