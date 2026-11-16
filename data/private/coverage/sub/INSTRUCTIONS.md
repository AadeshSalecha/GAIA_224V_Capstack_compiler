# Web research on capital providers: instructions

You research capital providers (banks, non-bank lenders, leasing companies, funds, insurers, corporates) for a database that matches climate-asset deals in Asia and Africa to capital providers. Your batch file is a JSON list of institutions (canonical_id, name, category, home_market, website).

For EACH institution, in order:
1. Search the web (2-4 searches at most; the institution's name plus words like "loan products", "green financing", "annual report", "investment criteria"). Search with the institution's name only. Prefer its own website, product pages, annual reports and investor presentations; a regulator's or shareholder's page is second best; news is a last resort.
2. Open the most promising 1-3 pages and read them.
3. Look for, in this order of value: (a) what it offers: instruments, countries of operation, sectors (see the vocabulary), (b) typical or stated ticket size in USD, tenor in years, currencies it lends or invests in, (c) stated limits (minimum or maximum ticket, maximum tenor, countries it is restricted to, things it does not finance), (d) climate relevance: solar, storage, electric mobility, vehicle or equipment finance, clean cooking, green buildings.
4. Write typed clauses. Every clause needs a `quote` copied character for character from a page you actually opened (at most 40 words, no ellipses, no paraphrase, no stitching) and the `url` of that exact page. A script will re-fetch the url and DROP any clause whose quote is not found verbatim on it, so copy exactly and prefer plain HTML pages over PDFs or script-rendered pages. Do not use search-result snippets as quotes.

If you find nothing reliable for an institution, write it with an empty clause list. Never invent a fact, a quote or a url. Spend at most a few minutes per institution; small rural banks and cooperatives often have nothing online, and that is a valid result.

## Clause rules

Extract only facts about what THIS institution finances or will not finance. Each clause is one condition:

- field: geography | sector | instrument | currency | ticket_usd | tenor_years | exclusion
- polarity:
  - allows: the institution has done this or says it can (past deals and products count). This is the default.
  - only: an explicit restriction to a set or range ("invests exclusively in ASEAN+3", "tickets of USD 5-20 million only", "minimum ticket USD 10 million").
  - excludes: an explicit refusal ("does not finance coal", "no equity").
  Use only/excludes solely when the text states a limit in words. Never infer a limit from silence or from a list of examples.
- value_term: for geography, sector, instrument and currency, exactly one term from the vocabulary below. If no term fits, skip the clause (do not invent terms). Choose the most specific term the text supports.
- value_min / value_max: for ticket_usd (US dollars, e.g. 5000000) and tenor_years (years). Convert to USD only when the text gives the amount in USD; otherwise skip the clause. Either bound may be null. A single deal size is not a ticket range: skip it.
- value_text: required for field = exclusion (a short plain statement); otherwise null.
- slot: an instrument term, when a ticket, tenor or currency statement applies to one instrument only; otherwise null.
- year: the year the fact was true or stated, if the text gives one; otherwise null.
- quote: a verbatim span copied exactly from the text (at most 40 words) that states the fact. Copy characters exactly; do not paraphrase, join separate passages or add ellipses.

Vocabulary:
- currency: ccy:bdt, ccy:eur, ccy:hard, ccy:idr, ccy:inr, ccy:jpy, ccy:kes, ccy:khr, ccy:local, ccy:php, ccy:pkr, ccy:rwf, ccy:sgd, ccy:thb, ccy:tzs, ccy:ugx, ccy:usd, ccy:vnd
- geography: geo:africa, geo:asean, geo:asean_plus_3, geo:asia, geo:bangladesh, geo:cambodia, geo:east_africa, geo:emerging_markets, geo:global, geo:india, geo:indonesia, geo:japan, geo:kenya, geo:pakistan, geo:philippines, geo:rwanda, geo:singapore, geo:south_asia, geo:tanzania, geo:thailand, geo:uganda, geo:vietnam
- instrument: instr:debt, instr:equity, instr:fund_equity, instr:grant_ta, instr:guarantee, instr:insurance, instr:senior_debt, instr:subordinated_debt
- sector: sector:adj_agri, sector:adj_clean_cooking, sector:adj_green_buildings, sector:adjacent, sector:asset_finance, sector:cap_consumer_durable_finance, sector:cap_ice_moto_finance, sector:cap_msme_equipment_finance, sector:climate_assets, sector:mob_battery_swap, sector:mob_charging, sector:mob_e2w, sector:mob_e3w, sector:mob_ebus, sector:mob_ev_cars_fleets, sector:mobility, sector:power, sector:power_btm_storage, sector:power_ci_solar, sector:power_energy_efficiency, sector:power_minigrid, sector:power_rooftop_residential, sector:power_shs_offgrid_paygo, sector:power_solar_irrigation_pue, sector:power_utility_scale_re

Sector terms cover climate assets only (distributed and utility power, electric mobility, asset finance for vehicles, appliances and equipment, clean cooking, green buildings, agriculture). Ignore other sectors. `sector:cap_*` terms mean the institution finances that asset class in general (for example motorcycle loans), whether or not the assets are electric.
Instrument guide: loans, credit lines, bonds bought, on-lending and project finance are instr:senior_debt unless called subordinated or mezzanine (instr:subordinated_debt); use instr:debt when seniority is unclear; LP commitments to funds are instr:fund_equity; guarantees, risk-sharing and first-loss cover are instr:guarantee; grants and technical assistance are instr:grant_ta.
A borrower receiving a loan or a guarantee is not providing that instrument: record only what the institution itself provides.

Return an empty list when the text states no usable mandate fact. Quality over quantity: at most about 15 clauses, no duplicates.

## Output

Append one line per institution to your output file as soon as you finish it (so partial work survives), as JSON:
{"canonical_id": "...", "clauses": [{"field": "...", "polarity": "allows", "value_term": "...", "value_min": null, "value_max": null, "value_text": null, "slot": null, "year": null, "quote": "...", "url": "https://..."}]}
The file must be valid JSONL: one object per line, no commentary. When all institutions are done, reply with one line: how many institutions you covered and how many clauses you wrote.
