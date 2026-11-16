# Batch cw1: 4 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. Name the capital providers most likely to fill one slot of a deal's capital stack: institutions (development finance institutions, development banks, guarantors, commercial and local banks, funds, impact investors, insurers) that provide this instrument, in this country or region, for this kind of asset, at about this size. Use web search to check what institutions actually do; you have no database. Rank the strongest candidates first.
Answer with ONLY a JSON array (no prose, no code fence) of up to 25 objects: [{"name": "<institution's full official name>", "reason": "<one or two sentences: why it fits, from what you found>"}]

## ANSWER FORMAT (every task)

The system prompt asks for a JSON array; put that array in `items`, and also report `searches`, `urls` and `evidence` (verbatim excerpts of what you read).
JSON schema: {"$defs":{"WebItem":{"properties":{"name":{"description":"The institution's full official name.","title":"Name","type":"string"},"reason":{"description":"One or two sentences: why it fits, from what you found.","title":"Reason","type":"string"}},"required":["name","reason"],"title":"WebItem","type":"object"}},"properties":{"items":{"description":"The JSON array the system prompt asks for (up to 25, best first).","items":{"$ref":"#/$defs/WebItem"},"title":"Items","type":"array"},"searches":{"description":"Every web search query you ran, in order.","items":{"type":"string"},"title":"Searches","type":"array"},"urls":{"description":"Every URL you opened or whose search result you relied on.","items":{"type":"string"},"title":"Urls","type":"array"},"evidence":{"description":"Verbatim excerpts (snippets, page text) of the search results and pages you read that the ranking relies on; up to about 8000 characters.","title":"Evidence","type":"string"}},"required":["items","searches","urls","evidence"],"title":"WebAnswer","type":"object"}

## TASK task_id: casestudy/gridless/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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


## TASK task_id: casestudy/oyika/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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


## TASK task_id: casestudy/oyika/llm_web/1

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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


## TASK task_id: casestudy/solshare/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Equity (direct). Size: about USD 3.5 million. Currency: US dollar. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

Deal brief:
SOLshare is a Bangladesh-based green utility and technology company (Dhaka operating entity, Singapore parent) working at the nexus of energy and transport. It has two lines: (1) SOLmobility, leasing IoT-enabled lithium (LFP) batteries on pay-as-you-go terms to Bangladesh's electric three-wheeler (rickshaw) drivers and charging garages, with a planned virtual power plant (V2G) layer; and (2) SOLroof, commercial and industrial rooftop solar under OPEX (25-year PPA) or CAPEX models. Reported progress: 25+ MWp solar installed, 55 charging-garage partners, 99.7% portfolio collection rate, a live VPP pilot. A utility MoU and expression of interest cover a 17.8 kWp solar-plus-battery V2G pilot garage in Dhaka, scaling to 10 and then 100+ sites; SOLshare states it finances the pilot at no cost to the utility.

Raise 1 (corporate, pitch deck): USD 3.5M of equity for 20% (USD 17.5M pre-money), 70% for battery procurement and SPV capitalisation. Tenor not applicable; facility currency USD.

Raise 2 (asset financing, financial model): a new SPV ("E3") would own the batteries for a first deployment of 1,000 batteries, requiring about USD 1.22M (USD 1.11M batteries plus about USD 0.11M infrastructure). The model repays the financier from lease collections over 8 quarterly payments (about 2 years): modelled as amortising debt at 11.2% (project IRR 11.9%) or a bullet at 6.2%. Revenue is in BDT, hardware costs in USD, with a BDT/USD assumption of 122.78. The instrument is not formally fixed; debt-like and equity-like structures are shown. Longer-term plan: 1 million batteries and 250 MWp solar by 2030; no total capital requirement stated. Guarantees, mezzanine and grants for this raise: not stated.

