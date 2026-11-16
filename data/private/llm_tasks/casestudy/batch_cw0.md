# Batch cw0: 4 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. Name the capital providers most likely to fill one slot of a deal's capital stack: institutions (development finance institutions, development banks, guarantors, commercial and local banks, funds, impact investors, insurers) that provide this instrument, in this country or region, for this kind of asset, at about this size. Use web search to check what institutions actually do; you have no database. Rank the strongest candidates first.
Answer with ONLY a JSON array (no prose, no code fence) of up to 25 objects: [{"name": "<institution's full official name>", "reason": "<one or two sentences: why it fits, from what you found>"}]

## ANSWER FORMAT (every task)

The system prompt asks for a JSON array; put that array in `items`, and also report `searches`, `urls` and `evidence` (verbatim excerpts of what you read).
JSON schema: {"$defs":{"WebItem":{"properties":{"name":{"description":"The institution's full official name.","title":"Name","type":"string"},"reason":{"description":"One or two sentences: why it fits, from what you found.","title":"Reason","type":"string"}},"required":["name","reason"],"title":"WebItem","type":"object"}},"properties":{"items":{"description":"The JSON array the system prompt asks for (up to 25, best first).","items":{"$ref":"#/$defs/WebItem"},"title":"Items","type":"array"},"searches":{"description":"Every web search query you ran, in order.","items":{"type":"string"},"title":"Searches","type":"array"},"urls":{"description":"Every URL you opened or whose search result you relied on.","items":{"type":"string"},"title":"Urls","type":"array"},"evidence":{"description":"Verbatim excerpts (snippets, page text) of the search results and pages you read that the ranking relies on; up to about 8000 characters.","title":"Evidence","type":"string"}},"required":["items","searches","urls","evidence"],"title":"WebAnswer","type":"object"}

## TASK task_id: casestudy/aetp/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Fund investment (LP commitment). Size: about USD 30.0 million. Currency: US dollar. Country of the project: ASEAN. Sector: Commercial and industrial solar, Behind-the-meter storage, Mini-grids.

Deal brief:
Deal brief: Asia Energy Transition Platform (AETP)

AETP is a venture-building and investment fund, run by a Singapore-based manager with a co-GP, that invests in distributed renewable energy (DRE) developers and operators in Southeast Asia, with a stated aim of listing "ASEAN's first DRE REIT" or a listed platform. The assets are mainly C&I rooftop solar, plus solar with storage, microgrids and some cooling systems. The first operating investee is an EPC/developer in the Philippines with 1.6MW built and a 26MW pipeline. The named pipeline spans the Philippines, Malaysia and Bangladesh; Indonesia and wider Southeast Asia are named for later phases. The deck is dated September 2025.

What is being raised (fund level, equity, in USD):
- Phase 1, 2024-2026, catalytic seed: USD 4M in total, comprising USD 2M from a sponsor-affiliated cornerstone investor and USD 2M from other cornerstone investors.
- Phase 2, 2026-2028, Series A and project-level investments: USD 4M of cornerstone capital plus USD 30M of "infrastructure LP capital".
- Phase 3, from 2028: exit via listing at a market capitalisation of USD 100M+ (target NAV USD 70M plus exit proceeds); this is not a raise.
Fund term, tenor and instrument terms: not stated. The fund assumes investee projects are financed 50:50 debt to equity at USD 0.5M per MW.

Investee-level asks listed in the deck (six pipeline companies, equity plus debt): for example USD 550k equity plus USD 5M debt, and USD 7M equity plus USD 3M debt. Summed by the analyst, these total about USD 11.6M equity and USD 19.3M debt.

Stage: early, with one portfolio company and further investments in term-sheet or diligence stages. Currency: USD throughout.


## TASK task_id: casestudy/basigo/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Equity (direct). Size: about USD 20.0 million. Currency: US dollar. Country of the project: Kenya. Sector: Electric buses, EV charging.

Deal brief:
Deal brief: BasiGo (Kenya and Rwanda)

BasiGo, founded in Nairobi in 2021, assembles electric buses, coaches and vans in Kenya and leases them to private operators and savings co-operatives on a pay-as-you-drive per-kilometre lease that includes charging and maintenance. It also operates 60 DC fast chargers. Fleet: 136 vehicles in service and 43 in production in May 2026 (more than 150 by October 2026), with over 1,200 reservations. Reported 2025 revenue was $3.0M with EBITDA of about negative $4.5M; the plan is group break-even in 2027 at about 500 vehicles. To date it reports $38M of equity and $23M of debt raised.

Current financing: debt lenders fund the operating companies; a Kenyan bank also buys buses and leases them back to BasiGo for a fixed fee (a back-to-back lease), in local currency.

What is being raised:
- Series B equity: $18M, in USD, alongside the AssetCo. The documents describe its status as not known.
- Proposed AssetCo: two off-balance-sheet special purpose vehicles funded by "infrastructure capital", one buying vehicles and one buying chargers, leasing back to BasiGo for a fixed monthly USD fee sized to give investors an asset-backed USD IRR above 20%. BasiGo keeps utilisation and FX risk. Amount: not stated by BasiGo (the plan implies about 4,800 vehicles and 840 chargers over 2027-2030; an internal analyst brief floats a first close of roughly $25-30M, which is an illustration, not a company figure). Instrument split and tenor: not stated. The deck's per-bus model assumes 65% leverage at 10% over six years.
- Equity need: the deck states about $20M of further equity into BasiGo to fund the plan to 2030.

Facility currency: USD for the SPV lease fee and Series B; Kenyan shillings for the existing bank leases. Stage: growth, loss-making, raising Series B and structuring an AssetCo.


## TASK task_id: casestudy/ci_solar_fund/llm_web/0

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

### USER
Capital-stack slot: Fund investment (LP commitment). Tenor: 10 years. Currency: Euro. Country of the project: Asia. Sector: Commercial and industrial solar.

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


## TASK task_id: casestudy/ci_solar_fund/llm_web/1

TOOL RULES: Tools: web search and web fetch only (at most 5 searches and 3 page fetches). No database, no files. Search only for institutions, instruments, countries, sectors and deal terms; never put the words Hyfin or GAIA or any person's name in a query.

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

