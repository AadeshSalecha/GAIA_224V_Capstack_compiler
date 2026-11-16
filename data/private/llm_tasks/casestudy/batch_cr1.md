# Batch cr1: 4 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: casestudy/gridless/rag/0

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


PROVIDER RECORDS
[0] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[1] M-KOPA UGANDA LIMITED. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Also on UMRA list (as M-KOPA UGANDA LIMITED). Pay-as-you-go asset-financing provider (solar, later broader asset finance); FMO: connected 500,000+ homes in East Africa on daily mobile-money payment plans. Parent M-KOPA Holdings Limited. | M-KOPA Uganda: over UGX 1 trillion cumulative credit unlocked for 1M+ customers since 2013 launch; 3,500+ agents; 2024 tax UGX 20bn+ and local procurement UGX 120.8bn+ (company release 2026-07-02). Uganda product pages are smartphones, digital loans and bundled services; the group is five markets. (src: https://www.m-kopa.com/newsroom/m-kopa-uganda-unlocks-over-ugx-1-trillion-in-credit-and-launches-new-upgrade-benefits)
Mandate: FMO: finance for pay-as-you-go solar systems sold to low-income off-grid households.
geography allows: Kenya, Uganda
instrument allows: Debt
sector allows: Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Solar home systems / pay-as-you-go, Asset finance capability

[2] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[3] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[4] M-KOPA Kenya Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Connected asset-financing (pay-as-you-go) platform for solar home systems, smartphones and cash loans in Kenya (per FMO disclosure).
geography allows: Uganda, Kenya
sector allows: Solar home systems / pay-as-you-go, Electric two-wheelers, Electric three-wheelers, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Electric cars and fleets

[5] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[6] EQUITY FOR TANZANIA LIMITED. Type: Non-Bank Financial Institution (NBFI). Home market: Tanzania.
Description: Moshi-based leasing company for SMEs and farmers (FMO: loans usually up to USD 60,000, no collateral other than the equipment). Financial leasing company licensed and supervised by the Bank of Tanzania (Financial Leasing Company list). Head office: P. O. BOX 7293, MOSHI, KILIMANJARO.
Mandate: Asset-based (lease) finance for small enterprises and farmers with zero collateral beyond the leased equipment (FMO disclosure). | [tanzania_dfi.csv] Equipment leases up to approx. USD 60,000 with no collateral except the equipment itself (FMO disclosure); FMO MASSIF USD 1M to expand lease portfolio.
geography allows: Tanzania
sector allows: Climate-smart agriculture, MSME equipment finance

[7] Mogo Loans - SMC Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Money lender / asset-finance lender (hire purchase of motorcycles incl. electric boda bodas via branches in Ndeeba, Bombo Road, Nakawa, Jinja, Mbarara). UMRA Tier 4 list prints 'MOGO LOANS- SMC LIMITED' (ML 1599, head office Plot 7 Devon Avenue, family G) - also on UMRA list. Trades as MOGO Uganda. | Part of Eleving Group (listed, Baltic). Eleving 12M 2025 results: Uganda net loan and used-vehicle-rent portfolio EUR 32.6M at 31 Dec 2025 (7.3% of group EUR 446.6M) vs EUR 30.8M at 31 Dec 2024; smartphone/device financing launched in Uganda Q1 2025 (reported jointly with Kenya). (src: https://nasdaqbaltic.com/market/upload/reports/elev/2025_q4_en_con.pdf) | Products on own site: boda boda, VIP, second-hand and electric boda loans, car logbook loans up to UGX 50M, logbook Xpress up to UGX 25M, salary loans for government employees, smartphone loans. Part of Eleving Group per PML Daily. (src:
Mandate: Electric boda boda hire-purchase loans: Zembo Thunder (UGX 4.35m price, UGX 600k depo

[8] Kenya Climate Ventures Limited (KCV). Type: Asset Manager / Fund. Home market: Kenya.
Also known as: KCV.
Description: Climate impact investment company and specialised climate fund manager, founded 2016 with seed capital from Danida and UK Aid (FCDO); de-risks early and growth-stage gender-inclusive climate-smart enterprises in Kenya with patient, affordable capital plus business growth support.
Mandate: Mission: invest, de-risk and grow early-stage climate-smart and gender-inclusive enterprises transforming underserved markets, in Kenya and beyond. Sectors: agribusiness, renewable energy, waste and circularity, commercial forestry, water. | [kenya_assetmanagers.csv] Climate impact investment company de-risking early and growth stage gender-inclusive, climate-smart enterprises in Kenya (tailored patient and affordable capital plus business growth support); sectors: agribusiness, renewable energy, waste and circularity, commercial forestry, water. CMA: aims to establish and manage specialised Climate Impact Funds for gender inclusion, climate adaptation and mitigation. | Newly CMA-li

[9] DOE GGRF+. Type: Apex / Wholesale Fund. Home market: global.
Description: $27 billion U.S. federal program funding clean energy and climate projects to reduce greenhouse gas emissions
instrument allows: Senior debt, Grant / technical assistance

[10] CircularIT Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Focus on circular economy and sustainability
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[11] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[12] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[13] Brighter Life Kenya 1 Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Off-balance-sheet Kenyan financing vehicle (BLK1) that acquires pay-as-you-go solar home system receivables from d.light Limited (d.light Kenya); structured in 2020 as the first of a series of vehicles; expanded Jan 2021 to up to ~USD 127m (KES equivalent) of receivables over a two-year commitment period.
currency allows: US dollar, Local currency
geography allows: Kenya
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Consumer durable finance

[14] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[15] Zorays Solar Pakistan. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC firm; pioneer in net metering; offers solar financing via JS Bank at SBP scheme rate (6%, up to 60 installments); primary partner bank: JS Bank
Mandate: Net metering solar for residential and commercial; 6% markup, up to 60 months installments via JS Bank; JS Bank requires collateral (up to PKR 2.5M residential, PKR 10M commercial)
exclusion excludes: No battery or hybrid system financing via the JS Bank channel, Financing does not cover battery costs; systems are net-metered only
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Residential rooftop solar, Commercial and industrial solar
tenor_years allows: –5 (for Senior debt)

[16] Microsoft Climate Innovation Fund. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: $1B fund for climate tech
geography allows: Bangladesh, Thailand, Pakistan, Vietnam, Japan, Philippines, Indonesia
instrument allows: Equity (direct), Senior debt

[17] Balloon Ventures Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: DFC: lends about USD 10k-100k to small and micro enterprises, bundled with tech-enabled business support, through registered branches in Uganda and Kenya ("BVL Uganda"). HQ shown as Uganda because DFC lists Uganda as host country; legal domicile not stated.
Mandate: DFC: SMEs too large for microfinance and too small for banks; emphasis on women and rural borrowers.
geography allows: Uganda

[18] Fintech-focused Africa Fund (backed by MyGrowthFund Venture Partners; domiciled at KIFC). Type: Asset Manager / Fund. Home market: Rwanda.
Also known as: backed by MyGrowthFund Venture Partners; domiciled at KIFC.
Description: Fintech-focused Africa fund announced by KIFC at a forum in Dubai; USD 50 million size with a stated goal of growing to USD 120 million; domiciled in the Kigali International Financial Centre, Rwanda. Page states the fund is backed by MyGrowthFund Venture Partners; no investors named. Fund name as published is descriptive, not a legal name.
geography allows: Rwanda

[19] Spearhead Africa Infrastructure Fund (SAIF). Type: Asset Manager / Fund. Home market: Kenya.
Also known as: SAIF.
Description: Kenya shilling-denominated infrastructure debt fund listed on the Nairobi Securities Exchange on 19 May 2026 (first infrastructure fund listed on the NSE); managed by Spearhead Africa Asset Management (CMA-regulated); IPO raised KES 3.4 billion.
Mandate: Invests in a diversified portfolio of senior debt in infrastructure projects in East Africa using Kenyan shillings (renewable energy, digital infrastructure, logistics, electrification). | Reported return target 5-6 percentage points above the prevailing 10-year government bond yield; no lock-in (tradable on NSE), unlike 10-20 year private infrastructure funds. (src: https://serrarigroup.com/kenyas-first-infrastructure-fund-lists-on-nse/)
geography allows: Kenya
sector allows: Utility-scale renewables

[20] Kenya Development Corporation Ltd (KDC). Type: State-Owned / Policy Bank. Home market: Kenya.
Also known as: KDC.
Description: Kenya's single cross-sector development finance institution, established 27 November 2020 to merge the Industrial and Commercial Development Corporation (ICDC), Tourism Finance Corporation and IDB Capital Limited. Listed among the National Treasury's affiliated institutions.
Mandate: Green Financing Facility: medium and large financially viable green investments with measurable climate impact (renewable energy, water and sanitation, circular waste management, sustainable agri value-chain equipment, green building materials); green project/asset finance, working capital or equity; tenor 5-15 years; registered Kenyan entity, 3 years operations for expansion. Wholesale Finance Facility: term loans (min KES 10m, 3-10 years) to commercial banks focused on MSMEs, licensed digital credit providers, microfinance banks, SACCOs and government financial agencies for on-lending to MSMEs. Project Finance: up to 15 years incl. 2-year grace, promoter contribution at least 3

[21] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[22] Keiki Capital. Type: Asset Manager / Fund. Home market: global.
Description: Early-stage climate tech investor, with partner who spun out Sunseed for project finance
geography allows: Bangladesh, Indonesia, Vietnam

[23] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[24] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[25] Marubeni Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: 100% corporate VC subsidiary of Marubeni Corporation; established June 2019. Seeks innovative startups in cleantech, energy transition, agritech, fintech, and digital innovation that can leverage Marubeni's global platform.
Mandate: Cleantech and energy transition CVC; seeks startups that can benefit from Marubeni's global reach; portfolio themes: energy, agriculture, fintech, digital innovation; early-stage equity investments
geography allows: Global, Pakistan, Japan, Philippines, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
sector allows: Distributed and utility power, Climate-smart agriculture, Climate assets

[26] Renewable Energy Performance Platform 2 (REPP 2.0). Type: Apex / Wholesale Fund. Home market: global.
Also known as: REPP; REPP 2; REPP 2.0.
Description: Blended-finance platform approved by the Green Climate Fund in October 2023 (FP222) with USD 50m of GCF financing and USD 200m co-financing (USD 250m total), implemented by accredited entity Camco Management Limited and under implementation, estimated completion December 2044.
Mandate: Blended finance for small-scale renewable energy in nine sub-Saharan countries: Cameroon, DR Congo, Lesotho, Madagascar, Malawi, Niger, Nigeria, Sierra Leone, Zambia.
geography allows: Kenya

[27] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[28] Equity Bank Uganda Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Subsidiary of Equity Group Holdings (Kenya); formerly Uganda Microfinance Limited, renamed 2008 (https://en.wikipedia.org/wiki/Equity_Bank_Uganda_Limited). | Equity Bank Uganda FY2025: profit after tax KSh3.6bn (about USD 24m), pre-tax profit KSh4.52bn (USD 30.1m); Q3 2025 total equity USD 143.1m. Bank-level audited UGX total assets for Dec 2025 not found (bank site blocked); last published figure seen is UGX 3.748tn at 31 Dec 2023 (secondary source). (src: https://businessday.ng/uncategorized/article/equity-bank-uganda-leads-profit-surge-as-regional-units-deliver-half-of-earnings/)
Mandate: UGX bond activity: no evidence found of Equity Bank Uganda issuing UGX corporate bonds or arranging corporate notes. (src: https://en.wikipedia.org/wiki/Equity_Bank_Uganda_Limited)
currency allows: Uganda local currency (UGX)
geography allows: Uganda
instrument allows: Senior debt
sector allows: MSME equipment finance, Solar irrigation / productive use, Solar home systems / pay-as-you-go, Resid

[29] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[30] Nizam Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan solar EPC developer and 25% equity partner in 150MW Sukkur solar project; offers commercial solar with multiple bank financing partners (JS Bank, Meezan, Faysal, Alfalah)
Mandate: Solar EPC + financing facilitation for commercial and SME customers; bank-partnered installment programs; utility-scale project equity
geography allows: Pakistan
instrument allows: Equity (direct), Debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar, Mini-grids, MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage

[31] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[32] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Pakistan, Japan, Vietnam, Philippines, East Africa, Indonesia, Global, Thailand, Bangladesh, Africa
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[33] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[34] OFF-GRID ELECTRIC TANZANIA LIMITED. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Off-Grid Electric Tanzania Ltd (brand ZOLA Electric): off-grid solar home systems, design, manufacture, distribution and financing via Pay-As-You-Go (3-year pay plan) (FMO disclosure).
Mandate: FMO USD 12.5M local-currency financing for inventory and scale-up of PAYGo solar.
geography allows: Tanzania
sector allows: Solar home systems / pay-as-you-go, Consumer durable finance
tenor_years allows: 3–3

[35] Centenary Rural Development Bank Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Commercial bank with rural/microfinance focus. Total assets UGX 8.61tn at Dec 2025 (deposits UGX 5.27tn, PAT UGX 424.2bn), per bank's results page https://centenarybank.co.ug/article/our-2025-financial-results/35. Ownership not verified.
Mandate: Rural and microfinance-oriented commercial banking with agriculture and green loan products (https://centenarybank.co.ug/article/our-2025-financial-results/35). | UGX bond activity: primary dealer in Government securities and holder of T-bills/bonds per its site; no evidence found of Centenary issuing UGX corporate bonds or buying corporate notes. Funding side is lines from EIB (EUR 50m, matched to a EUR 100m programme), Proparco and AGF. (src: https://centenarybank.co.ug/about) | [uganda_dfi.csv] Proparco: guarantee and credit line to grow the mission portfolio (micro, small, medium, agri). DFC: off-grid energy lending guaranty.
geography allows: Uganda
instrument allows: Senior debt
sector allows: Solar home systems / pay-a

[36] K4 Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: K4 Ventures is the corporate venture capital arm of Kansai Electric Power Company. It invests in areas such as energy storage, mobility, AI, IoT, big data, and robotics.
geography allows: Japan
instrument allows: Equity (direct)
instrument excludes: Debt
sector allows: Residential rooftop solar, Electric three-wheelers, Climate assets, Electric buses, EV charging, Electric cars and fleets, Electric mobility, Solar home systems / pay-as-you-go

[37] M-KOPA Kenya Mobility Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Kenyan subsidiary of M-KOPA Group (founded 2023) whose principal activities are the sale and financing of electric motorbikes and batteries to customers in Kenya, per FMO disclosure.
Mandate: Sale and financing of electric motorbikes and electric batteries to customers in Kenya.
geography allows: Kenya
instrument allows: Debt
sector allows: Electric two-wheelers, Electric cars and fleets, Battery swapping, MSME equipment finance, Asset finance capability

[38] KCB Bank Uganda Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Part of KCB Group (Kenya) since 2007; licensed commercial bank, per https://ug.kcbgroup.com/about-us. | Total assets UGX 1,718.5bn (UGX 1,718,501,369 thousand) at 31 Dec 2024, up from UGX 1,317.6bn at Dec 2023; customer deposits UGX 1,246bn, net loans UGX 903bn, income UGX 241bn (+45%). Latest full-year statements on the bank site are the FY2024 summary (posted as the Q2 2025 file) and FY2023; no FY2025 statement posted. (src: https://ug.kcbgroup.com/about-us/financials)
Mandate: UGX bond activity: receiving bank for Platinum Credit (U) Ltd's UGX 70bn Medium Term Note Programme (arranger Dyer & Blair); Tranche 1 issued 30 Sep 2026 raised UGX 30bn (3/5/8-year series at 16.5%/17.4%/19.0%), 246% subscribed, listed on the USE 5 Oct 2026. Holds marketable (trading) securities; no evidence found of KCB Uganda issuing its own UGX bonds. (src: https://www.use.or.ug/uploads/f2993954-82ce-4b88-92d1-3ba2b44f91ad.pdf) | [uganda_dfi.csv] FMO: growth of SME lending in Uganda.
geography allows: Ugan

[39] Fortescue Energy Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm focusing on industrial decarbonization
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 2000000–8000000

[40] Fortune Credit Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: CBK-licensed digital credit provider (non-deposit-taking) (licensed March 6, 2024).
currency allows: Kenya local currency (KES)
geography allows: Kenya
instrument allows: Senior debt
sector allows: Electric three-wheelers, Solar home systems / pay-as-you-go, Electric two-wheelers, Climate-smart agriculture, Motorcycle finance (any drivetrain), Clean cooking, Energy efficiency, Consumer durable finance, MSME equipment finance, Residential rooftop solar
tenor_years allows: 2–2 (for Senior debt)

[41] Ecobank Uganda Limited. Type: Commercial Bank (Private Domestic). Home market: Uganda.
Description: Subsidiary of Ecobank Transnational Incorporated (ETI), Lome. | Total assets UGX 1,269,083,732 thousand (UGX 1.27tn) at 31 Dec 2025, up from UGX 688.9bn at Dec 2024; customer deposits UGX 943.6bn; PAT UGX 24.3bn (2024: UGX 10.8bn); total qualifying capital UGX 152.0bn. Auditor emphasis of matter: paid-up capital UGX 142.2bn was below the UGX 150bn minimum capital requirement at 31 Dec 2025 (capital-compliance watch item). (src: https://ecobank.com/ug/personal-banking/countries)
geography allows: Uganda

[42] PT1. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech venture investor
instrument allows: Equity (direct)
ticket_usd allows: 500000–4000000

[43] African Guarantee Fund for Small and Medium-Sized Enterprises. Type: Credit Guarantor (non-DFI). Home market: Uganda.
Description: Pan-African partial credit guarantor to SME lenders (Partner Financial Institutions). Legal seat reported as a Mauritius company operating from Nairobi (third-party source; AGF's own site was unreachable from the sandbox). Not in GAIA under 'African Guarantee Fund'/'Africa Guarantee Fund' (checked).
Mandate: Per UDB (31 Jan 2024): Loan Portfolio Guarantee 'to scale up lending to SMEs, Women, Youth-affiliated businesses, and green projects in Uganda' (UGX 16bn credit, c. USD 5M); AGF also provides a green guarantee for low-carbon/climate-resilient SMEs and the AfDB AFAWA guarantee for women-led business.
currency allows: Uganda local currency (UGX), Local currency
exclusion excludes: Sectors listed in AGF's exclusion list are not covered by the Loan Portfolio Guarantee
geography allows: Uganda, Africa, Rwanda, Tanzania, Kenya
instrument allows: Guarantee / credit enhancement
sector allows: MSME equipment finance, Energy efficiency, Climate-smart agricultur

[44] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Japan, Indonesia, Philippines, Thailand, Vietnam
instrument allows: Equity (direct)
sector allows: Electric mobility

[45] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[46] CrossBoundary Energy. Type: Asset Manager / Fund. Home market: global.
geography allows: Kenya, Africa, Uganda, Rwanda
sector allows: Mini-grids, Commercial and industrial solar

[47] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[48] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Bangladesh
instrument allows: Equity (direct)

[49] SMBC Nikko Securities Inc.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Investment banking arm of SMBC Group (Sumitomo Mitsui Financial Group); top primary dealer for Japan Climate Transition Bonds; arranges green bonds and sustainability-linked bonds for renewable energy issuers; applies net proceeds to renewable energy and solar project finance.
Mandate: Top primary dealer for Japan Climate Transition Bonds; green bond and SLB mandate for renewable energy; strong track record providing project finance for solar and wind
geography allows: Thailand, Global, Asia, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines, Japan
instrument allows: Senior debt
sector allows: Utility-scale renewables

## TASK task_id: casestudy/oyika/rag/0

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


PROVIDER RECORDS
[0] Electrum. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Gojek-TBS EV joint venture — Indonesia's #1 electric motorcycle brand with 350+ battery swap stations. Offers in-house EV financing from Rp 45000/day. 10000+ active users.
Mandate: EV financing and battery swap network; captive finance for electric motorcycle fleet; Gojek driver programme
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: MSME equipment finance, Battery swapping, Electric two-wheelers, Electric cars and fleets

[1] Oyika (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Cambodia, Indonesia, Thailand
sector allows: Battery swapping, Electric two-wheelers

[2] WOM Finance (PT Wahana Ottomitra Multiartha Tbk). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: PT Wahana Ottomitra Multiartha Tbk.
Description: Listed Astra group multifinance company; focuses on motorcycle financing with women-friendly products and rural outreach; OJK-supervised
Mandate: Motorcycle consumer financing; women and rural customer segment focus
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Climate assets

[3] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[4] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[5] Washakie Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Energy transition focused equipment finance
ticket_usd allows: 200000–50000000

[6] Mandiri Tunas Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Bank Mandiri and Tunas Ridean joint venture multifinance company specialising in automotive and motorcycle financing linked to Tunas dealer network
Mandate: Automotive vehicle financing; dealer-linked financing via Tunas Ridean network
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric cars and fleets, Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[7] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[8] Marubeni Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: 100% corporate VC subsidiary of Marubeni Corporation; established June 2019. Seeks innovative startups in cleantech, energy transition, agritech, fintech, and digital innovation that can leverage Marubeni's global platform.
Mandate: Cleantech and energy transition CVC; seeks startups that can benefit from Marubeni's global reach; portfolio themes: energy, agriculture, fintech, digital innovation; early-stage equity investments
geography allows: Global, Pakistan, Japan, Philippines, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
sector allows: Distributed and utility power, Climate-smart agriculture, Climate assets

[9] PT Dipo Star Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Asset finance capability

[10] PT Suzuki Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets

[11] Adira Finance (PT Adira Dinamika Multi Finance Tbk). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: Adira Finance; PT Adira Dinamika Multi Finance Tbk.
Description: Listed multifinance company subsidiary of Bank Danamon (MUFG group); Indonesia's largest motorcycle and automotive consumer financing company with nationwide branch coverage
Mandate: Consumer financing for motorcycle and automotive; multipurpose personal loans
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric cars and fleets, Climate assets, Motorcycle finance (any drivetrain), Electric two-wheelers, MSME equipment finance

[12] PT Kresna Reksa Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.25–2 (for Senior debt)

[13] Honda Xcelerator Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Honda Xcelerator Ventures operates as a program focused on open innovation and corporate venturing within the mobility sector. The company engages in partnerships, co-development, and investments to support technology development and business model changes. Honda Xcelerator Ventures serves innovators and startups in the automotive and technology industries. Honda Xcelerator Ventures was formerly known as Honda Innovations. It was founded in 2015 and is based in Tokyo, Japan.
geography allows: Vietnam, Japan, Global, Indonesia, Thailand
instrument allows: Equity (direct)
sector allows: Climate assets, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[14] PT FAZZ CAPITAL FINANCE. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Debt
sector allows: Consumer durable finance, MSME equipment finance, Climate assets

[15] Modalku (Funding Societies Indonesia). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: Funding Societies Indonesia.
Description: OJK-licensed P2P SME lending platform (Funding Societies regional network). Products: term loans; invoice financing; PO financing. Rp 9.04T disbursed; 99.2% repayment rate; 74700 borrowers.
Mandate: SME lending; invoice and PO financing; supply chain working capital; OJK regulated
geography allows: Indonesia
sector allows: Climate assets

[16] Hyundai Capital Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[17] Koru Venture Capital Pte. Ltd.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: convertible-debt, equity.
geography allows: Cambodia, Philippines, Thailand, Vietnam, Asia, Singapore, Indonesia
instrument allows: Equity (direct), Debt

[18] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[19] PT Federal International Finance (FIFGROUP). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: FIFGROUP; FIFGROUP (PT Federal International Finance); PT Federal International Finance.
Description: Astra group multifinance company with licensed subsidiaries: FIFASTRA (motorcycle leasing), SPEKTRA (consumer electronics), FINATRA (multipurpose), AMITRA (sharia), FLEET (fleet management); OJK-supervised
Mandate: Motorcycle and consumer goods leasing; fleet financing; multi-product OJK-licensed multifinance under Astra group
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate assets, Consumer durable finance, Electric cars and fleets, MSME equipment finance, Solar home systems / pay-as-you-go, Residential rooftop solar, Electric mobility, Asset finance capability, Electric two-wheelers

[20] Oto Finance (PT Oto Multiartha). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: PT Oto Multiartha.
Description: Sumitomo-backed multifinance company providing motorcycle and automotive consumer financing across Indonesia; OJK-supervised
Mandate: Motorcycle and automotive consumer financing
geography allows: Indonesia
instrument allows: Debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[21] PT Reksa Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Motorcycle finance (any drivetrain), Climate assets
tenor_years allows: –5

[22] Toyota Astra Financial Services (TAF). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: TAF.
Description: Joint venture multifinance company between Toyota Motor Finance and Astra International providing Toyota vehicle financing, leasing and EV financing in Indonesia
Mandate: Toyota automotive financing and leasing; EV financing products under Toyota-Astra JV
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets, Electric cars and fleets

[23] Grab Financial Group Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Grab Indonesia financial services arm. Operates Southeast Asia's largest EV fleet in Indonesia (11000+ EVs since 2019). EV financing embedded in driver onboarding; GrabModal Mantul MSME lending.
Mandate: Driver EV financing; fleet electrification; MSME lending for drivers and merchants
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Insurance / reinsurance, Senior debt
sector allows: Electric cars and fleets, Electric two-wheelers, MSME equipment finance

[24] Oita Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Oita Venture Capital is a venture arm of Oita Bank (TYO: 8392).
geography allows: Japan
sector allows: Climate assets

[25] Grab Drive-to-Own / EM Motor (fleet EV). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: fleet EV.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Electric two-wheelers, Electric cars and fleets
tenor_years allows: –6 (for Senior debt), 2–3

[26] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[27] PT Fuji Finance Indonesia Tbk. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, MSME equipment finance, Motorcycle finance (any drivetrain), Consumer durable finance, Asset finance capability

[28] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[29] PT Astrido Pacific Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[30] PT Kredivo Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: Consumer durable finance, Climate assets, Electric two-wheelers, Motorcycle finance (any drivetrain), MSME equipment finance
tenor_years allows: –3 (for Debt)

[31] Astra Auto Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Electric cars and fleets, Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)

[32] Watu Credit Uganda Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Non-deposit-taking asset-finance lender for boda bodas/tuk tuks (ICE and EV motorcycles) and smartphones; wholly owned by Watu Holding Limited (Mauritius), 8 African operating companies. On UMRA Tier 4 list as 'WATU CREDIT UGANDA' (ND 0589, family G) - also on UMRA list. | Uganda operations: entered Uganda July 2019; 29 branches, 300+ dealer partners, 10,000+ agents, 880 employees (July 2026); Watu Simu smartphone financing passed 1 million devices (500,000 in 2025). Loan book not disclosed; Watu Uganda Country Manager Damien Gueroult. (src: https://www.independent.co.ug/watu-uganda-reaches-one-million-device-financing-milestone/) | Earlier snapshot (Dec 2022): 17 branches, 440+ staff and 52,000+ two-wheeler loans in Uganda; FMO (Nov 2024 disclosure): 140,000+ clients across Uganda, about 90% aged 20-28 and about 70% rural. (src: https://www.africaprivateequitynews.com/p/ahl-venture-part
Mandate: Pay-as-you-go MSME mobility financing for youth and rural entrepreneurs; growing e-

[33] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[34] Mitsui Leasing Capital Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Japanese Mitsui group leasing and multifinance company providing equipment and vehicle leasing in Indonesia under OJK license
Mandate: Equipment and vehicle leasing; capital goods financing under Mitsui group
geography allows: Indonesia
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets

[35] K4 Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: K4 Ventures is the corporate venture capital arm of Kansai Electric Power Company. It invests in areas such as energy storage, mobility, AI, IoT, big data, and robotics.
geography allows: Japan
instrument allows: Equity (direct)
instrument excludes: Debt
sector allows: Residential rooftop solar, Electric three-wheelers, Climate assets, Electric buses, EV charging, Electric cars and fleets, Electric mobility, Solar home systems / pay-as-you-go

[36] PT Modalku Finansial Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance
tenor_years allows: –10

[37] PT Armada Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
exclusion excludes: Does not offer motorcycle or EV financing products
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance, Asset finance capability, Motorcycle finance (any drivetrain)

[38] PT Tez Capital and Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Consumer durable finance

[39] PT Gratama Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain), MSME equipment finance, Asset finance capability
tenor_years allows: –1 (for Senior debt)

[40] Decathlon Capital Partners. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Revenue-based financing provider
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–12000000

[41] Japan International Cooperation Agency (JICA). Type: Bilateral Development Finance Institution. Home market: Japan.
Also known as: JICA; JICA (Japan International Cooperation Agency); Japan International Cooperation Agency.
Description: Japan's government development cooperation agency providing ODA loans, grants, and technical cooperation globally. Operates Private Sector Investment Finance (PSIF) through vehicles including the TADAC trust fund to co-invest alongside private sector in developing countries for inclusive growth and sustainable development.
Mandate: Co-finances private sector projects in developing countries through Private Sector Investment Finance (PSIF); TADAC trust fund vehicle invests in financial inclusion and clean energy; sustainability-linked loans (e.g. Northeast Brazil clean power distribution); distributed solar and energy access as part of SDG-aligned mandate; SE Asia operations cover Indonesia, Philippines, Thailand, Vietnam among others
exclusion excludes: Does not finance pre-investment capacity building activities
geography allows: Japan, Thailand, Vie

[42] PT Chandra Sakti Utama Leasing. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Debt, Equity (direct)
sector allows: MSME equipment finance, Consumer durable finance, Motorcycle finance (any drivetrain), Climate assets, Asset finance capability

[43] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[44] M-KOPA Kenya Mobility Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Kenyan subsidiary of M-KOPA Group (founded 2023) whose principal activities are the sale and financing of electric motorbikes and batteries to customers in Kenya, per FMO disclosure.
Mandate: Sale and financing of electric motorbikes and electric batteries to customers in Kenya.
geography allows: Kenya
instrument allows: Debt
sector allows: Electric two-wheelers, Electric cars and fleets, Battery swapping, MSME equipment finance, Asset finance capability

[45] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[46] PT Indomobil Finance Indonesia (IMFI). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: IMFI.
Description: Indomobil group multifinance company providing automotive financing for Indomobil Group vehicle brands including Suzuki Nissan Hino and others; OJK-supervised
Mandate: Automotive financing for Indomobil group vehicle brands; new and used vehicle credit
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Electric cars and fleets, Climate assets, Asset finance capability, MSME equipment finance

[47] Suzuki Global Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Suzuki Global Ventures is the corporate venture capital fund of Suzuki. It invests in sustainability (mobility, carbon neutrality, and agritech), healthtech, Industry 4.0, DX, and fintech companies.
geography allows: Vietnam, Japan, Pakistan, Kenya, Indonesia, Thailand, Bangladesh, Philippines
instrument allows: Fund investment (LP commitment), Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Electric mobility, Motorcycle finance (any drivetrain)
Recorded deals: 1 in Japan (Equity (direct)).

[48] BOT Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance, Asset finance capability

[49] PT Beta Inti Multifinance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Consumer durable finance, Climate assets

## TASK task_id: casestudy/oyika/rag/1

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


PROVIDER RECORDS
[0] Oyika (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Cambodia, Indonesia, Thailand
sector allows: Battery swapping, Electric two-wheelers

[1] Electrum. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Gojek-TBS EV joint venture — Indonesia's #1 electric motorcycle brand with 350+ battery swap stations. Offers in-house EV financing from Rp 45000/day. 10000+ active users.
Mandate: EV financing and battery swap network; captive finance for electric motorcycle fleet; Gojek driver programme
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: MSME equipment finance, Battery swapping, Electric two-wheelers, Electric cars and fleets

[2] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[3] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[4] Marubeni Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: 100% corporate VC subsidiary of Marubeni Corporation; established June 2019. Seeks innovative startups in cleantech, energy transition, agritech, fintech, and digital innovation that can leverage Marubeni's global platform.
Mandate: Cleantech and energy transition CVC; seeks startups that can benefit from Marubeni's global reach; portfolio themes: energy, agriculture, fintech, digital innovation; early-stage equity investments
geography allows: Global, Pakistan, Japan, Philippines, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
sector allows: Distributed and utility power, Climate-smart agriculture, Climate assets

[5] Honda Xcelerator Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Honda Xcelerator Ventures operates as a program focused on open innovation and corporate venturing within the mobility sector. The company engages in partnerships, co-development, and investments to support technology development and business model changes. Honda Xcelerator Ventures serves innovators and startups in the automotive and technology industries. Honda Xcelerator Ventures was formerly known as Honda Innovations. It was founded in 2015 and is based in Tokyo, Japan.
geography allows: Vietnam, Japan, Global, Indonesia, Thailand
instrument allows: Equity (direct)
sector allows: Climate assets, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[6] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[7] WOM Finance (PT Wahana Ottomitra Multiartha Tbk). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: PT Wahana Ottomitra Multiartha Tbk.
Description: Listed Astra group multifinance company; focuses on motorcycle financing with women-friendly products and rural outreach; OJK-supervised
Mandate: Motorcycle consumer financing; women and rural customer segment focus
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Climate assets

[8] Mandiri Tunas Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Bank Mandiri and Tunas Ridean joint venture multifinance company specialising in automotive and motorcycle financing linked to Tunas dealer network
Mandate: Automotive vehicle financing; dealer-linked financing via Tunas Ridean network
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric cars and fleets, Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[9] Washakie Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Energy transition focused equipment finance
ticket_usd allows: 200000–50000000

[10] PT Suzuki Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets

[11] K4 Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: K4 Ventures is the corporate venture capital arm of Kansai Electric Power Company. It invests in areas such as energy storage, mobility, AI, IoT, big data, and robotics.
geography allows: Japan
instrument allows: Equity (direct)
instrument excludes: Debt
sector allows: Residential rooftop solar, Electric three-wheelers, Climate assets, Electric buses, EV charging, Electric cars and fleets, Electric mobility, Solar home systems / pay-as-you-go

[12] Adira Finance (PT Adira Dinamika Multi Finance Tbk). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: Adira Finance; PT Adira Dinamika Multi Finance Tbk.
Description: Listed multifinance company subsidiary of Bank Danamon (MUFG group); Indonesia's largest motorcycle and automotive consumer financing company with nationwide branch coverage
Mandate: Consumer financing for motorcycle and automotive; multipurpose personal loans
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric cars and fleets, Climate assets, Motorcycle finance (any drivetrain), Electric two-wheelers, MSME equipment finance

[13] Vestas Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Wind OEM corporate venture
geography allows: Bangladesh, Philippines, Japan, Vietnam, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)

[14] Koru Venture Capital Pte. Ltd.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: convertible-debt, equity.
geography allows: Cambodia, Philippines, Thailand, Vietnam, Asia, Singapore, Indonesia
instrument allows: Equity (direct), Debt

[15] PT Dipo Star Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Asset finance capability

[16] Oita Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Oita Venture Capital is a venture arm of Oita Bank (TYO: 8392).
geography allows: Japan
sector allows: Climate assets

[17] PT FAZZ CAPITAL FINANCE. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Debt
sector allows: Consumer durable finance, MSME equipment finance, Climate assets

[18] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[19] Modalku (Funding Societies Indonesia). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: Funding Societies Indonesia.
Description: OJK-licensed P2P SME lending platform (Funding Societies regional network). Products: term loans; invoice financing; PO financing. Rp 9.04T disbursed; 99.2% repayment rate; 74700 borrowers.
Mandate: SME lending; invoice and PO financing; supply chain working capital; OJK regulated
geography allows: Indonesia
sector allows: Climate assets

[20] M-KOPA Kenya Mobility Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Kenyan subsidiary of M-KOPA Group (founded 2023) whose principal activities are the sale and financing of electric motorbikes and batteries to customers in Kenya, per FMO disclosure.
Mandate: Sale and financing of electric motorbikes and electric batteries to customers in Kenya.
geography allows: Kenya
instrument allows: Debt
sector allows: Electric two-wheelers, Electric cars and fleets, Battery swapping, MSME equipment finance, Asset finance capability

[21] Oto Finance (PT Oto Multiartha). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: PT Oto Multiartha.
Description: Sumitomo-backed multifinance company providing motorcycle and automotive consumer financing across Indonesia; OJK-supervised
Mandate: Motorcycle and automotive consumer financing
geography allows: Indonesia
instrument allows: Debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[22] PT Reksa Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Motorcycle finance (any drivetrain), Climate assets
tenor_years allows: –5

[23] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[24] Mitsui Leasing Capital Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Japanese Mitsui group leasing and multifinance company providing equipment and vehicle leasing in Indonesia under OJK license
Mandate: Equipment and vehicle leasing; capital goods financing under Mitsui group
geography allows: Indonesia
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets

[25] Hyundai Capital Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Climate assets

[26] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[27] Suzuki Global Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Suzuki Global Ventures is the corporate venture capital fund of Suzuki. It invests in sustainability (mobility, carbon neutrality, and agritech), healthtech, Industry 4.0, DX, and fintech companies.
geography allows: Vietnam, Japan, Pakistan, Kenya, Indonesia, Thailand, Bangladesh, Philippines
instrument allows: Fund investment (LP commitment), Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Electric mobility, Motorcycle finance (any drivetrain)
Recorded deals: 1 in Japan (Equity (direct)).

[28] Toyota Astra Financial Services (TAF). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: TAF.
Description: Joint venture multifinance company between Toyota Motor Finance and Astra International providing Toyota vehicle financing, leasing and EV financing in Indonesia
Mandate: Toyota automotive financing and leasing; EV financing products under Toyota-Astra JV
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets, Electric cars and fleets

[29] Watu Credit Uganda Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Uganda.
Description: Non-deposit-taking asset-finance lender for boda bodas/tuk tuks (ICE and EV motorcycles) and smartphones; wholly owned by Watu Holding Limited (Mauritius), 8 African operating companies. On UMRA Tier 4 list as 'WATU CREDIT UGANDA' (ND 0589, family G) - also on UMRA list. | Uganda operations: entered Uganda July 2019; 29 branches, 300+ dealer partners, 10,000+ agents, 880 employees (July 2026); Watu Simu smartphone financing passed 1 million devices (500,000 in 2025). Loan book not disclosed; Watu Uganda Country Manager Damien Gueroult. (src: https://www.independent.co.ug/watu-uganda-reaches-one-million-device-financing-milestone/) | Earlier snapshot (Dec 2022): 17 branches, 440+ staff and 52,000+ two-wheeler loans in Uganda; FMO (Nov 2024 disclosure): 140,000+ clients across Uganda, about 90% aged 20-28 and about 70% rural. (src: https://www.africaprivateequitynews.com/p/ahl-venture-part
Mandate: Pay-as-you-go MSME mobility financing for youth and rural entrepreneurs; growing e-

[30] PT Kresna Reksa Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.25–2 (for Senior debt)

[31] PT Federal International Finance (FIFGROUP). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: FIFGROUP; FIFGROUP (PT Federal International Finance); PT Federal International Finance.
Description: Astra group multifinance company with licensed subsidiaries: FIFASTRA (motorcycle leasing), SPEKTRA (consumer electronics), FINATRA (multipurpose), AMITRA (sharia), FLEET (fleet management); OJK-supervised
Mandate: Motorcycle and consumer goods leasing; fleet financing; multi-product OJK-licensed multifinance under Astra group
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate assets, Consumer durable finance, Electric cars and fleets, MSME equipment finance, Solar home systems / pay-as-you-go, Residential rooftop solar, Electric mobility, Asset finance capability, Electric two-wheelers

[32] Grab Drive-to-Own / EM Motor (fleet EV). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: fleet EV.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Electric two-wheelers, Electric cars and fleets
tenor_years allows: –6 (for Senior debt), 2–3

[33] PT Beta Inti Multifinance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Consumer durable finance, Climate assets

[34] Japan Airlines Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japan Airlines Ventures is the corporate venture capital arm of the Japan Airlines Group, focusing on global investments and partnerships with innovative startups. The company seeks to create strategic growth and value for the JAL Group through open innovation. Japan Airlines Ventures operates from two locations, Silicon Valley and Tokyo, to support business development and startup investments. It is based in Tokyo, Japan. Japan Airlines Ventures operates as a subsidiary of Japan Airlines.
geography allows: Bangladesh, Indonesia, Japan, Vietnam, Pakistan, Thailand, Philippines
sector allows: Climate assets

[35] PT Indomobil Finance Indonesia (IMFI). Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Also known as: IMFI.
Description: Indomobil group multifinance company providing automotive financing for Indomobil Group vehicle brands including Suzuki Nissan Hino and others; OJK-supervised
Mandate: Automotive financing for Indomobil group vehicle brands; new and used vehicle credit
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Electric cars and fleets, Climate assets, Asset finance capability, MSME equipment finance

[36] Swap & Go (PTT). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: PTT.
geography allows: Thailand
sector allows: Electric two-wheelers, Battery swapping

[37] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[38] Ride on Astart. Type: Asset Manager / Fund. Home market: Japan.
Description: Ride on Astart is a fund co-established by Ride on Express and aStart as part of Ride on Express's CVC (Corporate Venture Capital) program.
geography allows: Japan
sector allows: Climate assets

[39] Obunsha Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Obunsha Ventures is a venture capital firm with a high-level focus on strategic investments in the education sector. The company leverages its expertise in education and vast learning content to not only provide capital but also to foster growth and innovation in educational companies. Obunsha Ventures primarily invests in companies that develop learning platforms and educational content. It was founded in 2018 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[40] Brighter Life Kenya 1 Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Kenya.
Description: Off-balance-sheet Kenyan financing vehicle (BLK1) that acquires pay-as-you-go solar home system receivables from d.light Limited (d.light Kenya); structured in 2020 as the first of a series of vehicles; expanded Jan 2021 to up to ~USD 127m (KES equivalent) of receivables over a two-year commitment period.
currency allows: US dollar, Local currency
geography allows: Kenya
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Consumer durable finance

[41] PT Fuji Finance Indonesia Tbk. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, MSME equipment finance, Motorcycle finance (any drivetrain), Consumer durable finance, Asset finance capability

[42] ENEOS Innovation Partners. Type: Asset Manager / Fund. Home market: Japan.
Description: ENEOS Innovation Partners is the corporate venture capital arm of ENEOS Holdings.
geography allows: Japan
instrument allows: Equity (direct)
sector allows: Climate assets, Battery swapping, Electric mobility, Electric cars and fleets
Recorded deals: 1 in Japan (Equity (direct)).

[43] Japan International Cooperation Agency (JICA). Type: Bilateral Development Finance Institution. Home market: Japan.
Also known as: JICA; JICA (Japan International Cooperation Agency); Japan International Cooperation Agency.
Description: Japan's government development cooperation agency providing ODA loans, grants, and technical cooperation globally. Operates Private Sector Investment Finance (PSIF) through vehicles including the TADAC trust fund to co-invest alongside private sector in developing countries for inclusive growth and sustainable development.
Mandate: Co-finances private sector projects in developing countries through Private Sector Investment Finance (PSIF); TADAC trust fund vehicle invests in financial inclusion and clean energy; sustainability-linked loans (e.g. Northeast Brazil clean power distribution); distributed solar and energy access as part of SDG-aligned mandate; SE Asia operations cover Indonesia, Philippines, Thailand, Vietnam among others
exclusion excludes: Does not finance pre-investment capacity building activities
geography allows: Japan, Thailand, Vie

[44] PT Kredivo Finance Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: Consumer durable finance, Climate assets, Electric two-wheelers, Motorcycle finance (any drivetrain), MSME equipment finance
tenor_years allows: –3 (for Debt)

[45] Asia Air Survey Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Asia Air Survey Venture Capital is the venture capital arm of Asia Air Survey. It was founded in 2024 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[46] PT Tez Capital and Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Consumer durable finance

[47] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[48] PT Chandra Sakti Utama Leasing. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
geography allows: Indonesia
instrument allows: Debt, Equity (direct)
sector allows: MSME equipment finance, Consumer durable finance, Motorcycle finance (any drivetrain), Climate assets, Asset finance capability

[49] PT Modalku Finansial Indonesia. Type: Non-Bank Financial Institution (NBFI). Home market: Indonesia.
Description: Multifinance company (perusahaan pembiayaan) — consumer/vehicle/equipment financing, licensed by OJK. OJK lembaga pembiayaan directory, April 2026.
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance
tenor_years allows: –10

## TASK task_id: casestudy/solshare/rag/0

### USER
Capital-stack slot: Equity (direct). Size: about USD 3.5 million. Currency: US dollar. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

Deal brief:
SOLshare is a Bangladesh-based green utility and technology company (Dhaka operating entity, Singapore parent) working at the nexus of energy and transport. It has two lines: (1) SOLmobility, leasing IoT-enabled lithium (LFP) batteries on pay-as-you-go terms to Bangladesh's electric three-wheeler (rickshaw) drivers and charging garages, with a planned virtual power plant (V2G) layer; and (2) SOLroof, commercial and industrial rooftop solar under OPEX (25-year PPA) or CAPEX models. Reported progress: 25+ MWp solar installed, 55 charging-garage partners, 99.7% portfolio collection rate, a live VPP pilot. A utility MoU and expression of interest cover a 17.8 kWp solar-plus-battery V2G pilot garage in Dhaka, scaling to 10 and then 100+ sites; SOLshare states it finances the pilot at no cost to the utility.

Raise 1 (corporate, pitch deck): USD 3.5M of equity for 20% (USD 17.5M pre-money), 70% for battery procurement and SPV capitalisation. Tenor not applicable; facility currency USD.

Raise 2 (asset financing, financial model): a new SPV ("E3") would own the batteries for a first deployment of 1,000 batteries, requiring about USD 1.22M (USD 1.11M batteries plus about USD 0.11M infrastructure). The model repays the financier from lease collections over 8 quarterly payments (about 2 years): modelled as amortising debt at 11.2% (project IRR 11.9%) or a bullet at 6.2%. Revenue is in BDT, hardware costs in USD, with a BDT/USD assumption of 122.78. The instrument is not formally fixed; debt-like and equity-like structures are shown. Longer-term plan: 1 million batteries and 250 MWp solar by 2030; no total capital requirement stated. Guarantees, mezzanine and grants for this raise: not stated.


PROVIDER RECORDS
[0] ME SOLshare. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: ME SOLshare Ltd; ME SOLshare Ltd. (Bangladesh + Singapore HQ); SOLshare (ME SOLshare Ltd).
Description: Peer-to-peer solar energy trading platform in Bangladesh; connects rural solar home system owners via smart microgrids; IFC advisory reference for Bangladesh solar sector. | [from TARA-00132] Climate-tech company providing peer-to-peer solar microgrid and distributed solar PV/storage solutions; pioneered world-first ICT-enabled P2P electricity trading network in rural Bangladesh; joint venture with MicroEnergy International GmbH
Mandate: P2P solar energy trading; rural microgrid energy access | [from TARA-00132] IDCOL financing partner; SOLgrid peer-to-peer solar technology for households with and without SHS; NGO UBOMUS as implementation partner
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Solar home systems / pay-as-you-go, Mini-grids, Electric three-wheelers, Battery swapping, Residential rooftop solar, EV charging, Commercial an

[1] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar irrigation / productive use, Commercial and industrial solar, Climate-smart agriculture, Utility-scale renewables, MSME equipment finance, Energy efficiency, Climate assets, Solar home systems / pay-as-you-go, Distributed and utility power, Residential rooftop solar
tenor_years only: 3–

[2] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[3] Zorays Solar Pakistan. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC firm; pioneer in net metering; offers solar financing via JS Bank at SBP scheme rate (6%, up to 60 installments); primary partner bank: JS Bank
Mandate: Net metering solar for residential and commercial; 6% markup, up to 60 months installments via JS Bank; JS Bank requires collateral (up to PKR 2.5M residential, PKR 10M commercial)
exclusion excludes: No battery or hybrid system financing via the JS Bank channel, Financing does not cover battery costs; systems are net-metered only
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Residential rooftop solar, Commercial and industrial solar
tenor_years allows: –5 (for Senior debt)

[4] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[5] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[6] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[7] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[8] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[9] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[10] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[11] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[12] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[13] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[14] Nizam Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan solar EPC developer and 25% equity partner in 150MW Sukkur solar project; offers commercial solar with multiple bank financing partners (JS Bank, Meezan, Faysal, Alfalah)
Mandate: Solar EPC + financing facilitation for commercial and SME customers; bank-partnered installment programs; utility-scale project equity
geography allows: Pakistan
instrument allows: Equity (direct), Debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar, Mini-grids, MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage

[15] Mitsubishi Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's largest and most diversified sogo shosha (trading house); deploys equity and structured capital across energy transition including solar power development SE Asia grid infrastructure and distributed energy; has an established energy transition investment arm.
Mandate: Energy transition investment mandate; solar and wind power development across Asia; SE Asia distributed energy and infrastructure; EV value chain investments; Mitsubishi Innovation Center for open innovation
exclusion excludes: Will not develop any new coal-fired power generation projects in general
geography allows: Asia, Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Commercial and industrial solar, Battery swapping, Electric mobility, Utility-scale renewables
Recorded deals: 3 in Japan (Equity (direct)); 1 in Philippines (Equity (direct)); 1 in Thailand (Equity (direct)).

[16] Startup Bangladesh Limited (govt-backed VC). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: govt-backed VC.
geography allows: Bangladesh
instrument allows: Equity (direct), Fund investment (LP commitment), Grant / technical assistance
sector allows: Electric cars and fleets, Distributed and utility power, Climate-smart agriculture
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Bangladesh (Grant / technical assistance).

[17] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[18] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[19] JS Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistan's first GCF-accredited financial institution; implemented GCF-backed Pakistan Distributed Solar Project (SAP024, $54M); offers 'JS Smart Roshni' solar SME product
Mandate: Distributed solar PV for households, SMEs, agribusinesses across Pakistan; concessional financing via SBP scheme; GCF guarantee enables non-performing loan coverage
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Guarantee / credit enhancement, Debt
sector allows: Climate assets, Electric two-wheelers, Climate-smart agriculture, Solar home systems / pay-as-you-go, Residential rooftop solar, Commercial and industrial solar, MSME equipment finance, Motorcycle finance (any drivetrain), Solar irrigation / productive use
tenor_years allows: 1–3 (for Senior debt)

[20] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Commercial and industrial solar, MSME equipment finance, Climate-smart agriculture, Solar home systems / pay-as-you-go, Mini-grids, Solar irrigation / productive use, Consumer durable finance
tenor_years allows: 1–3 (for Senior debt)

[21] Reon Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan's largest solar EPC company (500MW+ installed); offers PPA and Energy-as-a-Service models for commercial/industrial customers
Mandate: Long-term PPA (10-15 years) for C&I solar; BESS integration; telecom tower energy; industrial sector (textile exporters seeking tariffs below PKR 15/unit)
geography allows: Bangladesh, Pakistan
sector allows: Commercial and industrial solar, Behind-the-meter storage, Mini-grids, EV charging
tenor_years allows: 10–15

[22] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[23] Beximco Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Bangladesh's largest private sector conglomerate; issued Bangladesh's first-ever private sector Green Sukuk Al Istisna'a (BDT 30 billion) in 2021 to finance two solar power plants (200 MW Teesta Solar and Korotoa Solar) and textile expansion
Mandate: Issued BDT 30B Green Sukuk Al Istisna'a (2021); 50% privately placed; 25% to shareholders; 25% public IPO; 9% base return; 5-year tenure; conversion rights to equity; proceeds for Teesta Solar (200MW) and Korotoa Solar power plants plus textile machinery
geography allows: Bangladesh
sector allows: Utility-scale renewables, Climate assets

[24] Lendable Asset Management LLC. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Philippines, Uganda, India, South Asia, Africa, Vietnam, Indonesia, Bangladesh
instrument allows: Debt
sector allows: Electric cars and fleets, Clean cooking, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go, MSME equipment finance, Electric three-wheelers, Commercial and industrial solar, Consumer durable finance, Electric two-wheelers

[25] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Japan, Indonesia, Philippines, Thailand, Vietnam
instrument allows: Equity (direct)
sector allows: Electric mobility

[26] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[27] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement), Local currency, Local currency (for Guarantee / credit enhancement), Hard currency
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: Vietnam, Indonesia, Pakistan, Philippines, Bangladesh, Africa, South Asia, ASEAN
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Subordinated / mezzanine debt, Guarantee / credit enhancement, works through standalone onshore guarantee companies it invests in and sits on the boards of, Insurance / reinsurance, Debt
sector allows: Climate-smart agriculture, broad infrastructure, Electri

[28] Mitsubishi HC Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi HC Capital operates as a financial services company. It focuses on leasing, asset management and other financial solutions. The company offers services including leasing, environmental services, real estate services, asset management, private finance initiative (PFI) projects, overseas expansion support, and intermediary distribution business. It was founded in 1971 and is based in Tokyo, Japan.
geography allows: Thailand, Japan, Pakistan, Vietnam, Bangladesh, Indonesia, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Asset finance capability, Electric cars and fleets, Energy efficiency, Commercial and industrial solar, Climate assets, EV charging, Green buildings, MSME equipment finance, Motorcycle finance (any drivetrain), Behind-the-meter storage

[29] Panasonic Holdings Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's diversified electronics and energy conglomerate; major global manufacturer of solar panels and lithium-ion batteries (including Tesla partnership); EV battery supply chain through Panasonic Energy; Panasonic Homes (ZEH/solar homes).
Mandate: Solar panel manufacturing; EV battery production (Panasonic Energy); ZEH smart home energy systems (Panasonic Homes); energy storage systems; strategic investment in energy transition hardware ecosystem
geography allows: Global, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan
instrument allows: Equity (direct)
sector allows: Climate assets

[30] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[31] PT. Solar Kita Teknologi. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Indonesian residential and commercial solar panel system provider offering on-grid, hybrid and off-grid solutions with real-time monitoring via mobile app. 5025 MWh total production.
Mandate: Residential solar installation and financing; B2C and B2B solar PV systems
geography allows: Indonesia
instrument allows: Debt
sector allows: Commercial and industrial solar, Distributed and utility power, Residential rooftop solar
tenor_years allows: 0.25–3, 1–5

[32] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[33] Meezan Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistan's largest Islamic bank offering Shariah-compliant solar panel financing under SBP Renewable Energy Scheme
Mandate: Shariah-compliant solar financing for residential and SME customers; system 1kW-1MW; tenure up to 5 years; 6% p.a. markup under SBP scheme
currency allows: Pakistan local currency (PKR)
exclusion excludes: Does not finance batteries under Meezan Solar
geography allows: Pakistan
instrument allows: Senior debt, Debt
sector allows: Climate-smart agriculture, Residential rooftop solar, Motorcycle finance (any drivetrain), Commercial and industrial solar, Solar home systems / pay-as-you-go, Electric two-wheelers, Consumer durable finance, Climate assets
tenor_years allows: 1–5

[34] K4 Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: K4 Ventures is the corporate venture capital arm of Kansai Electric Power Company. It invests in areas such as energy storage, mobility, AI, IoT, big data, and robotics.
geography allows: Japan
instrument allows: Equity (direct)
instrument excludes: Debt
sector allows: Residential rooftop solar, Electric three-wheelers, Climate assets, Electric buses, EV charging, Electric cars and fleets, Electric mobility, Solar home systems / pay-as-you-go

[35] Faysal Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistani Islamic bank offering 'Faysal Islami Solar Ease' under Diminishing Musharakah; also co-financed Scatec/Nizam Energy 150MW Sukkur solar project
Mandate: Retail: 4KW-50KW solar, PKR 100K-10M, KIBOR+3%, Diminishing Musharakah, cities Karachi/Lahore/Islamabad/Rawalpindi. Utility: PKR-denominated project finance co-lender alongside FMO.
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Debt
sector allows: Electric two-wheelers, Commercial and industrial solar, Behind-the-meter storage, Solar home systems / pay-as-you-go, MSME equipment finance, Motorcycle finance (any drivetrain), Residential rooftop solar, Consumer durable finance, Utility-scale renewables, Distributed and utility power, Climate ass
tenor_years allows: 1–7 (for Debt)

[36] Premier Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC and developer; listed as authorized channel for SBP solar financing (PKR 500K-10M); solar financing page references SBP scheme
Mandate: PKR 500K-10M solar financing facilitation under SBP scheme
geography allows: Pakistan

[37] Sumitomo Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: One of Japan's five major trading houses (sogo shosha); issued green bonds in 2025; major renewable energy developer in SE Asia including power projects in Philippines Indonesia Thailand Vietnam.
Mandate: Issues green bonds for renewable energy and sustainability projects; develops solar and wind power projects across SE Asia; energy transition mandate as sogo shosha
exclusion excludes: No further investment in thermal coal mine development projects, No new coal-fired power generation business (IPP or EPC)
geography allows: Japan, Singapore, Africa, Global, Asia, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Commercial and industrial solar, Energy efficiency, Solar home systems / pay-as-you-go, Mini-grids, Green buildings
Recorded deals: 1 in Japan (Equity (direct)); 1 in Vietnam (Equity (direct)).

[38] Scatec Solar Bangladesh B.V.. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Bangladesh
sector allows: Utility-scale renewables

[39] Mitsubishi HC Capital Trust Corporation. Type: Non-Bank Financial Institution (NBFI). Home market: Japan.
Description: Trust and equipment leasing arm of Mitsubishi HC Capital; serves as trustee in solar project green bond structures (trust ABS/ABL); GX Assessment Lease program for renewable energy assets.
Mandate: Trustee and structured finance for solar project green bonds; GX Assessment Lease program (leasing renewable energy assets to corporate clients); confirmed green bond issuer in Ministry of Environment portal
geography allows: Japan, Global
instrument allows: Senior debt
sector allows: Utility-scale renewables

[40] Meridian Energy (pvt.) LTD.. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Also known as: pvt..
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Pakistan
sector allows: Utility-scale renewables

[41] Segue Sustainable Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Principal investment firm providing development capital for renewable energy projects and enabling infrastructure.
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[42] MIRA Power Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: DFI client: 3 transaction(s) with BII, FMO, IFC (2015–2015); sectors: Energy.
geography allows: Pakistan
sector allows: Utility-scale renewables

[43] Renewable Energy Performance Platform 2 (REPP 2.0). Type: Apex / Wholesale Fund. Home market: global.
Also known as: REPP; REPP 2; REPP 2.0.
Description: Blended-finance platform approved by the Green Climate Fund in October 2023 (FP222) with USD 50m of GCF financing and USD 200m co-financing (USD 250m total), implemented by accredited entity Camco Management Limited and under implementation, estimated completion December 2044.
Mandate: Blended finance for small-scale renewable energy in nine sub-Saharan countries: Cameroon, DR Congo, Lesotho, Madagascar, Malawi, Niger, Nigeria, Sierra Leone, Zambia.
geography allows: Kenya

[44] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Thailand, Philippines, Bangladesh, Pakistan, Indonesia, Cambodia
instrument allows: Grant / technical assistance, Equity (direct), Debt
sector allows: Behind-the-meter storage, Commercial and industrial solar, EV charging, Clean cooking, Electric cars and fleets, Climate-smart agriculture, Climate assets

[45] SBEnergy Corp. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: SoftBank Group's renewable energy subsidiary; Japan's leading private solar and wind developer; develops and operates large-scale solar farms across Japan and SE Asia; captive financing arm for SoftBank Group's energy transition investments.
Mandate: Japan's largest private solar developer (part of SoftBank Vision Fund ecosystem); develops utility-scale solar and wind in Japan; SE Asia energy transition ambitions; captive project finance for SoftBank Group renewable portfolio
geography allows: Indonesia, Thailand, Vietnam, Asia, Japan, Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables

[46] Global Sustainable Future. Type: Asset Manager / Fund. Home market: global.
Description: Focus on energy and mobility investments
geography allows: Thailand, Japan, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Distributed and utility power
ticket_usd allows: 50000–100000

[47] Burj Capital. Type: Asset Manager / Fund. Home market: Pakistan.
Description: Clean-energy investment and asset-management firm active in Pakistan distributed/C&I solar; participant in the first Clean Energy Finance Roundtable (Siem Reap, June 2025); working with Renewables First and Hyfin on Pakistan's first distributed-solar securitization facility.
geography allows: Pakistan
sector allows: Residential rooftop solar, Commercial and industrial solar, Electric two-wheelers, Utility-scale renewables

[48] Electrum. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Gojek-TBS EV joint venture — Indonesia's #1 electric motorcycle brand with 350+ battery swap stations. Offers in-house EV financing from Rp 45000/day. 10000+ active users.
Mandate: EV financing and battery swap network; captive finance for electric motorcycle fleet; Gojek driver programme
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: MSME equipment finance, Battery swapping, Electric two-wheelers, Electric cars and fleets

[49] Ingka Investment - Renewables. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Renewable energy infrastructure investor
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines, India
instrument allows: Equity (direct)
sector allows: Electric mobility, Utility-scale renewables, Distributed and utility power, Climate-smart agriculture
