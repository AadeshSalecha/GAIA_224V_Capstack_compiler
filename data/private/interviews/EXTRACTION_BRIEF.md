# Interview extraction brief (for subagents)

Goal: turn investor interview files into typed mandate clauses for a capital-provider database.
Project: /Users/aadeshsalecha/Documents/GitHub/GAIA_224V. Read `docs/05_interviews.md` and the clause
semantics section of `docs/04_mandate_layer.md` first.

## Source
Google Drive folder id `1iC5ORYxDFyz3E5AJJpifr6z0UMisHCq0` ("Tara D2 Structured Interviews"), subfolder
"Individual Interviews": 29 .docx files named `NN-Institution.docx`. Use the Google Drive connector tools
(search for tools whose names contain `search_files` and `read_file_content`; load them with ToolSearch).
Read-only: never create, edit, share or trash anything in Drive.

## Privacy (hard rules)
- Never write personal names, emails, phone numbers or document bodies to disk. Refer to people by role only.
- Quotes: verbatim, under 40 words, and must not contain a person's name or candid remarks about a named third party.
- Write only under `data/private/interviews/`. Do not use web search. Do not send anything anywhere.

## Output files (CSV, Python csv module, UTF-8, header row)

`data/private/interviews/documents_<part>.csv`:
`drive_file_id,title,kind,doc_date,institution,canonical_id,is_capital_provider,note`
- kind: `interview` (a call or written notes), `pitchbook` (marketing material, no interview), `desk_research`.
- doc_date: the interview date if the file states one (YYYY-MM-DD), else empty. Do not use the file's creation date.
- canonical_id: from `data/curation/id_lookup.csv` (rows with list = interview; prefer match_type = entity). You may
  confirm with a read-only query:
  `docker exec gaia224v-db psql -U gaia -d gaia224v -Atc "select p.canonical_id, p.name, p.category, p.home_market from gaia.provider p where p.name ilike '%X%' or exists (select 1 from gaia.provider_alias a where a.canonical_id = p.canonical_id and a.alias ilike '%X%') limit 10"`.
  Pass any id through `select canonical_id from gaia.provider_id_map where source_canonical_id = '<id>'` and use the result.
  Leave empty if the institution is not in the database; never guess.
- is_capital_provider: false for think tanks and originators/borrowers (e.g. CPI, Electrum, Ecofy); they get a document row but no clauses.

`data/private/interviews/clauses_<part>.csv`:
`institution,canonical_id,field,polarity,value_term,value_min,value_max,value_text,slot,as_of,confidence,source_kind,evidence_quote,drive_file_id,note`
- One row per stated fact about what THIS institution can or cannot finance. Skip opinions about the market or about others.
- field: geography | sector | instrument | currency | ticket_usd | tenor_years | exclusion
- polarity: `allows` (has done / can do; includes past deals given as examples), `only` (explicit restriction to a set or range),
  `excludes` (explicit refusal). Use only/excludes solely for explicit limits ("we cannot go below $10M", "ASEAN+3 only").
- value_term (for geography, sector, instrument, currency), exactly one of:
  - geography: geo:global, geo:emerging_markets, geo:asia, geo:africa, geo:asean_plus_3, geo:asean, geo:south_asia, geo:east_africa,
    geo:indonesia, geo:philippines, geo:thailand, geo:vietnam, geo:cambodia, geo:singapore, geo:japan, geo:bangladesh, geo:pakistan,
    geo:india, geo:kenya, geo:tanzania, geo:uganda, geo:rwanda
  - sector: sector:climate_assets, sector:power, sector:mobility, sector:asset_finance, sector:adjacent, or a leaf:
    sector:power_rooftop_residential, sector:power_ci_solar, sector:power_shs_offgrid_paygo, sector:power_minigrid, sector:power_btm_storage,
    sector:power_solar_irrigation_pue, sector:power_energy_efficiency, sector:power_utility_scale_re, sector:mob_e2w, sector:mob_e3w,
    sector:mob_ebus, sector:mob_ev_cars_fleets, sector:mob_charging, sector:mob_battery_swap, sector:adj_clean_cooking,
    sector:adj_green_buildings, sector:adj_agri, sector:cap_ice_moto_finance, sector:cap_consumer_durable_finance, sector:cap_msme_equipment_finance
  - instrument: instr:debt, instr:senior_debt, instr:subordinated_debt (mezzanine), instr:equity, instr:fund_equity, instr:guarantee, instr:grant_ta, instr:insurance
  - currency: ccy:hard, ccy:local, ccy:usd, ccy:eur, ccy:jpy, or a local code ccy:idr, php, thb, vnd, bdt, pkr, kes, tzs, ugx, rwf, inr, khr, sgd
  If a stated value has no term in this list, put it in value_text and leave value_term empty (do not invent terms).
- value_min / value_max: numbers only. ticket_usd in US dollars (e.g. 10000000); convert only when the currency is stated and
  obvious, otherwise put the raw statement in value_text. tenor_years in years. Either bound may be empty.
- value_text: required for field = exclusion (short plain statement, e.g. "no coal"); optional elsewhere.
- slot: an instrument term when a ticket, tenor or currency statement applies to one instrument only; else empty.
- as_of: the interview date if stated, else empty.
- confidence: leave empty to take the default for the source kind; set `low` when the statement is vague or second-hand.
- source_kind: interview | pitchbook | desk_research (same as the document's kind).
- note: a few words when useful (e.g. "example deal", "said about a hypothetical structure").
- Never invent a value. If the file says "No relevant discussion found" for a question, write nothing for it.

## Final reply
A short table: file, institution, kind, canonical_id (or "not in database"), number of clauses; then any institution you
could not resolve and anything odd. No document text, no personal names.
