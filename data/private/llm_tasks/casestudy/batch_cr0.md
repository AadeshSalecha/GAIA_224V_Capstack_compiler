# Batch cr0: 4 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: casestudy/aetp/rag/0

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


PROVIDER RECORDS
[0] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[1] Akatsuki Entertainment Technology Fund. Type: Asset Manager / Fund. Home market: Japan.
Description: Akatsuki Entertainment Technology Fund, aka AET Fund, is a venture capital fund focused on entertainment technologies, specializing in Augmented Reality (AR). The fund actively invests in new forms of entertainment such as streaming services, voice assist, the gamification of existing industries and spreads beyond the bounds of conventional categories such as games, music, sports, beauty and fitness. It was established by Japanese entertainment company Akatsuki to invest in companies in America, India, and other foreign countries.
geography allows: Japan
sector allows: Climate assets

[2] SEACEF (Southeast Asia Clean Energy Facility) / Clime Capital. Type: Asset Manager / Fund. Home market: global.
Also known as: Southeast Asia Clean Energy Facility.
Description: Singapore-based blended-finance facility managed by Clime Capital Management. SEACEF II reached final close at USD 175M in 2024, deploying early-stage high-risk capital to renewable energy platforms, distributed energy, energy efficiency, e-mobility and grid management across Vietnam, Indonesia and the Philippines. Portfolio includes Mober (PH, EV logistics, USD 6M, 2024) and Nami Distributed Energy (VN, C&I rooftop solar, USD 10M, 2024). Featured on Tara Climate Foundation's Sustainable Finance page.
geography allows: Philippines, Indonesia, Vietnam, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Electric mobility, Commercial and industrial solar, Energy efficiency, Distributed and utility power, Utility-scale renewables, Electric cars and fleets, Behind-the-meter storage
ticket_usd allows: –10000000 (for Senior debt), 6800000–10000000 (for Equity (direct))
Recorded deals: 2 in Philippi

[3] Swedfund. Type: Bilateral Development Finance Institution. Home market: global.
Description: Swedish government DFI | Swedish development finance institution focused on sustainable investments | Total Annual Commitments: $1 billion (portfolio) | Cli Fi Commitments: ~$200-400 million
exclusion excludes: Energy-efficiency investments related to fossil fuel production or fossil-intensive industrial activities, No investments in fossil energy, with limited exceptions, Adheres to the Harmonized EDFI Exclusion List
geography allows: Philippines, Bangladesh, Vietnam, South Asia, ASEAN, Pakistan, Thailand, Indonesia, Global, Asia, Africa, Japan
geography only: Emerging markets
instrument allows: Equity (direct), Senior debt, Grant / technical assistance, Fund investment (LP commitment), Debt, Guarantee / credit enhancement
ticket_usd allows: 20000000–25000000 (for Senior debt), 403520–1164000 (for Grant / technical assistance)
Recorded deals: 4 in Indonesia (Grant / technical assistance); 4 in Philippines (Grant / technical assistance); 2 in Vietnam (Senior debt); 2 in Vietnam (Grant / techn

[4] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[5] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[6] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[7] Peace and Equity Foundation (PEF). Type: Foundation / Philanthropy. Home market: Philippines.
Also known as: PEF.
Description: Independent non-stock, non-profit foundation established 2001 that stewards an endowment fund to invest in social enterprises providing livelihood, community finance access, and renewable energy to poor Filipino households.
Mandate: Invests in social enterprises (MFIs, cooperatives, community organizations) serving farming and fishing households; Solares Project targets 6,000 off-grid households in Region 12 for renewable-energy-based electricity, livelihood, and financing access.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Grant / technical assistance
sector allows: MSME equipment finance, Climate-smart agriculture, Solar irrigation / productive use, Solar home systems / pay-as-you-go

[8] Sustainable Asia Renewable Assets Pte. Ltd.. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[9] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[10] PT Vena Energy Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Independent renewable energy IPP developer operating in Southeast Asia including Indonesia. Solar and wind project development and project finance.
Mandate: Renewable energy IPP; solar and wind project development; project finance across Southeast Asia
geography allows: Indonesia, Vietnam, Thailand, Philippines, ASEAN
sector allows: Utility-scale renewables

[11] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Thailand, Philippines, Bangladesh, Pakistan, Indonesia, Cambodia
instrument allows: Grant / technical assistance, Equity (direct), Debt
sector allows: Behind-the-meter storage, Commercial and industrial solar, EV charging, Clean cooking, Electric cars and fleets, Climate-smart agriculture, Climate assets

[12] Koru Venture Capital Pte. Ltd.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: convertible-debt, equity.
geography allows: Cambodia, Philippines, Thailand, Vietnam, Asia, Singapore, Indonesia
instrument allows: Equity (direct), Debt

[13] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[14] Global Social Impact Investments. Type: Asset Manager / Fund. Home market: Philippines.
Description: AVPN member (impact-fund); active in: Philippines, Thailand, Vietnam. Financing: debt, equity.
geography allows: Philippines, Thailand, Vietnam, Africa, Uganda
instrument allows: Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric cars and fleets

[15] Ideosource Venture Capital. Type: Asset Manager / Fund. Home market: Indonesia.
Description: Indonesian early-stage VC firm founded 2011; invests in Indonesian digital startups across fintech, e-commerce, agritech and gaming; portfolio 2011-2022
Mandate: Early-stage technology startup investing; Indonesia digital ecosystem focus
geography allows: Indonesia
sector allows: Climate-smart agriculture

[16] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[17] AA Fund Investment Limited Partnership. Type: Asset Manager / Fund. Home market: Japan.
Description: AA Fund Investment Limited Partnership is a venture capital firm that invests in startup companies within Japan and overseas.
geography allows: Vietnam, Japan
sector allows: Climate assets

[18] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Philippines, Indonesia, Bangladesh, Global, Japan, Vietnam, Pakistan, Thailand
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[19] Climate Innovation and Development Fund (CIDF). Type: Asset Manager / Fund. Home market: global.
Also known as: CIDF.
Description: ADB-managed $25M climate fund; explicitly targets South/Southeast Asia including Vietnam with concessional financing.
geography allows: Vietnam, Philippines, Pakistan, India, South Asia, Thailand, Indonesia, Bangladesh, ASEAN
instrument allows: Grant / technical assistance
sector allows: Distributed and utility power, Electric mobility, Energy efficiency

[20] ASEAN Foundation. Type: Foundation / Philanthropy. Home market: Indonesia.
Description: AVPN member (foundation-trust); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: grant.
geography allows: Vietnam, Philippines, Thailand, Indonesia
sector allows: Climate-smart agriculture

[21] Temasek Holdings. Type: Sovereign Wealth Fund. Home market: global.
Description: Singapore's investment holding company with sustainability focus and Asia specialization | Total Annual Commitments: $6.3 billion (2023 deploy) | Cli Fi Commitments: ~$2-4 billion
geography allows: Vietnam, Pakistan, Thailand, Indonesia, Global, Japan, Philippines, Bangladesh

[22] Mekong Enterprise FUND IV LP. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2020–2020); sectors: Financial Services.
geography allows: Vietnam

[23] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement), Local currency, Local currency (for Guarantee / credit enhancement), Hard currency
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: Vietnam, Indonesia, Pakistan, Philippines, Bangladesh, Africa, South Asia, ASEAN
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Subordinated / mezzanine debt, Guarantee / credit enhancement, works through standalone onshore guarantee companies it invests in and sits on the boards of, Insurance / reinsurance, Debt
sector allows: Climate-smart agriculture, broad infrastructure, Electri

[24] IFM Investors. Type: Pension Fund. Home market: global.
Description: Climate infrastructure credit provider - they're backed by pension funds and take a founder-friendly approach, not taking any equity in their deals.
geography allows: Japan, Philippines, Asia, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh
ticket_usd allows: 20000000–150000000

[25] Supporting Vietnam’s Energy System And Renewable Energy Production. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[26] LC Healthcare SEA Fund I, L.P.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: DFI client: 1 transaction(s) with DEG; sectors: Financial Services.
geography allows: Indonesia

[27] ORIX Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's leading diversified financial services and investment company; major renewable energy project owner/operator with ~826MW domestic solar capacity; issues green bonds for solar development; virtual PPA (FIP) program launched May 2024.
Mandate: Owns/operates approximately 237 solar and energy storage facilities (826MW total capacity as of March 2025); issues green bonds for renewable energy development; launched virtual PPA initiative using FIP program May 2024; ORIX green bond proceeds fund solar power generation business
exclusion excludes: No investing or lending involving controversial weapons (cluster munitions, antipersonnel landmines, chemical, biological, depleted uranium, nuclear weapons, firearms)
geography allows: Thailand, Japan, Indonesia, Philippines, Global, Asia, Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, MSME equipment finance, EV charging, Consumer durabl

[28] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[29] Affirma Capital. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: equity.
geography allows: Indonesia, Philippines, Thailand, Vietnam
sector allows: Climate-smart agriculture

[30] ADQ. Type: Sovereign Wealth Fund. Home market: global.
Description: Abu Dhabi holding/SWF
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan

[31] BIO. Type: Asset Manager / Fund. Home market: global.
Also known as: Belgian Investment Company for Developing Countries (BIO).
Description: Belgian Investment Company for Developing Countries focusing on private sector development | Total Annual Commitments: ~€200-300 million | Cli Fi Commitments: ~€100-150 million
currency allows: Local currency, US dollar, Euro
exclusion excludes: Does not make investments that breach the Harmonized EDFI Exclusion List
geography allows: Vietnam, Philippines, Pakistan, Indonesia, Bangladesh, Africa, Emerging markets
instrument allows: Fund investment (LP commitment), Equity (direct), Debt, Senior debt, Subordinated / mezzanine debt
sector allows: Mini-grids, Utility-scale renewables, Solar home systems / pay-as-you-go
tenor_years allows: 7–18
ticket_usd allows: 5198515–14040000 (for Equity (direct)), 2787962–16200000 (for Senior debt)
Recorded deals: 4 in Bangladesh (Senior debt); 3 in Bangladesh (instrument unknown); 3 in Indonesia (Senior debt); 3 in Vietnam (Senior debt); 3 in Vietnam (Equity (direct)); 2 in Philippines (Equity (direct)); 1 in V

[32] Mandala Capital Limited. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: equity.
geography allows: Thailand, Indonesia, Vietnam, Philippines
sector allows: Climate-smart agriculture

[33] Temasek International Pte Ltd. Type: Sovereign Wealth Fund. Home market: Vietnam.
Description: AVPN member (corporate-financial-institutions); active in: Vietnam. Financing: equity, grant.
geography allows: Indonesia, Philippines, Thailand, Vietnam
sector allows: Climate-smart agriculture

[34] SunSeed. Type: Asset Manager / Fund. Home market: global.
Description: Investment fund providing innovative capital solutions for emerging climate infrastructure companies. Recently launched credit fund focused on structured finance for climate projects
geography allows: Vietnam, Indonesia
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 5000000–20000000

[35] Maharlika Investment Corporation (MIC). Type: Sovereign Wealth Fund. Home market: Philippines.
Also known as: MIC.
Description: The Philippines' sovereign wealth fund (Maharlika Investment Fund, est. 2023); mandate includes infrastructure and energy — announced investments in grid (NGCP) and renewables.
geography allows: Philippines
sector allows: Utility-scale renewables

[36] Gulf Renewable Energy Co., Ltd.. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Description: DFI client: 2 transaction(s) with DEG; sectors: Energy.
geography allows: Thailand
sector allows: Utility-scale renewables

[37] TrustBridge Global Foundation. Type: Foundation / Philanthropy. Home market: Indonesia.
Description: AVPN member (foundation-trust); active in: Indonesia, Philippines. Financing: convertible-debt, convertible-grant, debt, equity, grant.
geography allows: Philippines, Indonesia

[38] 100x Impact. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: grant.
geography allows: Indonesia, Vietnam, Philippines, Pakistan, Thailand
sector allows: Climate-smart agriculture

[39] MDI Ventures. Type: Asset Manager / Fund. Home market: Indonesia.
Description: Global multi-stage VC firm subsidiary of PT Telkom Indonesia (Persero) Tbk; US$830M AUM; 80+ portfolio companies; multi-stage from seed to growth; focus on digital transformation, fintech, healthtech, agritech, AI, energy/sustainability
Mandate: Multi-stage VC (seed to growth); digital transformation; strategic synergy with Telkom Indonesia; Southeast Asia focus
geography allows: Philippines, Indonesia, Thailand
sector allows: Climate-smart agriculture

[40] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: India, Bangladesh, Indonesia, Philippines, Thailand, Vietnam, Cambodia
instrument allows: Guarantee / credit enhancement, Senior debt, Subordinated / mezzanine debt, Debt
sector allows: EV charging, Electric mobility, Electric cars and fleets, Energy efficiency, Utility-scale renewables

[41] EHI Cleantech Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Climate and cleantech focused fund
geography allows: Bangladesh, Japan, Vietnam, Indonesia, Philippines, Thailand, Pakistan, Global
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 200000–2000000

[42] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: India, ASEAN, Japan, Vietnam, Indonesia, Thailand, Philippines, Singapore
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture, Commercial and industrial solar, Climate assets
ticket_usd allows: 100000–10000000

[43] Lakeshore Capital I LP. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2013–2013); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[44] Norfund. Type: Bilateral Development Finance Institution. Home market: global.
Also known as: Norfand.
Description: Norwegian development finance institution | Norwegian government’s DFI for private sector | Norwegian development finance institution with dedicated Climate Investment Fund | Total Annual Commitments: $3.6 billion (portfolio) | Cli Fi Commitments: ~$200 million (annual) | Billy Good relationship
geography allows: Pakistan, Indonesia, Bangladesh, India, Philippines, Cambodia, Vietnam, Thailand, Japan, Africa, Asia, Global
instrument allows: Fund investment (LP commitment), Senior debt, Equity (direct), Debt
sector allows: Distributed and utility power, Utility-scale renewables
ticket_usd allows: 1000000–50000000, 969984–25977671 (for Senior debt), 3786533–14366325 (for Fund investment (LP commitment)), 4601125–23150219 (for Equity (direct))
Recorded deals: 9 in Bangladesh (Senior debt); 7 in Vietnam (Senior debt); 5 in Indonesia (Senior debt); 5 in Vietnam (Fund investment (LP commitment)); 5 in Bangladesh (Equity (direct)); 3 in Indonesia (Equity (direct)); 2 in Philipp

[45] Canadian Climate and Nature Fund for the Private Sector in Asia (CANPA). Type: Bilateral Development Finance Institution. Home market: global.
Also known as: CANPA; CFPS II; Canadian Climate Fund for the Private Sector in Asia; Canadian Climate Fund for the Private Sector in Asia II (CFPS II).
Description: Canadian bilateral climate finance for Asia region including multiple TARA markets. | [from TARA-06294] Canadian blended finance fund; explicitly Asia-focused with multiple TARA market exposure. | [from TARA-06383] Canadian climate fund is managed through ADB for Asian private-sector projects.
geography allows: Cambodia, Vietnam, Japan, Indonesia, Bangladesh, Thailand, Philippines, Asia, India, Pakistan
instrument allows: Subordinated / mezzanine debt, Guarantee / credit enhancement, Senior debt, Grant / technical assistance
instrument excludes: Equity (direct)
sector allows: EV charging

[46] Alaska Permanent Fund Corporation (APFC). Type: Sovereign Wealth Fund. Home market: global.
Also known as: APFC.
Description: US state SWF
geography allows: Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Debt, Equity (direct)

[47] ORZON Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: ORZON Ventures is a venture capital fund established by PTT Oil and Retail and managed by 500 TukTuks, looking to invest in promising startup companies in Thailand and SEA.
geography allows: Thailand, ASEAN, Vietnam, Indonesia, Philippines
instrument allows: Equity (direct)
sector allows: Electric mobility, Electric two-wheelers, Climate assets
Recorded deals: 1 in Thailand (Equity (direct)).

[48] EQT Value-Add Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor focused on essential services
geography allows: Indonesia, Philippines, Thailand, Pakistan, Vietnam, Asia, Bangladesh, Japan
instrument allows: Equity (direct)
ticket_usd allows: 500000000–1000000000

[49] EQT Future. Type: Asset Manager / Fund. Home market: global.
Description: Private equity fund focused on climate and wellbeing
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Equity (direct)
ticket_usd allows: 350000000–

## TASK task_id: casestudy/basigo/rag/0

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


PROVIDER RECORDS
[0] BasiGo Kenya. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Nairobi-headquartered electric-bus company; offers "Pay-As-You-Drive Financing", a tech-enabled leasing model that removes the upfront cost of an electric bus.
Mandate: Pay-As-You-Drive leasing of electric buses to bus owners/operators.
currency allows: Kenya local currency (KES)
geography allows: Kenya
sector allows: Electric buses, Electric cars and fleets, MSME equipment finance

[1] BasiGo Rwanda Limited. Type: Strategic Corporate / Captive Finance. Home market: Rwanda.
Description: Rwandan operating entity of BasiGo (e-bus company headquartered in Nairobi, Kenya). Introduced Kigali's first 100% electric bus (R10 Rumuri) in Dec 2023. Company page states its Pay-As-You-Drive lease model lets bus operators add buses to their fleet, and lists financing partners.
geography allows: Rwanda
sector allows: Electric buses, MSME equipment finance, EV charging

[2] Mogo Loans - SMC Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Money lender / asset-finance lender (hire purchase of motorcycles incl. electric boda bodas via branches in Ndeeba, Bombo Road, Nakawa, Jinja, Mbarara). UMRA Tier 4 list prints 'MOGO LOANS- SMC LIMITED' (ML 1599, head office Plot 7 Devon Avenue, family G) - also on UMRA list. Trades as MOGO Uganda. | Part of Eleving Group (listed, Baltic). Eleving 12M 2025 results: Uganda net loan and used-vehicle-rent portfolio EUR 32.6M at 31 Dec 2025 (7.3% of group EUR 446.6M) vs EUR 30.8M at 31 Dec 2024; smartphone/device financing launched in Uganda Q1 2025 (reported jointly with Kenya). (src: https://nasdaqbaltic.com/market/upload/reports/elev/2025_q4_en_con.pdf) | Products on own site: boda boda, VIP, second-hand and electric boda loans, car logbook loans up to UGX 50M, logbook Xpress up to UGX 25M, salary loans for government employees, smartphone loans. Part of Eleving Group per PML Daily. (src:
Mandate: Electric boda boda hire-purchase loans: Zembo Thunder (UGX 4.35m price, UGX 600k depo

[3] Tugende Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Kampala asset-finance lender: lease-to-own motorcycles (boda boda) plus vehicles, boat engines and shop equipment; operates in Uganda (23 branches) and Kenya; company press release calls it a fintech lender. Registered as 'TUGENDE LIMITED' on the UMRA Tier 4 list (ND 0579, family G) - also on UMRA list. Press-release lenders are foreign (NMI, Symbiotics, Lendahand, Goldfinch). | Own site: for-profit social enterprise established 2012 in Uganda, operating in Uganda and Kenya; products listed: boda bodas, special hire taxis, matatus, boat engines, smartphones, salon equipment, shop fridges, sewing machines. Own site figure 52,000+ clients (site not recently updated); Nov 2025 press: 80,000+ entrepreneurs served. (src: https://gotugende.com/)
Mandate: Asset finance (lease-to-own) for boda boda riders and small businesses; e-mobility products under development (NMI quote in release).
geography allows: Uganda, Kenya
sector allows: Electric two-wheelers, MSME equipment finance, Motorcycle financ

[4] Kenya Development Corporation Ltd (KDC). Type: State-Owned / Policy Bank. Home market: Kenya.
Also known as: KDC.
Description: Kenya's single cross-sector development finance institution, established 27 November 2020 to merge the Industrial and Commercial Development Corporation (ICDC), Tourism Finance Corporation and IDB Capital Limited. Listed among the National Treasury's affiliated institutions.
Mandate: Green Financing Facility: medium and large financially viable green investments with measurable climate impact (renewable energy, water and sanitation, circular waste management, sustainable agri value-chain equipment, green building materials); green project/asset finance, working capital or equity; tenor 5-15 years; registered Kenyan entity, 3 years operations for expansion. Wholesale Finance Facility: term loans (min KES 10m, 3-10 years) to commercial banks focused on MSMEs, licensed digital credit providers, microfinance banks, SACCOs and government financial agencies for on-lending to MSMEs. Project Finance: up to 15 years incl. 2-year grace, promoter contribution at least 3

[5] Electrum. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Gojek-TBS EV joint venture — Indonesia's #1 electric motorcycle brand with 350+ battery swap stations. Offers in-house EV financing from Rp 45000/day. 10000+ active users.
Mandate: EV financing and battery swap network; captive finance for electric motorcycle fleet; Gojek driver programme
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: MSME equipment finance, Battery swapping, Electric two-wheelers, Electric cars and fleets

[6] Toyota Leasing (Thailand) Co.. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand; Toyota Leasing (Thailand) — captive.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Electric cars and fleets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: 1–7

[7] Grab Financial Group Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Grab Indonesia financial services arm. Operates Southeast Asia's largest EV fleet in Indonesia (11000+ EVs since 2019). EV financing embedded in driver onboarding; GrabModal Mantul MSME lending.
Mandate: Driver EV financing; fleet electrification; MSME lending for drivers and merchants
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Insurance / reinsurance, Senior debt
sector allows: Electric cars and fleets, Electric two-wheelers, MSME equipment finance

[8] M-KOPA Kenya Mobility Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Kenyan subsidiary of M-KOPA Group (founded 2023) whose principal activities are the sale and financing of electric motorbikes and batteries to customers in Kenya, per FMO disclosure.
Mandate: Sale and financing of electric motorbikes and electric batteries to customers in Kenya.
geography allows: Kenya
instrument allows: Debt
sector allows: Electric two-wheelers, Electric cars and fleets, Battery swapping, MSME equipment finance, Asset finance capability

[9] Watu Credit Uganda Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Non-deposit-taking asset-finance lender for boda bodas/tuk tuks (ICE and EV motorcycles) and smartphones; wholly owned by Watu Holding Limited (Mauritius), 8 African operating companies. On UMRA Tier 4 list as 'WATU CREDIT UGANDA' (ND 0589, family G) - also on UMRA list. | Uganda operations: entered Uganda July 2019; 29 branches, 300+ dealer partners, 10,000+ agents, 880 employees (July 2026); Watu Simu smartphone financing passed 1 million devices (500,000 in 2025). Loan book not disclosed; Watu Uganda Country Manager Damien Gueroult. (src: https://www.independent.co.ug/watu-uganda-reaches-one-million-device-financing-milestone/) | Earlier snapshot (Dec 2022): 17 branches, 440+ staff and 52,000+ two-wheeler loans in Uganda; FMO (Nov 2024 disclosure): 140,000+ clients across Uganda, about 90% aged 20-28 and about 70% rural. (src: https://www.africaprivateequitynews.com/p/ahl-venture-part
Mandate: Pay-as-you-go MSME mobility financing for youth and rural entrepreneurs; growing e-

[10] TransCentury PLC. Type: Strategic Corporate / Captive Finance. Home market: Kenya.
Description: Investment holding company concentrating on the infrastructure sector (energy, transport, water, industrial, agriculture); NSE-listed with operations across East, Central and Southern Africa.
Mandate: Investment/ownership of infrastructure assets in Africa (energy, transport, water, industrial, agriculture).
geography allows: Kenya
sector allows: Utility-scale renewables, Climate-smart agriculture

[11] Ekhon Charge. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
geography allows: Bangladesh

[12] Grab Drive-to-Own / EM Motor (fleet EV). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: fleet EV.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Electric two-wheelers, Electric cars and fleets
tenor_years allows: –6 (for Senior debt), 2–3

[13] Olympia Capital Holdings Limited. Type: Strategic Corporate / Captive Finance. Home market: Kenya.
Description: Multi-sector investment company (hospitality, manufacturing, real estate, marketable securities) listed on the NSE (ticker OCH, sector Investments), with subsidiaries in Kenya, Botswana, South Africa, Namibia, Malawi and Mozambique.
Mandate: Strategically deploys capital across diverse sectors; real estate with commercial and residential developments.
geography allows: Kenya

[14] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[15] Mogo Auto Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: CBK-licensed digital credit provider (non-deposit-taking) (licensed June 27, 2024).
currency allows: Kenya local currency (KES)
geography allows: Kenya
instrument allows: Senior debt
sector allows: MSME equipment finance, Motorcycle finance (any drivetrain), Electric two-wheelers, Electric three-wheelers, Battery swapping, Consumer durable finance

[16] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[17] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[18] Brighter Life Kenya 1 Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Off-balance-sheet Kenyan financing vehicle (BLK1) that acquires pay-as-you-go solar home system receivables from d.light Limited (d.light Kenya); structured in 2020 as the first of a series of vehicles; expanded Jan 2021 to up to ~USD 127m (KES equivalent) of receivables over a two-year commitment period.
currency allows: US dollar, Local currency
geography allows: Kenya
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Consumer durable finance

[19] Lomligor Company Limited (subsidiary of BCPG Public Company Limited). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: subsidiary of BCPG Public Company Limited.
Description: Subsidiary of BCPG PCL (Thailand's leading renewable energy company with 507.5 MW installed); ADB financed 10 MW wind power plant with integrated 1.88 MWh battery energy storage — first private-sector wind+battery integration in Thailand
Mandate: ADB 235.55M THB (~$7.2M) loan to Lomligor Company Limited for 10 MW wind plant + 1.88 MWh pilot BESS in southern Thailand (Project 53174-001); parent BCPG has 507.5 MW total installed capacity and further 415 MW under development
geography allows: Thailand
instrument allows: Senior debt
sector allows: Utility-scale renewables

[20] JALI FINANCE LTD.. Type: Non-Bank Financial Institution (NBFI). Home market: Rwanda.
Description: Leasing company licensed by the National Bank of Rwanda as a non-deposit-taking financial service provider (NDFSP); BNR register entry #103, activity "Leasing", as of 6 Mar 2026.
Mandate: [deals] Lease-to-own financing of (electric) motorcycles.
geography allows: Rwanda
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, MSME equipment finance

[21] Mercedes-Benz Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Insurance / reinsurance, Debt
sector allows: Electric cars and fleets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: 3–6 (for Debt), 1–6 (for Debt)

[22] Spearhead Africa Infrastructure Fund (SAIF). Type: Asset Manager / Fund. Home market: Kenya.
Also known as: SAIF.
Description: Kenya shilling-denominated infrastructure debt fund listed on the Nairobi Securities Exchange on 19 May 2026 (first infrastructure fund listed on the NSE); managed by Spearhead Africa Asset Management (CMA-regulated); IPO raised KES 3.4 billion.
Mandate: Invests in a diversified portfolio of senior debt in infrastructure projects in East Africa using Kenyan shillings (renewable energy, digital infrastructure, logistics, electrification). | Reported return target 5-6 percentage points above the prevailing 10-year government bond yield; no lock-in (tradable on NSE), unlike 10-20 year private infrastructure funds. (src: https://serrarigroup.com/kenyas-first-infrastructure-fund-lists-on-nse/)
geography allows: Kenya
sector allows: Utility-scale renewables

[23] BIDV-Sumi Trust Leasing Company Limited (BSL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: BSL.
Description: Financial leasing joint venture: BIDV and Sumitomo Mitsui Trust Bank Japan; equipment and infrastructure leasing; charter capital VND 895.6B; HQ 23rd Floor TNR Tower 54A Nguyen Chi Thanh Hanoi
geography allows: Vietnam
sector allows: MSME equipment finance, Asset finance capability, Climate assets

[24] BMW Financial Services (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
exclusion excludes: Does not fund other lenders; finances BMW vehicles only
geography allows: Thailand
instrument allows: Debt
sector allows: MSME equipment finance, Electric cars and fleets, Asset finance capability, Motorcycle finance (any drivetrain)

[25] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement, Senior debt
sector allows: Electric cars and fleets, Electric two-wheelers, Asset finance capability, Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain), Utility-scale renewables

[26] Krungsri Auto (Ayudhya Capital Auto Lease). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: Ayudhya Capital Auto Lease; Krungsri Auto (Bank of Ayudhya) — EV / New Car HP.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Electric cars and fleets, MSME equipment finance, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate assets, Asset finance capability
tenor_years allows: 1–7 (for Senior debt)

[27] BII (British International Investment). Type: Bilateral Development Finance Institution. Home market: Vietnam.
Also known as: BII; BII - former CDC Group; BII Plus; British International Investment; British International Investment (BII - former CDC Group); CDC Group.
Description: UK DFI (British International Investment); active across multiple TARA markets. | [from TARA-02021] UK's development finance institution focused on poorest and most fragile countries | Total Annual Commitments: £1.75 billion (2024) | Cli Fi Commitments: £708 million (2024) | Billy Working closely on Africa Energy Access
geography allows: South Asia, Pakistan, Africa, Kenya, India, Vietnam, Philippines, Indonesia, Bangladesh, Asia, Thailand
instrument allows: Senior debt, Subordinated / mezzanine debt, Grant / technical assistance, Equity (direct), Fund investment (LP commitment), Guarantee / credit enhancement, Debt
sector allows: Commercial and industrial solar, Energy efficiency, Electric two-wheelers, Battery swapping, Electric buses, Climate-smart agriculture, Utility-scale renewables, Green buildings, 

[28] PT Chandra Sakti Utama Leasing. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Debt, Equity (direct)
sector allows: MSME equipment finance, Consumer durable finance, Motorcycle finance (any drivetrain), Climate assets, Asset finance capability

[29] WOM Finance (PT Wahana Ottomitra Multiartha Tbk). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: PT Wahana Ottomitra Multiartha Tbk.
Description: Listed Astra group multifinance company; focuses on motorcycle financing with women-friendly products and rural outreach; OJK-supervised
Mandate: Motorcycle consumer financing; women and rural customer segment focus
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Climate assets

[30] Ecobank Uganda Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Subsidiary of Ecobank Transnational Incorporated (ETI), Lome. | Total assets UGX 1,269,083,732 thousand (UGX 1.27tn) at 31 Dec 2025, up from UGX 688.9bn at Dec 2024; customer deposits UGX 943.6bn; PAT UGX 24.3bn (2024: UGX 10.8bn); total qualifying capital UGX 152.0bn. Auditor emphasis of matter: paid-up capital UGX 142.2bn was below the UGX 150bn minimum capital requirement at 31 Dec 2025 (capital-compliance watch item). (src: https://ecobank.com/ug/personal-banking/countries)
geography allows: Uganda

[31] ElectriFI. Type: Bilateral Development Finance Institution. Home market: global.
Description: EDFI-managed blended finance facility for clean energy; confirmed active in 5 TARA markets.
geography allows: Vietnam, Philippines, Thailand, Bangladesh, Indonesia, Emerging markets, Kenya
instrument allows: Senior debt, Debt, Grant / technical assistance, Subordinated / mezzanine debt, Equity (direct)
sector allows: Distributed and utility power
Recorded deals: 1 in Vietnam (Equity (direct)).

[32] SALUTE FINANCE LIMITED. Type: Non-Bank Financial Institution (NBFI). Home market: Tanzania.
Description: Financial leasing company licensed and supervised by the Bank of Tanzania (Financial Leasing Company list). Head office: P. O. BOX 9060, DAR ES SALAAM. | Karimjee Group's own site lists Salute Finance under Financial Services: 'offers various vehicle leasing services' (Salute Insurance and First Housing Finance are sister businesses). Karimjee is the Toyota distributor in Tanzania (60-year legacy) and official Yamaha motorcycle distributor since 1992, so Salute is the captive-style lessor of that group (own site, fetched 2026-10-09). Own domain sfl.co.tz serves only an empty directory index.
geography allows: Tanzania
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Asset finance capability

[33] BASF Venture Capital. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: BASF German chemical company with major Asian operations and VC fund investing in TARA markets.
geography allows: Japan, Vietnam, Thailand, Pakistan, Philippines, Bangladesh, Indonesia

[34] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[35] Cairo Bank Uganda Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Reported subsidiary of Banque du Caire (Egypt), fully owned since 2019 (https://en.wikipedia.org/wiki/Cairo_Bank_Uganda; parent site https://www.bdc.com.eg/bdcwebsite/about/overview.html says operating in Uganda since 1995, SME focus). Formerly Cairo International Bank. | SME-focused bank, 99.9% owned by Banque du Caire since 2019 (incorporated 11 Jul 1994). Total assets: no 2025 statement found on the bank site; last figure seen is about UGX 378.6bn at Jun 2023 (secondary, Wikipedia https://en.wikipedia.org/wiki/Cairo_Bank_Uganda). (src: https://cbu.co.ug/about-cbu/)
geography allows: Uganda

[36] Equity Bank Kenya Limited. Type: Commercial Bank (Private Domestic). Home market: Kenya.
Description: CBK-licensed commercial bank (licensed 28th December 2004; peer group Large; branches: 216; Sub-branches: 13; non-operating holding company: Equity Group Holdings Limited).
geography allows: Kenya, East Africa
instrument allows: Senior debt
sector allows: Consumer durable finance, Clean cooking, Climate-smart agriculture, Motorcycle finance (any drivetrain), Green buildings, MSME equipment finance, Solar home systems / pay-as-you-go, Asset finance capability

[37] Kansai Electric Power Company (Kanden). Type: Strategic Corporate / Captive Finance. Home market: Japan.
Also known as: Kanden.
Description: Major Japanese utility company; operates in Japan (TARA market) and can provide project financing.
currency allows: Japan local currency (JPY)
geography allows: Japan
instrument allows: Senior debt
sector allows: Commercial and industrial solar, EV charging, Utility-scale renewables, Solar home systems / pay-as-you-go, Energy efficiency, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Electric cars and fleets, Behind-the-meter storage
tenor_years allows: 20–20

[38] Kenya Climate Ventures Limited (KCV). Type: Asset Manager / Fund. Home market: Kenya.
Also known as: KCV.
Description: Climate impact investment company and specialised climate fund manager, founded 2016 with seed capital from Danida and UK Aid (FCDO); de-risks early and growth-stage gender-inclusive climate-smart enterprises in Kenya with patient, affordable capital plus business growth support.
Mandate: Mission: invest, de-risk and grow early-stage climate-smart and gender-inclusive enterprises transforming underserved markets, in Kenya and beyond. Sectors: agribusiness, renewable energy, waste and circularity, commercial forestry, water. | [kenya_assetmanagers.csv] Climate impact investment company de-risking early and growth stage gender-inclusive, climate-smart enterprises in Kenya (tailored patient and affordable capital plus business growth support); sectors: agribusiness, renewable energy, waste and circularity, commercial forestry, water. CMA: aims to establish and manage specialised Climate Impact Funds for gender inclusion, climate adaptation and mitigation. | Newly CMA-li

[39] ttb DRIVE (TMBThanachart) — New Car / EV. Type: Commercial Bank (Private Domestic). Home market: Thailand.
Also known as: TMBThanachart.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain), Commercial and industrial solar, Electric cars and fleets, Asset finance capability, Energy efficiency
tenor_years allows: –7 (for Senior debt)

[40] M-KOPA Kenya Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Connected asset-financing (pay-as-you-go) platform for solar home systems, smartphones and cash loans in Kenya (per FMO disclosure).
geography allows: Uganda, Kenya
sector allows: Solar home systems / pay-as-you-go, Electric two-wheelers, Electric three-wheelers, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Electric cars and fleets

[41] Arvocap Asset Managers Limited. Type: Asset Manager / Fund. Home market: Kenya.
Description: CMA Kenya licensee. Licences on registry: Fund manager (lic 190). Registry address: P.O. Box 815 -00300 Nairobi. | CIS AUM KES 14.17bn (~USD 109m) (rank 17 of 47), Q2 2026 (30 Jun 2026); scheme: Arvocap Unit trust funds (src: https://www.cmarcp.or.ke/images/Docs/cisreports/2026/CISReportQ2-2026.pdf) | CIS portfolio at 30 Jun 2026: GoK securities KES 5.02bn (35% of scheme assets), fixed deposits 1%, unlisted securities 4% (src: https://www.cmarcp.or.ke/images/Docs/cisreports/2026/CISReportQ2-2026.pdf)
geography allows: Kenya

[42] Ecobank Kenya Limited. Type: Commercial Bank (Private Domestic). Home market: Kenya.
Description: CBK-licensed commercial bank (licensed 16th June 2008; peer group Medium; branches: 16).
currency allows: Kenya local currency (KES) (for Senior debt)
geography allows: Kenya
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Consumer durable finance

[43] Bussan Auto Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain), Asset finance capability

[44] Banpu NEXT (Banpu PCL). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Banpu PCL.
geography allows: Japan, Thailand, Vietnam
sector allows: MSME equipment finance, Electric cars and fleets, EV charging, Commercial and industrial solar, Electric buses, Behind-the-meter storage, Mini-grids, Energy efficiency, Utility-scale renewables

[45] Watu Credit Ltd. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: CBK-licensed digital credit provider (non-deposit-taking) (licensed June 5, 2025).
Mandate: Watu finances income-generating assets (motorcycles, three-wheelers, smartphones); FMO loan earmarked to grow youth- and rural-focused mobility MSME portfolio; high client-protection risk flag per FMO (src: https://www.fmo.nl/project-detail/61785)
geography allows: Rwanda, Kenya
instrument allows: Senior debt
sector allows: Electric two-wheelers, MSME equipment finance, Consumer durable finance, Motorcycle finance (any drivetrain), Electric three-wheelers

[46] Sharge Management Co.. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
geography allows: Thailand
sector allows: EV charging

[47] Toyota Tsusho Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: General trading company (sogo shosha) of the Toyota group; renewable-energy IPP portfolio via Eurus Energy (wind/solar) and power/infrastructure investments across Asia and Africa. Added 2026-07 to complete the trading-house sweep.
geography allows: Thailand, Vietnam, Asia, Africa, Japan, Philippines, Bangladesh, East Africa, Pakistan, Indonesia
instrument allows: Equity (direct), Senior debt, Fund investment (LP commitment)
sector allows: Utility-scale renewables, Electric two-wheelers, Commercial and industrial solar
Recorded deals: 1 in Thailand (Equity (direct)).

[48] THACO (Truong Hai Auto Corporation) Sustainability Fund. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Also known as: Truong Hai Auto Corporation.
Description: Vietnam's largest automotive conglomerate; potential sustainability investment or captive auto finance arm relevant to EV
geography allows: Vietnam

[49] Equity Bank Rwanda Plc. Type: Commercial Bank (Private Domestic). Home market: Rwanda.
Description: Commercial bank, began operations 2011; head office Kigali. Subsidiary of Equity Group Holdings Plc (NSE, USE, RSE listed). Equity Group acquired Cogebanque (completed 30 Nov 2023) and merged it into Equity Bank Rwanda effective 31 Dec 2023; Cogebanque was deregistered (see excluded file). Listed on the BNR 'List of Supervised Banks' (PDF, file dated Aug 2024; category: Commercial Banks).
Mandate: Equi-Green loans: RWF 500,000 to RWF 1bn; green loans to exceed 20% of total loans (The New Times). | [deals] E-motorbike rider financing (MoU stage).
currency allows: Rwanda local currency (RWF)
geography allows: Rwanda
sector allows: Green buildings, Clean cooking, Electric two-wheelers, Asset finance capability, Energy efficiency, Climate-smart agriculture, MSME equipment finance, Distributed and utility power, Electric mobility, Solar home systems / pay-as-you-go, Motorcycle finance (any drivetrain)

## TASK task_id: casestudy/ci_solar_fund/rag/0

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


PROVIDER RECORDS
[0] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar irrigation / productive use, Commercial and industrial solar, Climate-smart agriculture, Utility-scale renewables, MSME equipment finance, Energy efficiency, Climate assets, Solar home systems / pay-as-you-go, Distributed and utility power, Residential rooftop solar
tenor_years only: 3–

[1] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[2] ME SOLshare. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: ME SOLshare Ltd; ME SOLshare Ltd. (Bangladesh + Singapore HQ); SOLshare (ME SOLshare Ltd).
Description: Peer-to-peer solar energy trading platform in Bangladesh; connects rural solar home system owners via smart microgrids; IFC advisory reference for Bangladesh solar sector. | [from TARA-00132] Climate-tech company providing peer-to-peer solar microgrid and distributed solar PV/storage solutions; pioneered world-first ICT-enabled P2P electricity trading network in rural Bangladesh; joint venture with MicroEnergy International GmbH
Mandate: P2P solar energy trading; rural microgrid energy access | [from TARA-00132] IDCOL financing partner; SOLgrid peer-to-peer solar technology for households with and without SHS; NGO UBOMUS as implementation partner
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Solar home systems / pay-as-you-go, Mini-grids, Electric three-wheelers, Battery swapping, Residential rooftop solar, EV charging, Commercial an

[3] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[4] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[5] Xurya Daya Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Rooftop solar ESCO offering zero upfront cost financing for residential and commercial solar installations across Indonesia. IFC-backed; B Corp and ISO certified.
Mandate: Distributed rooftop solar financing; zero upfront ESCO model; commercial and industrial clients; IFC partnership
geography allows: Indonesia
sector allows: Behind-the-meter storage, Commercial and industrial solar, MSME equipment finance, Mini-grids

[6] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[7] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[8] Celsius Industries. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech investor focused on energy and manufacturing
geography allows: Pakistan, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
ticket_usd allows: –5000000

[9] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[10] Resource Development Foundation (RDF). Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: RDF.
Description: Non-governmental non-political philanthropic organization established 1993; IDCOL partner for solar home systems solar irrigation and clean cooking; registered with NGO Affairs Bureau and MRA Bangladesh
Mandate: IDCOL partner for SHS; solar irrigation pumping systems; off-grid rural energy in 46 districts
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Climate-smart agriculture, MSME equipment finance, Clean cooking, Solar irrigation / productive use, Residential rooftop solar, Consumer durable finance

[11] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[12] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[13] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[14] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[15] Keiki Capital. Type: Asset Manager / Fund. Home market: global.
Description: Early-stage climate tech investor, with partner who spun out Sunseed for project finance
geography allows: Bangladesh, Indonesia, Vietnam

[16] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[17] Gravity Climate Fund. Type: Asset Manager / Fund. Home market: global.
Description: Israeli early-stage VC investing in climate tech
instrument allows: Equity (direct)
ticket_usd allows: 3000000–9300000

[18] EDF. Type: Strategic Corporate / Captive Finance. Home market: global.
Also known as: Électricité de France (EDF).
Description: Energy company with comprehensive investment capabilities
geography allows: Pakistan, Bangladesh, Indonesia, Global, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 10000000–500000000

[19] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[20] PT1. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech venture investor
instrument allows: Equity (direct)
ticket_usd allows: 500000–4000000

[21] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[22] Bangla SUN Solar Energy Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Bangladesh

[23] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[24] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[25] IDCOL (Infrastructure Development Company Limited). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: IDCOL; Infrastructure Development Company Limited; Infrastructure Development Company Limited (IDCOL).
Description: Bangladesh's leading infrastructure finance intermediary; GCF and IFC investee; channels concessional finance for solar home systems renewable energy and energy efficiency at scale.
Mandate: Renewable energy lending; solar home systems; energy efficiency finance; GCF-accredited direct access entity
currency allows: US dollar (for Senior debt)
exclusion excludes: No direct loans to end users under the SHS Program, No direct loans to end users under the Domestic Biogas Program
geography allows: Bangladesh
instrument allows: Grant / technical assistance, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Solar home systems / pay-as-you-go, Solar irrigation / productive use, Climate assets, Clean cooking, Commercial and industrial solar, Energy efficiency, Mini-grids
tenor_years only: –9 (for Senior 

[26] TM Energy. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Private energy company; referenced as an IDCOL partner organization for solar home systems in Bangladesh but website and organizational details not confirmed from direct primary sources
Mandate: IDCOL SHS partner organization
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go

[27] Beximco Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Bangladesh's largest private sector conglomerate; issued Bangladesh's first-ever private sector Green Sukuk Al Istisna'a (BDT 30 billion) in 2021 to finance two solar power plants (200 MW Teesta Solar and Korotoa Solar) and textile expansion
Mandate: Issued BDT 30B Green Sukuk Al Istisna'a (2021); 50% privately placed; 25% to shareholders; 25% public IPO; 9% base return; 5-year tenure; conversion rights to equity; proceeds for Teesta Solar (200MW) and Korotoa Solar power plants plus textile machinery
geography allows: Bangladesh
sector allows: Utility-scale renewables, Climate assets

[28] Reon Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan's largest solar EPC company (500MW+ installed); offers PPA and Energy-as-a-Service models for commercial/industrial customers
Mandate: Long-term PPA (10-15 years) for C&I solar; BESS integration; telecom tower energy; industrial sector (textile exporters seeking tariffs below PKR 15/unit)
geography allows: Bangladesh, Pakistan
sector allows: Commercial and industrial solar, Behind-the-meter storage, Mini-grids, EV charging
tenor_years allows: 10–15

[29] One Renewable Energy Enterprise, Inc. (OREEI). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: OREEI.
Description: Philippine renewable energy developer; private-sector joint-venture partner delivering solar PV hybrid systems for off-grid island electrification.
geography allows: Philippines

[30] Nizam Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan solar EPC developer and 25% equity partner in 150MW Sukkur solar project; offers commercial solar with multiple bank financing partners (JS Bank, Meezan, Faysal, Alfalah)
Mandate: Solar EPC + financing facilitation for commercial and SME customers; bank-partnered installment programs; utility-scale project equity
geography allows: Pakistan
instrument allows: Equity (direct), Debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar, Mini-grids, MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage

[31] Summit Bibiyana II Power Company Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with IFC (2015–2015); sectors: Energy.
geography allows: Bangladesh

[32] Taranis Carbon Ventures. Type: Asset Manager / Fund. Home market: global.
Description: €300M evergreen fund for carbon solutions
geography allows: Global, Philippines, Bangladesh, Indonesia, Japan, Thailand, Pakistan, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 5000000–20000000

[33] Rio Tinto Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Mining company VC
geography allows: Bangladesh, Indonesia, Thailand, Philippines, Pakistan, Vietnam, Japan
instrument allows: Equity (direct)

[34] Eco-business II Sub-Fund. Type: Asset Manager / Fund. Home market: global.
Description: eco.business Fund is a Luxembourg impact fund active in Asia.
geography allows: Vietnam, Philippines, Indonesia

[35] SIFEM (Swiss Investment Fund for Emerging Markets). Type: Bilateral Development Finance Institution. Home market: global.
Also known as: SIFEM; Swiss Investment Fund for Emerging Markets; Swiss Investment Fund for Emerging Markets (SIFEM).
Description: Swiss DFI investing in EMs
exclusion excludes: Activities on the Harmonized EDFI Exclusion List are excluded
geography allows: Vietnam, Indonesia, Emerging markets, Global, Bangladesh, Philippines
instrument allows: Senior debt, Fund investment (LP commitment), Equity (direct)
sector allows: Distributed and utility power
ticket_usd allows: 8400000–11600000 (for Senior debt), 15000000–19000000 (for Fund investment (LP commitment))
Recorded deals: 2 in Philippines (Fund investment (LP commitment)); 1 in Vietnam (Senior debt); 1 in Indonesia (Senior debt); 1 in Bangladesh (Senior debt); 1 in Vietnam (Fund investment (LP commitment)).

[36] SEACEF (Southeast Asia Clean Energy Facility) / Clime Capital. Type: Asset Manager / Fund. Home market: global.
Also known as: Southeast Asia Clean Energy Facility.
Description: Singapore-based blended-finance facility managed by Clime Capital Management. SEACEF II reached final close at USD 175M in 2024, deploying early-stage high-risk capital to renewable energy platforms, distributed energy, energy efficiency, e-mobility and grid management across Vietnam, Indonesia and the Philippines. Portfolio includes Mober (PH, EV logistics, USD 6M, 2024) and Nami Distributed Energy (VN, C&I rooftop solar, USD 10M, 2024). Featured on Tara Climate Foundation's Sustainable Finance page.
geography allows: Philippines, Indonesia, Vietnam, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Electric mobility, Commercial and industrial solar, Energy efficiency, Distributed and utility power, Utility-scale renewables, Electric cars and fleets, Behind-the-meter storage
ticket_usd allows: –10000000 (for Senior debt), 6800000–10000000 (for Equity (direct))
Recorded deals: 2 in Philippi

[37] Copenhagen Infrastructure Partners (CIP). Type: Asset Manager / Fund. Home market: global.
Also known as: CIP.
Description: Infrastructure investor focused on sustainable energy
geography allows: Thailand, Bangladesh, Japan, Asia, Philippines, Pakistan, Indonesia, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 100000000–1000000000

[38] Elemental Impact. Type: Asset Manager / Fund. Home market: global.
Description: Climate technology investor with flexible mandate
geography allows: Vietnam, Philippines, Global, Japan, Pakistan, Bangladesh, Thailand, Indonesia
instrument allows: Equity (direct)
ticket_usd allows: 350000–10000000

[39] S2G Special Opportunities Fund. Type: Asset Manager / Fund. Home market: global.
Description: $300MM vehicle investing in asset-oriented companies across food & agriculture, oceans, and energy - known for being flexible and able to grow with companies
instrument allows: Senior debt
ticket_usd allows: 10000000–30000000

[40] EQT Future. Type: Asset Manager / Fund. Home market: global.
Description: Private equity fund focused on climate and wellbeing
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Equity (direct)
ticket_usd allows: 350000000–

[41] Summit Meghnaghat II Power Company Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with IFC (2018–2018); sectors: Energy.
geography allows: Bangladesh

[42] Srizony Bangladesh. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-governmental organization (NGO); IDCOL partner organization for solar home system program; accounted for 5% of SHS installations under IDCOL program as of March 2014
Mandate: IDCOL SHS partner organization; micro-credit distribution of solar home systems
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Consumer durable finance, Residential rooftop solar, MSME equipment finance, Solar home systems / pay-as-you-go, Climate-smart agriculture

[43] Renewable Energy Performance Platform 2 (REPP 2.0). Type: Apex / Wholesale Fund. Home market: global.
Also known as: REPP; REPP 2; REPP 2.0.
Description: Blended-finance platform approved by the Green Climate Fund in October 2023 (FP222) with USD 50m of GCF financing and USD 200m co-financing (USD 250m total), implemented by accredited entity Camco Management Limited and under implementation, estimated completion December 2044.
Mandate: Blended finance for small-scale renewable energy in nine sub-Saharan countries: Cameroon, DR Congo, Lesotho, Madagascar, Malawi, Niger, Nigeria, Sierra Leone, Zambia.
geography allows: Kenya

[44] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Commercial and industrial solar, MSME equipment finance, Climate-smart agriculture, Solar home systems / pay-as-you-go, Mini-grids, Solar irrigation / productive use, Consumer durable finance
tenor_years allows: 1–3 (for Senior debt)

[45] Startup Bangladesh Limited (govt-backed VC). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: govt-backed VC.
geography allows: Bangladesh
instrument allows: Equity (direct), Fund investment (LP commitment), Grant / technical assistance
sector allows: Electric cars and fleets, Distributed and utility power, Climate-smart agriculture
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Bangladesh (Grant / technical assistance).

[46] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Pakistan, Japan, Vietnam, Philippines, East Africa, Indonesia, Global, Thailand, Bangladesh, Africa
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[47] Microsoft Climate Innovation Fund. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: $1B fund for climate tech
geography allows: Bangladesh, Thailand, Pakistan, Vietnam, Japan, Philippines, Indonesia
instrument allows: Equity (direct), Senior debt

[48] BIO. Type: Asset Manager / Fund. Home market: global.
Also known as: Belgian Investment Company for Developing Countries (BIO).
Description: Belgian Investment Company for Developing Countries focusing on private sector development | Total Annual Commitments: ~€200-300 million | Cli Fi Commitments: ~€100-150 million
currency allows: Local currency, US dollar, Euro
exclusion excludes: Does not make investments that breach the Harmonized EDFI Exclusion List
geography allows: Vietnam, Philippines, Pakistan, Indonesia, Bangladesh, Africa, Emerging markets
instrument allows: Fund investment (LP commitment), Equity (direct), Debt, Senior debt, Subordinated / mezzanine debt
sector allows: Mini-grids, Utility-scale renewables, Solar home systems / pay-as-you-go
tenor_years allows: 7–18
ticket_usd allows: 5198515–14040000 (for Equity (direct)), 2787962–16200000 (for Senior debt)
Recorded deals: 4 in Bangladesh (Senior debt); 3 in Bangladesh (instrument unknown); 3 in Indonesia (Senior debt); 3 in Vietnam (Senior debt); 3 in Vietnam (Equity (direct)); 2 in Philippines (Equity (direct)); 1 in V

[49] PT. Solar Kita Teknologi. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Indonesian residential and commercial solar panel system provider offering on-grid, hybrid and off-grid solutions with real-time monitoring via mobile app. 5025 MWh total production.
Mandate: Residential solar installation and financing; B2C and B2B solar PV systems
geography allows: Indonesia
instrument allows: Debt
sector allows: Commercial and industrial solar, Distributed and utility power, Residential rooftop solar
tenor_years allows: 0.25–3, 1–5

## TASK task_id: casestudy/ci_solar_fund/rag/1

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


PROVIDER RECORDS
[0] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar irrigation / productive use, Commercial and industrial solar, Climate-smart agriculture, Utility-scale renewables, MSME equipment finance, Energy efficiency, Climate assets, Solar home systems / pay-as-you-go, Distributed and utility power, Residential rooftop solar
tenor_years only: 3–

[1] ME SOLshare. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: ME SOLshare Ltd; ME SOLshare Ltd. (Bangladesh + Singapore HQ); SOLshare (ME SOLshare Ltd).
Description: Peer-to-peer solar energy trading platform in Bangladesh; connects rural solar home system owners via smart microgrids; IFC advisory reference for Bangladesh solar sector. | [from TARA-00132] Climate-tech company providing peer-to-peer solar microgrid and distributed solar PV/storage solutions; pioneered world-first ICT-enabled P2P electricity trading network in rural Bangladesh; joint venture with MicroEnergy International GmbH
Mandate: P2P solar energy trading; rural microgrid energy access | [from TARA-00132] IDCOL financing partner; SOLgrid peer-to-peer solar technology for households with and without SHS; NGO UBOMUS as implementation partner
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Solar home systems / pay-as-you-go, Mini-grids, Electric three-wheelers, Battery swapping, Residential rooftop solar, EV charging, Commercial an

[2] Resource Development Foundation (RDF). Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: RDF.
Description: Non-governmental non-political philanthropic organization established 1993; IDCOL partner for solar home systems solar irrigation and clean cooking; registered with NGO Affairs Bureau and MRA Bangladesh
Mandate: IDCOL partner for SHS; solar irrigation pumping systems; off-grid rural energy in 46 districts
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Climate-smart agriculture, MSME equipment finance, Clean cooking, Solar irrigation / productive use, Residential rooftop solar, Consumer durable finance

[3] Xurya Daya Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Rooftop solar ESCO offering zero upfront cost financing for residential and commercial solar installations across Indonesia. IFC-backed; B Corp and ISO certified.
Mandate: Distributed rooftop solar financing; zero upfront ESCO model; commercial and industrial clients; IFC partnership
geography allows: Indonesia
sector allows: Behind-the-meter storage, Commercial and industrial solar, MSME equipment finance, Mini-grids

[4] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[5] One Renewable Energy Enterprise, Inc. (OREEI). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: OREEI.
Description: Philippine renewable energy developer; private-sector joint-venture partner delivering solar PV hybrid systems for off-grid island electrification.
geography allows: Philippines

[6] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[7] IDCOL (Infrastructure Development Company Limited). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: IDCOL; Infrastructure Development Company Limited; Infrastructure Development Company Limited (IDCOL).
Description: Bangladesh's leading infrastructure finance intermediary; GCF and IFC investee; channels concessional finance for solar home systems renewable energy and energy efficiency at scale.
Mandate: Renewable energy lending; solar home systems; energy efficiency finance; GCF-accredited direct access entity
currency allows: US dollar (for Senior debt)
exclusion excludes: No direct loans to end users under the SHS Program, No direct loans to end users under the Domestic Biogas Program
geography allows: Bangladesh
instrument allows: Grant / technical assistance, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Solar home systems / pay-as-you-go, Solar irrigation / productive use, Climate assets, Clean cooking, Commercial and industrial solar, Energy efficiency, Mini-grids
tenor_years only: –9 (for Senior 

[8] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[9] TM Energy. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Private energy company; referenced as an IDCOL partner organization for solar home systems in Bangladesh but website and organizational details not confirmed from direct primary sources
Mandate: IDCOL SHS partner organization
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go

[10] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[11] Bangla SUN Solar Energy Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Bangladesh

[12] Summit Meghnaghat II Power Company Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with IFC (2018–2018); sectors: Energy.
geography allows: Bangladesh

[13] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[14] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[15] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[16] Summit Bibiyana II Power Company Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with IFC (2015–2015); sectors: Energy.
geography allows: Bangladesh

[17] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[18] Nizam Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan solar EPC developer and 25% equity partner in 150MW Sukkur solar project; offers commercial solar with multiple bank financing partners (JS Bank, Meezan, Faysal, Alfalah)
Mandate: Solar EPC + financing facilitation for commercial and SME customers; bank-partnered installment programs; utility-scale project equity
geography allows: Pakistan
instrument allows: Equity (direct), Debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar, Mini-grids, MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage

[19] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[20] Celsius Industries. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech investor focused on energy and manufacturing
geography allows: Pakistan, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
ticket_usd allows: –5000000

[21] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[22] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[23] Beximco Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Bangladesh's largest private sector conglomerate; issued Bangladesh's first-ever private sector Green Sukuk Al Istisna'a (BDT 30 billion) in 2021 to finance two solar power plants (200 MW Teesta Solar and Korotoa Solar) and textile expansion
Mandate: Issued BDT 30B Green Sukuk Al Istisna'a (2021); 50% privately placed; 25% to shareholders; 25% public IPO; 9% base return; 5-year tenure; conversion rights to equity; proceeds for Teesta Solar (200MW) and Korotoa Solar power plants plus textile machinery
geography allows: Bangladesh
sector allows: Utility-scale renewables, Climate assets

[24] Srizony Bangladesh. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-governmental organization (NGO); IDCOL partner organization for solar home system program; accounted for 5% of SHS installations under IDCOL program as of March 2014
Mandate: IDCOL SHS partner organization; micro-credit distribution of solar home systems
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Consumer durable finance, Residential rooftop solar, MSME equipment finance, Solar home systems / pay-as-you-go, Climate-smart agriculture

[25] PT. Solar Kita Teknologi. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Indonesian residential and commercial solar panel system provider offering on-grid, hybrid and off-grid solutions with real-time monitoring via mobile app. 5025 MWh total production.
Mandate: Residential solar installation and financing; B2C and B2B solar PV systems
geography allows: Indonesia
instrument allows: Debt
sector allows: Commercial and industrial solar, Distributed and utility power, Residential rooftop solar
tenor_years allows: 0.25–3, 1–5

[26] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Commercial and industrial solar, MSME equipment finance, Climate-smart agriculture, Solar home systems / pay-as-you-go, Mini-grids, Solar irrigation / productive use, Consumer durable finance
tenor_years allows: 1–3 (for Senior debt)

[27] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[28] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[29] Reon Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan's largest solar EPC company (500MW+ installed); offers PPA and Energy-as-a-Service models for commercial/industrial customers
Mandate: Long-term PPA (10-15 years) for C&I solar; BESS integration; telecom tower energy; industrial sector (textile exporters seeking tariffs below PKR 15/unit)
geography allows: Bangladesh, Pakistan
sector allows: Commercial and industrial solar, Behind-the-meter storage, Mini-grids, EV charging
tenor_years allows: 10–15

[30] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Pakistan, Japan, Vietnam, Philippines, East Africa, Indonesia, Global, Thailand, Bangladesh, Africa
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[31] Scatec Solar Bangladesh B.V.. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Bangladesh
sector allows: Utility-scale renewables

[32] EDF. Type: Strategic Corporate / Captive Finance. Home market: global.
Also known as: Électricité de France (EDF).
Description: Energy company with comprehensive investment capabilities
geography allows: Pakistan, Bangladesh, Indonesia, Global, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 10000000–500000000

[33] Keiki Capital. Type: Asset Manager / Fund. Home market: global.
Description: Early-stage climate tech investor, with partner who spun out Sunseed for project finance
geography allows: Bangladesh, Indonesia, Vietnam

[34] Excelerate Energy Bangladesh Limited. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 3 transaction(s) with BII, FMO, IFC (2017–2017); sectors: Energy.
geography allows: Bangladesh

[35] Startup Bangladesh Limited (govt-backed VC). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: govt-backed VC.
geography allows: Bangladesh
instrument allows: Equity (direct), Fund investment (LP commitment), Grant / technical assistance
sector allows: Electric cars and fleets, Distributed and utility power, Climate-smart agriculture
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Bangladesh (Grant / technical assistance).

[36] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[37] SEACEF (Southeast Asia Clean Energy Facility) / Clime Capital. Type: Asset Manager / Fund. Home market: global.
Also known as: Southeast Asia Clean Energy Facility.
Description: Singapore-based blended-finance facility managed by Clime Capital Management. SEACEF II reached final close at USD 175M in 2024, deploying early-stage high-risk capital to renewable energy platforms, distributed energy, energy efficiency, e-mobility and grid management across Vietnam, Indonesia and the Philippines. Portfolio includes Mober (PH, EV logistics, USD 6M, 2024) and Nami Distributed Energy (VN, C&I rooftop solar, USD 10M, 2024). Featured on Tara Climate Foundation's Sustainable Finance page.
geography allows: Philippines, Indonesia, Vietnam, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Electric mobility, Commercial and industrial solar, Energy efficiency, Distributed and utility power, Utility-scale renewables, Electric cars and fleets, Behind-the-meter storage
ticket_usd allows: –10000000 (for Senior debt), 6800000–10000000 (for Equity (direct))
Recorded deals: 2 in Philippi

[38] Copenhagen Infrastructure Partners (CIP). Type: Asset Manager / Fund. Home market: global.
Also known as: CIP.
Description: Infrastructure investor focused on sustainable energy
geography allows: Thailand, Bangladesh, Japan, Asia, Philippines, Pakistan, Indonesia, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 100000000–1000000000

[39] Canadian Climate and Nature Fund for the Private Sector in Asia (CANPA). Type: Bilateral Development Finance Institution. Home market: global.
Also known as: CANPA; CFPS II; Canadian Climate Fund for the Private Sector in Asia; Canadian Climate Fund for the Private Sector in Asia II (CFPS II).
Description: Canadian bilateral climate finance for Asia region including multiple TARA markets. | [from TARA-06294] Canadian blended finance fund; explicitly Asia-focused with multiple TARA market exposure. | [from TARA-06383] Canadian climate fund is managed through ADB for Asian private-sector projects.
geography allows: Cambodia, Vietnam, Japan, Indonesia, Bangladesh, Thailand, Philippines, Asia, India, Pakistan
instrument allows: Subordinated / mezzanine debt, Guarantee / credit enhancement, Senior debt, Grant / technical assistance
instrument excludes: Equity (direct)
sector allows: EV charging

[40] Eco-business II Sub-Fund. Type: Asset Manager / Fund. Home market: global.
Description: eco.business Fund is a Luxembourg impact fund active in Asia.
geography allows: Vietnam, Philippines, Indonesia

[41] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[42] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Bangladesh
instrument allows: Equity (direct)

[43] Taranis Carbon Ventures. Type: Asset Manager / Fund. Home market: global.
Description: €300M evergreen fund for carbon solutions
geography allows: Global, Philippines, Bangladesh, Indonesia, Japan, Thailand, Pakistan, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 5000000–20000000

[44] Gravity Climate Fund. Type: Asset Manager / Fund. Home market: global.
Description: Israeli early-stage VC investing in climate tech
instrument allows: Equity (direct)
ticket_usd allows: 3000000–9300000

[45] Pubali Bank Limited. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
Description: One of Bangladesh's oldest and largest private commercial banks; BII investee for climate finance 2022; broad retail and SME lending network.
Mandate: Climate-aligned lending; SME finance
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Climate-smart agriculture, Energy efficiency, Climate assets, Distributed and utility power

[46] Rio Tinto Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Mining company VC
geography allows: Bangladesh, Indonesia, Thailand, Philippines, Pakistan, Vietnam, Japan
instrument allows: Equity (direct)

[47] Fortescue Energy Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm focusing on industrial decarbonization
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 2000000–8000000

[48] Nari Maitree. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-governmental organization; listed in CAMPE NGO directory for Bangladesh; referenced as an IDCOL solar partner but scope of IDCOL engagement not confirmed from primary source
Mandate: IDCOL SHS partner organization
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go

[49] IndusAge Partners. Type: Asset Manager / Fund. Home market: global.
Description: Indian impact fund; South Asia focused with active investments in TARA region.
geography allows: Bangladesh
