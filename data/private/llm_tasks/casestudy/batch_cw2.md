# Batch cw2: 3 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. Name the capital providers most likely to fill one slot of a deal's capital stack: institutions (development finance institutions, development banks, guarantors, commercial and local banks, funds, impact investors, insurers) that provide this instrument, in this country or region, for this kind of asset, at about this size. Use web search to check what institutions actually do; you have no database. Rank the strongest candidates first.
Answer with ONLY a JSON array (no prose, no code fence) of up to 25 objects: [{"name": "<institution's full official name>", "reason": "<one or two sentences: why it fits, from what you found>"}]

## ANSWER FORMAT (every task)

The system prompt asks for a JSON array; put that array in `items`, and also report `searches`, `urls` and `evidence` (verbatim excerpts of what you read).
JSON schema: {"$defs":{"WebItem":{"properties":{"name":{"description":"The institution's full official name.","title":"Name","type":"string"},"reason":{"description":"One or two sentences: why it fits, from what you found.","title":"Reason","type":"string"}},"required":["name","reason"],"title":"WebItem","type":"object"}},"properties":{"items":{"description":"The JSON array the system prompt asks for (up to 25, best first).","items":{"$ref":"#/$defs/WebItem"},"title":"Items","type":"array"},"searches":{"description":"Every web search query you ran, in order.","items":{"type":"string"},"title":"Searches","type":"array"},"urls":{"description":"Every URL you opened or whose search result you relied on.","items":{"type":"string"},"title":"Urls","type":"array"},"evidence":{"description":"Verbatim excerpts (snippets, page text) of the search results and pages you read that the ranking relies on; up to about 8000 characters.","title":"Evidence","type":"string"}},"required":["items","searches","urls","evidence"],"title":"WebAnswer","type":"object"}

## TASK task_id: casestudy/solshare/llm_web/1

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Debt. Size: about USD 1.2 million. Tenor: 2 years. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

Deal brief:
SOLshare is a Bangladesh-based green utility and technology company (Dhaka operating entity, Singapore parent) working at the nexus of energy and transport. It has two lines: (1) SOLmobility, leasing IoT-enabled lithium (LFP) batteries on pay-as-you-go terms to Bangladesh's electric three-wheeler (rickshaw) drivers and charging garages, with a planned virtual power plant (V2G) layer; and (2) SOLroof, commercial and industrial rooftop solar under OPEX (25-year PPA) or CAPEX models. Reported progress: 25+ MWp solar installed, 55 charging-garage partners, 99.7% portfolio collection rate, a live VPP pilot. A utility MoU and expression of interest cover a 17.8 kWp solar-plus-battery V2G pilot garage in Dhaka, scaling to 10 and then 100+ sites; SOLshare states it finances the pilot at no cost to the utility.

Raise 1 (corporate, pitch deck): USD 3.5M of equity for 20% (USD 17.5M pre-money), 70% for battery procurement and SPV capitalisation. Tenor not applicable; facility currency USD.

Raise 2 (asset financing, financial model): a new SPV ("E3") would own the batteries for a first deployment of 1,000 batteries, requiring about USD 1.22M (USD 1.11M batteries plus about USD 0.11M infrastructure). The model repays the financier from lease collections over 8 quarterly payments (about 2 years): modelled as amortising debt at 11.2% (project IRR 11.9%) or a bullet at 6.2%. Revenue is in BDT, hardware costs in USD, with a BDT/USD assumption of 122.78. The instrument is not formally fixed; debt-like and equity-like structures are shown. Longer-term plan: 1 million batteries and 250 MWp solar by 2030; no total capital requirement stated. Guarantees, mezzanine and grants for this raise: not stated.


## TASK task_id: casestudy/xsolar/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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


## TASK task_id: casestudy/xsolar/llm_web/1

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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

