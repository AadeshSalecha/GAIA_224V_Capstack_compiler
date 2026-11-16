# Batch ci0: 6 tasks from stage consistency_intake

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You translate a deal brief written by an investment analyst into a fixed schema for a matching system. The deal is a climate-asset financing (for example an electric two-wheeler leasing company or a rooftop solar portfolio) that needs capital providers for each slot of its capital stack.

Fill only what the brief states. If the brief does not state something, leave it null or leave the list empty. Never guess, infer from typical deals, or fill a default.

- name: a short name for the deal, taken from the brief.
- country: the geography term for the country where the assets or the borrower operate.
- sectors: the climate-asset sector terms the deal's assets fall under, most specific first. One entry per distinct asset type.
- slots: one entry per piece of the capital stack the brief says it is raising or needs (for example senior debt, mezzanine, equity, a guarantee, a grant). For each: the instrument term; the amount in US dollars (min and max equal when one figure is given; convert only if the brief gives USD or an explicit exchange rate); the tenor in years; the currency term if the brief says what currency that slot is in.
- Every *_quote and quote field is a verbatim span copied exactly from the brief that states that fact. A fact without a span will be discarded.

Use exactly these terms:
- geography: geo:africa, geo:asean, geo:asean_plus_3, geo:asia, geo:bangladesh, geo:cambodia, geo:east_africa, geo:emerging_markets, geo:global, geo:india, geo:indonesia, geo:japan, geo:kenya, geo:pakistan, geo:philippines, geo:rwanda, geo:singapore, geo:south_asia, geo:tanzania, geo:thailand, geo:uganda, geo:vietnam
- sector: sector:adj_agri, sector:adj_clean_cooking, sector:adj_green_buildings, sector:adjacent, sector:asset_finance, sector:cap_consumer_durable_finance, sector:cap_ice_moto_finance, sector:cap_msme_equipment_finance, sector:climate_assets, sector:mob_battery_swap, sector:mob_charging, sector:mob_e2w, sector:mob_e3w, sector:mob_ebus, sector:mob_ev_cars_fleets, sector:mobility, sector:power, sector:power_btm_storage, sector:power_ci_solar, sector:power_energy_efficiency, sector:power_minigrid, sector:power_rooftop_residential, sector:power_shs_offgrid_paygo, sector:power_solar_irrigation_pue, sector:power_utility_scale_re
- instrument: instr:debt, instr:equity, instr:fund_equity, instr:grant_ta, instr:guarantee, instr:insurance, instr:senior_debt, instr:subordinated_debt
- currency: ccy:bdt, ccy:eur, ccy:hard, ccy:idr, ccy:inr, ccy:jpy, ccy:kes, ccy:khr, ccy:local, ccy:php, ccy:pkr, ccy:rwf, ccy:sgd, ccy:thb, ccy:tzs, ccy:ugx, ccy:usd, ccy:vnd

Instrument guide: a mezzanine or subordinated tranche is instr:subordinated_debt; use instr:debt only when the brief does not say whether debt is senior or subordinated; a credit guarantee, first-loss cover or risk-sharing facility is instr:guarantee; a grant or technical assistance is instr:grant_ta; an LP commitment to a fund is instr:fund_equity. Currency: use ccy:local or ccy:hard when the brief says "local currency" or "hard currency" without naming one.

## ANSWER FORMAT (every task)

Answer with one JSON object in the schema below (a DealIntake). Copy every quote verbatim from the brief.
JSON schema: {"$defs":{"SectorFact":{"properties":{"term":{"title":"Term","type":"string"},"quote":{"title":"Quote","type":"string"}},"required":["term","quote"],"title":"SectorFact","type":"object"},"Slot":{"properties":{"instrument":{"title":"Instrument","type":"string"},"amount_usd_min":{"anyOf":[{"type":"number"},{"type":"null"}],"default":null,"title":"Amount Usd Min"},"amount_usd_max":{"anyOf":[{"type":"number"},{"type":"null"}],"default":null,"title":"Amount Usd Max"},"amount_quote":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Amount Quote"},"tenor_years_min":{"anyOf":[{"type":"number"},{"type":"null"}],"default":null,"title":"Tenor Years Min"},"tenor_years_max":{"anyOf":[{"type":"number"},{"type":"null"}],"default":null,"title":"Tenor Years Max"},"tenor_quote":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Tenor Quote"},"currency":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Currency"},"currency_quote":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Currency Quote"},"quote":{"title":"Quote","type":"string"}},"required":["instrument","quote"],"title":"Slot","type":"object"}},"properties":{"name":{"title":"Name","type":"string"},"country":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Country"},"country_quote":{"anyOf":[{"type":"string"},{"type":"null"}],"default":null,"title":"Country Quote"},"sectors":{"items":{"$ref":"#/$defs/SectorFact"},"title":"Sectors","type":"array"},"slots":{"items":{"$ref":"#/$defs/Slot"},"title":"Slots","type":"array"}},"required":["name","sectors","slots"],"title":"DealIntake","type":"object"}

## TASK task_id: consistency_intake/basigo/0

### USER
Deal brief: BasiGo (Kenya and Rwanda)

BasiGo, founded in Nairobi in 2021, assembles electric buses, coaches and vans in Kenya and leases them to private operators and savings co-operatives on a pay-as-you-drive per-kilometre lease that includes charging and maintenance. It also operates 60 DC fast chargers. Fleet: 136 vehicles in service and 43 in production in May 2026 (more than 150 by October 2026), with over 1,200 reservations. Reported 2025 revenue was $3.0M with EBITDA of about negative $4.5M; the plan is group break-even in 2027 at about 500 vehicles. To date it reports $38M of equity and $23M of debt raised.

Current financing: debt lenders fund the operating companies; a Kenyan bank also buys buses and leases them back to BasiGo for a fixed fee (a back-to-back lease), in local currency.

What is being raised:
- Series B equity: $18M, in USD, alongside the AssetCo. The documents describe its status as not known.
- Proposed AssetCo: two off-balance-sheet special purpose vehicles funded by "infrastructure capital", one buying vehicles and one buying chargers, leasing back to BasiGo for a fixed monthly USD fee sized to give investors an asset-backed USD IRR above 20%. BasiGo keeps utilisation and FX risk. Amount: not stated by BasiGo (the plan implies about 4,800 vehicles and 840 chargers over 2027-2030; an internal analyst brief floats a first close of roughly $25-30M, which is an illustration, not a company figure). Instrument split and tenor: not stated. The deck's per-bus model assumes 65% leverage at 10% over six years.
- Equity need: the deck states about $20M of further equity into BasiGo to fund the plan to 2030.

Facility currency: USD for the SPV lease fee and Series B; Kenyan shillings for the existing bank leases. Stage: growth, loss-making, raising Series B and structuring an AssetCo.


## TASK task_id: consistency_intake/basigo/1

### USER
(Version 1)

Deal brief: BasiGo (Kenya and Rwanda)

Facility currency: USD for the SPV lease fee and Series B; Kenyan shillings for the existing bank leases. Stage: growth, loss-making, raising Series B and structuring an AssetCo.

What is being raised:
- Proposed AssetCo: two off-balance-sheet special purpose vehicles funded by "infrastructure capital", one buying vehicles and one buying chargers, leasing back to BasiGo for a fixed monthly USD fee sized to give investors an asset-backed USD IRR above 20%. BasiGo keeps utilisation and FX risk. Amount: not stated by BasiGo (the plan implies about 4,800 vehicles and 840 chargers over 2027-2030; an internal analyst brief floats a first close of roughly $25-30M, which is an illustration, not a company figure). Instrument split and tenor: not stated. The deck's per-bus model assumes 65% leverage at 10% over six years.
- Equity need: the deck states about $20M of further equity into BasiGo to fund the plan to 2030.
- Series B equity: $18M, in USD, alongside the AssetCo. The documents describe its status as not known.

Current financing: debt lenders fund the operating companies; a Kenyan bank also buys buses and leases them back to BasiGo for a fixed fee (a back-to-back lease), in local currency.

BasiGo was founded in Nairobi in 2021. It assembles electric buses, coaches and vans in Kenya and leases them to private operators and savings co-operatives on a pay-as-you-drive per-kilometre lease that includes charging and maintenance, and it also operates 60 DC fast chargers. In May 2026 the fleet stood at 136 vehicles in service and 43 in production (more than 150 by October 2026), with over 1,200 reservations. Reported 2025 revenue was $3.0M with EBITDA of about negative $4.5M; the plan is group break-even in 2027 at about 500 vehicles. To date it reports $38M of equity and $23M of debt raised.

## TASK task_id: consistency_intake/basigo/2

### USER
(Version 2)

Deal brief: BasiGo (Kenya and Rwanda)

Stage: growth, loss-making, raising Series B and structuring an AssetCo. Facility currency: USD for the SPV lease fee and Series B; Kenyan shillings for the existing bank leases.

Current financing: the operating companies are funded by debt lenders; in addition, a Kenyan bank buys buses and leases them back to BasiGo for a fixed fee (a back-to-back lease), in local currency.

BasiGo is a Nairobi-founded (2021) company that assembles electric buses, coaches and vans in Kenya. It leases them to private operators and savings co-operatives on a pay-as-you-drive per-kilometre lease that includes charging and maintenance, and it also runs 60 DC fast chargers. As of May 2026 the fleet comprised 136 vehicles in service and 43 in production (more than 150 by October 2026), and reservations exceed 1,200. Reported 2025 revenue was $3.0M with EBITDA of about negative $4.5M; the plan is group break-even in 2027 at about 500 vehicles. It reports $38M of equity and $23M of debt raised to date.

What is being raised:
- Equity need: the deck states about $20M of further equity into BasiGo to fund the plan to 2030.
- Proposed AssetCo: two off-balance-sheet special purpose vehicles funded by "infrastructure capital" - one buying vehicles, one buying chargers - leasing back to BasiGo for a fixed monthly USD fee sized to give investors an asset-backed USD IRR above 20%. BasiGo keeps utilisation and FX risk. Amount: not stated by BasiGo (the plan implies about 4,800 vehicles and 840 chargers over 2027-2030; an internal analyst brief floats a first close of roughly $25-30M, which is an illustration, not a company figure). Instrument split and tenor: not stated. The deck's per-bus model assumes 65% leverage at 10% over six years.
- Series B equity: $18M, in USD, alongside the AssetCo. The documents describe its status as not known.

## TASK task_id: consistency_intake/oyika/0

### USER
Deal brief: Oyika Pte. Ltd. (Singapore; operations in Indonesia)

Oyika runs a capital-light Battery-as-a-Service platform for electric two-wheelers used by high-utilisation delivery riders in Indonesia. It does not manufacture bikes or batteries. Riders buy a bike through a licensed local financing partner (about US$60 per month over roughly 36 months) and pay a battery-swap subscription (about US$38 per month). The financing partner originates and holds the rider loans and bears rider credit risk; Oyika owns the swap stations and batteries. The company reports about US$25M invested to date (about US$22M of it equity in 2019-2024), existing swap infrastructure that could serve about 5,000 riders against about 1,000 on the road, and a target of FY2027 group break-even.

What is being raised (a staged green, asset-backed debt facility, in US dollars):
- Pilot tranche: US$600K, about 36-month amortisation, to fund roughly 500 e-bikes through risk-bearing financing partners; gated on 6-12 months of pilot performance.
- Scale tranche: US$5M, 36-month amortisation, drawn down against pilot performance, expandable to US$10M.
- Security: first charge over serial-trackable e-bikes, batteries and swap stations; repayment from rider cash flows. Debt seniority and interest rate are not stated. The stated portfolio yield of about 12% a year is the asset yield, not a facility price.
- A concurrent pre-IPO equity raise is mentioned (amount not stated), along with a possible Catalist listing.

Stage: operating, unit economics described as positive; USD amounts as stated (no separate USD equivalent needed). Facility currency: USD (implied by the US$ amounts; not separately stated).


## TASK task_id: consistency_intake/oyika/1

### USER
(Version 1)

Deal brief: Oyika Pte. Ltd. (Singapore; operations in Indonesia)

Stage: operating, unit economics described as positive; USD amounts as stated (no separate USD equivalent needed). Facility currency: USD (implied by the US$ amounts; not separately stated).

What is being raised (a staged green, asset-backed debt facility, in US dollars):
- Security: first charge over serial-trackable e-bikes, batteries and swap stations; repayment from rider cash flows. Debt seniority and interest rate are not stated. The stated portfolio yield of about 12% a year is the asset yield, not a facility price.
- Scale tranche: US$5M, 36-month amortisation, drawn down against pilot performance, expandable to US$10M.
- Pilot tranche: US$600K, about 36-month amortisation, to fund roughly 500 e-bikes through risk-bearing financing partners; gated on 6-12 months of pilot performance.
- A concurrent pre-IPO equity raise is mentioned (amount not stated), along with a possible Catalist listing.

Oyika operates a capital-light Battery-as-a-Service platform for electric two-wheelers used by high-utilisation delivery riders in Indonesia; it does not manufacture bikes or batteries. Riders buy a bike through a licensed local financing partner (about US$60 per month over roughly 36 months) and pay a battery-swap subscription (about US$38 per month). Oyika owns the swap stations and batteries, while the financing partner originates and holds the rider loans and bears rider credit risk. The company reports about US$25M invested to date (about US$22M of it equity in 2019-2024), existing swap infrastructure that could serve about 5,000 riders against about 1,000 on the road, and a target of FY2027 group break-even.

## TASK task_id: consistency_intake/oyika/2

### USER
(Version 2)

Deal brief: Oyika Pte. Ltd. (Singapore; operations in Indonesia)

The company reports about US$25M invested to date (about US$22M of it equity in 2019-2024), existing swap infrastructure that could serve about 5,000 riders against about 1,000 on the road, and a target of FY2027 group break-even. Oyika runs a capital-light Battery-as-a-Service platform for electric two-wheelers used by high-utilisation delivery riders in Indonesia, and it does not manufacture bikes or batteries. Riders buy a bike through a licensed local financing partner (about US$60 per month over roughly 36 months) and pay a battery-swap subscription (about US$38 per month). Oyika owns the swap stations and batteries; the financing partner originates and holds the rider loans and bears rider credit risk.

What is being raised (a staged green, asset-backed debt facility, in US dollars):
- A concurrent pre-IPO equity raise is mentioned (amount not stated), along with a possible Catalist listing.
- Security: first charge over serial-trackable e-bikes, batteries and swap stations; repayment from rider cash flows. Debt seniority and interest rate are not stated. The stated portfolio yield of about 12% a year is the asset yield, not a facility price.
- Pilot tranche: US$600K, about 36-month amortisation, to fund roughly 500 e-bikes through risk-bearing financing partners; gated on 6-12 months of pilot performance.
- Scale tranche: US$5M, 36-month amortisation, drawn down against pilot performance, expandable to US$10M.

Facility currency: USD (implied by the US$ amounts; not separately stated). Stage: operating, unit economics described as positive; USD amounts as stated (no separate USD equivalent needed).
