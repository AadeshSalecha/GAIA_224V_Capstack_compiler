# Batch hr0: 5 tasks from stage heldout_rag

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: heldout_rag/138

### USER
Capital-stack slot: Debt. Country of the project: Philippines.

PROVIDER RECORDS
[0] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric two-wheelers, Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Distributed and utility power, Behind-the-meter storage

[1] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[2] Republic of the Philippines (Bureau of the Treasury). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: Bureau of the Treasury.
Description: National government issuer of sovereign Sustainability Bonds under its 2021 Sustainable Finance Framework, financing/refinancing Eligible Green and Social Expenditures; publishes annual Sustainability Bond Allocation and Impact Report.
exclusion excludes: Does not finance fossil-fuel expenditures
geography allows: Philippines
instrument allows: Senior debt
sector allows: Distributed and utility power, Utility-scale renewables

[3] Home Credit Philippines. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric two-wheelers, Climate assets, Electric three-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance
tenor_years allows: 0.25–1

[4] Narra Venture Capital. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: Philippines

[5] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[6] JPMorgan Chase Bank, Manila. Type: Commercial Bank (International). Home market: Philippines.
geography allows: Philippines, Pakistan, Vietnam, Indonesia, Bangladesh, Japan, Thailand
instrument allows: Senior debt
sector allows: Climate assets

[7] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[8] HSBC Philippines. Type: Commercial Bank (International). Home market: Philippines.
geography allows: Vietnam, Japan, Thailand, Bangladesh, Philippines, Pakistan, Indonesia
instrument allows: Senior debt
sector allows: Energy efficiency, Green buildings, Climate assets, Electric mobility, Utility-scale renewables

[9] DBP Green Financing Program (Philippines). Type: Multilateral Development Bank (MDB). Home market: Philippines.
Also known as: Philippines.
Description: Development Bank of the Philippines green lines
geography allows: Philippines
instrument allows: Senior debt
sector allows: Energy efficiency, Utility-scale renewables, Climate-smart agriculture, MSME equipment finance

[10] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[11] Global Dominion Financing Inc.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain), MSME equipment finance, Asset finance capability

[12] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[13] Security Bank Corporation. Type: Commercial Bank (Private Domestic). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Commercial and industrial solar, Utility-scale renewables, Electric cars and fleets, Green buildings, Motorcycle finance (any drivetrain), Residential rooftop solar, MSME equipment finance, Solar home systems / pay-as-you-go, Climate assets
tenor_years allows: 1–5 (for Senior debt)

[14] CARD Bank / CARD MRI. Type: Microfinance Institution (MFI). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Climate-smart agriculture, MSME equipment finance, Solar home systems / pay-as-you-go, Residential rooftop solar

[15] JG Summit Holdings. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain)

[16] Toyota Financial Services Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt, Insurance / reinsurance
sector allows: Electric cars and fleets, MSME equipment finance, Motorcycle finance (any drivetrain), Asset finance capability

[17] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[18] Lendable. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Emerging markets debt provider
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Global, Vietnam, Emerging markets, Thailand
instrument allows: Debt, Subordinated / mezzanine debt

[19] Dumaguete City Development Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate-smart agriculture, MSME equipment finance, Asset finance capability, Climate assets

[20] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Vietnam, East Africa, Africa, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Japan, Global
instrument allows: Debt, Grant / technical assistance, Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[21] Top Bank Philippines, Inc. (A Rural Bank). Type: Rural / Community Bank. Home market: Philippines.
Also known as: A Rural Bank.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance

[22] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[23] BDO Unibank Inc.. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: Largest Philippine bank by assets; has issued five peso-denominated ASEAN Sustainability Bond tranches since January 2022, most recently a PHP 100 billion issuance listed on PDEx in January 2026, totaling over PHP 286.7 billion in prior sustainability bonds plus the new tranche.
currency allows: Philippines local currency (PHP)
exclusion excludes: Forced labour and child labour, Illegal logging, mining and fishing activities, Production of palm oil, Freight transportation where fossil fuel freight is more than 25% of tonnage
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric cars and fleets, Distributed and utility power, MSME equipment finance, Utility-scale renewables, Residential rooftop solar, Green buildings, Motorcycle finance (any drivetrain), EV charging, Energy efficiency, Electric mobility

[24] Asialink Finance Corporation. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
currency allows: Local currency
geography allows: Philippines
sector allows: Climate assets, Electric cars and fleets, MSME equipment finance, Motorcycle finance (any drivetrain)
tenor_years allows: –5

[25] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[26] Global Social Impact Investments. Type: Asset Manager / Fund. Home market: Philippines.
Description: AVPN member (impact-fund); active in: Philippines, Thailand, Vietnam. Financing: debt, equity.
geography allows: Africa, Uganda, Vietnam, Thailand, Philippines
instrument allows: Senior debt, Debt, Equity (direct)
sector allows: Climate-smart agriculture, Electric cars and fleets

[27] Philippine Savings Bank. Type: Rural / Community Bank. Home market: Philippines.
Also known as: Philippine Savings Bank (PSBank).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric cars and fleets, Climate assets

[28] Rizal Commercial Banking Corporation (RCBC). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: RCBC.
Description: Universal bank; issued ASEAN's first peso-denominated green bond and has continued a series of ASEAN Sustainability Bonds, most recently raising a record PHP 20.5 billion Series G bond listed on PDEx in April 2026 (9th peso bond tap since 2019, aggregate PHP 119.5 billion).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables, Electric cars and fleets, Residential rooftop solar, Motorcycle finance (any drivetrain), Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go

[29] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[30] Barclays. Type: Commercial Bank (International). Home market: global.
Description: UK bank; climate finance & advisory
geography allows: Philippines, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Japan
instrument allows: Debt

[31] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[32] Australia and New Zealand Banking Group Limited. Type: Commercial Bank (Private Domestic). Home market: Philippines.
currency allows: Local currency, Hard currency
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets

[33] Radiowealth Finance Company. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Consumer durable finance, Asset finance capability

[34] Ayala Land Inc.. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: Leading Philippine real estate developer; issued multiple tranches of ASEAN Sustainability-Linked Bonds on PDEx (P8bn in Jan 2025, P15bn Series C/D in Oct 2025) plus a P20.5bn Sustainability-Linked Financing Program in 2024 (incl. IFC loan), targeting GHG emissions reduction and EDGE Zero Carbon certification.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Green buildings

[35] Cebuana Lhuillier Rural Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance
tenor_years allows: 0.25–1

[36] Avenue Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global investment firm specializing in opportunistic credit and distressed debt. >$1B credit fund
geography allows: Pakistan, Indonesia, Bangladesh, Thailand, Vietnam, Philippines, Global, Japan
instrument allows: Subordinated / mezzanine debt

[37] Metropolitan Bank & Trust Company (Metrobank). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: Metrobank; Metropolitan Bank and Trust Company.
Description: Universal bank; listed PHP 35 billion Series F ASEAN Sustainability Bonds on PDEx in April 2026 (its largest peso bond issuance to date); proceeds fund eligible green and social assets under Metrobank's Sustainable Finance Framework.
currency allows: Philippines local currency (PHP) (for Senior debt)
exclusion excludes: No proceeds to fossil-fuel power generation or transmission, or to activities supporting expansion of fossil fuel-based technologies
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Utility-scale renewables, Distributed and utility power, Climate-smart agriculture, Green buildings, Electric mobility, EV charging, Asset finance capability

[38] InfraCo Asia. Type: Bilateral Development Finance Institution. Home market: Pakistan.
Description: PIDG's project development solution operating across 12 Asian countries including Pakistan; supports early-stage infrastructure projects; shareholder in InfraZamin Pakistan
Mandate: Early-stage infrastructure project development in 12 Asian countries; PIDG member; active in Pakistan as shareholder of InfraZamin Pakistan
geography allows: Pakistan, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, Africa, South Asia, ASEAN, Asia
instrument allows: Senior debt, Equity (direct), Grant / technical assistance
sector allows: Behind-the-meter storage, Distributed and utility power, Solar irrigation / productive use, Clean cooking, Solar home systems / pay-as-you-go, Electric mobility, Mini-grids, Utility-scale renewables
ticket_usd allows: 5000000–25000000 (for Equity (direct))
Recorded deals: 1 in Pakistan (instrument unknown).

[39] PLDT Capital. Type: Asset Manager / Fund. Home market: Philippines.
Description: PLDT Capital, the investment arm of Philippine Long Distance Telephone Company (PLDT), is targeting investments in mobile engagement platforms, content, e-commerce and digital services.
geography allows: Philippines

[40] Skip Capital. Type: Family Office. Home market: global.
Description: Climate tech focused family office
geography allows: Indonesia, Philippines, Bangladesh, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt, Equity (direct)

[41] CARD SME Bank, Inc.. Type: State-Owned / Policy Bank. Home market: Philippines.
Description: Philippine bank (part of CARD MRI group) serving clients graduating from microfinance into small-business operations, addressing SME lending gaps.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance
tenor_years only: –0.49 (for Senior debt)

[42] Mark1 Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Project finance specialist | Developer-as-a-Service for capital intensive, first of a kind industrial climate technologies.
geography allows: Pakistan, Thailand, Philippines, Bangladesh, Global, Indonesia, Japan, Vietnam
instrument allows: Senior debt

[43] National Electrification Administration (NEA). Type: Rural / Community Bank. Home market: Philippines.
Also known as: NEA.
currency allows: Philippines local currency (PHP) (for Senior debt)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Mini-grids, Climate assets, Distributed and utility power, Solar home systems / pay-as-you-go

[44] Aboitiz Equity Ventures / AboitizPower. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
sector allows: Utility-scale renewables, Asset finance capability, Commercial and industrial solar, Residential rooftop solar, Battery swapping, Solar home systems / pay-as-you-go, Electric two-wheelers
tenor_years allows: –5

[45] Vestas Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Wind OEM corporate venture
geography allows: Philippines, Vietnam, Indonesia, Pakistan, Thailand, Japan, Bangladesh
instrument allows: Equity (direct)

[46] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[47] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, ASEAN, South Asia, Pakistan, Asia, Philippines, Bangladesh, Vietnam, Thailand, Japan
instrument allows: Equity (direct), Grant / technical assistance
sector allows: Climate-smart agriculture, Behind-the-meter storage, Energy efficiency, Electric two-wheelers, Electric cars and fleets, Clean cooking, Battery swapping, Electric three-wheelers, Distributed and utility power, Electric mobility
ticket_usd allows: –4000000

[48] Union Bank of the Philippines. Type: Commercial Bank (Private Domestic). Home market: Philippines.
Also known as: Union Bank of the Philippines (UnionBank).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets
tenor_years allows: –5 (for Senior debt)

[49] Philippine Veterans Bank. Type: Commercial Bank (Private Domestic). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Climate assets, Asset finance capability

## TASK task_id: heldout_rag/433

### USER
Capital-stack slot: Senior debt. Size: about USD 34.4 million. Country of the project: Vietnam.

PROVIDER RECORDS
[0] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[1] Home Credit Vietnam. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets, Electric two-wheelers
tenor_years allows: 0.5–3 (for Senior debt)

[2] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[3] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[4] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[5] Techcombank (Vietnam Technological and Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Techcombank; Vietnam Technological and Commercial JSB.
Description: Listed JSCB; Vietnam's leading private bank by profit; digital banking leader; significant Masan Group relationship; charter capital VND 35,225B; HQ No. 191 Ba Trieu Hai Ba Trung Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Electric cars and fleets, Motorcycle finance (any drivetrain), MSME equipment finance, Utility-scale renewables, Electric mobility
tenor_years allows: –8 (for Senior debt)

[6] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[7] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[8] MB Bank (Military Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: MB Bank (Military Bank); Military Commercial JSB.
Description: Listed JSCB; military-linked; growing fintech and insurance subsidiary ecosystem; IFC Alliance for Green Commercial Banks member; charter capital VND 52,140.0B; HQ No. 18 Le Van Luong Cau Giay Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, MSME equipment finance, Climate assets, Electric cars and fleets, Residential rooftop solar, Electric two-wheelers
tenor_years allows: –8 (for Senior debt)

[9] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[10] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[11] F88. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[12] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[13] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[14] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[15] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

[16] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[17] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[18] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[19] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[20] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[21] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[22] M7-MFI (M7 Microfinance Institution). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: M7 Microfinance Institution.
geography allows: Vietnam
instrument allows: Senior debt
tenor_years allows: 0.5–2 (for Senior debt)

[23] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[24] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[25] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[26] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[27] I Squared Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global infrastructure investment firm managing $40B+ in assets across diverse sectors.
geography allows: Global, Philippines, Indonesia, Thailand, Bangladesh, Pakistan, Japan, Vietnam
instrument allows: Senior debt
ticket_usd allows: 5000000–15000000

[28] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[29] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[30] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[31] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[32] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[33] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[34] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[35] Top Corner Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt

[36] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[37] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[38] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[39] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[40] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[41] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[42] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[43] VPBank (Vietnam Prosperity Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Commercial JSB.
Description: Major listed JSCB; ranked among Vietnam's top 5 private banks by assets; strong SME and retail loan book; multiple DFI credit lines; charter capital VND 79,339.0B; HQ No. 89 Lang Ha Dong Da Hanoi
Mandate: Green/SME finance mandate under DFI credit lines; renewable energy; energy efficiency; women-owned SME
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Residential rooftop solar, Electric cars and fleets, Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go, Energy efficiency, Distributed and utility power

[44] Foresight Group. Type: Asset Manager / Fund. Home market: global.
Description: Sustainability-focused investment manager
geography allows: Bangladesh, Vietnam
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 1000000–5000000

[45] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[46] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[47] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[48] 8090. Type: Asset Manager / Fund. Home market: global.
Description: Teams up with consultants and hard tech investors to connect startups with debt providers
instrument allows: Subordinated / mezzanine debt

[49] CEP (Capital Aid for Employment of the Poor Microfinance Institution Limited). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: Capital Aid for Employment of the Poor Microfinance Institution Limited.
Description: SBV formally licensed MFI (License 1234/GP-HCM Oct 28 2016); based in HCMC; serves urban and peri-urban poor; one of Vietnam's largest MFIs by borrower count; charter capital VND 907.9B; HQ No. 14C Cach Mang Thang Tam District 1 HCMC
Mandate: Micro-enterprise credit; employment support; savings for urban poor households; group lending
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Electric cars and fleets, MSME equipment finance

## TASK task_id: heldout_rag/1024

### USER
Capital-stack slot: Senior debt. Size: about USD 11.4 million. Country of the project: Vietnam.

PROVIDER RECORDS
[0] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[1] Home Credit Vietnam. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets, Electric two-wheelers
tenor_years allows: 0.5–3 (for Senior debt)

[2] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[3] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[4] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[5] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[6] Techcombank (Vietnam Technological and Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Techcombank; Vietnam Technological and Commercial JSB.
Description: Listed JSCB; Vietnam's leading private bank by profit; digital banking leader; significant Masan Group relationship; charter capital VND 35,225B; HQ No. 191 Ba Trieu Hai Ba Trung Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Electric cars and fleets, Motorcycle finance (any drivetrain), MSME equipment finance, Utility-scale renewables, Electric mobility
tenor_years allows: –8 (for Senior debt)

[7] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[8] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[9] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[10] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[11] MB Bank (Military Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: MB Bank (Military Bank); Military Commercial JSB.
Description: Listed JSCB; military-linked; growing fintech and insurance subsidiary ecosystem; IFC Alliance for Green Commercial Banks member; charter capital VND 52,140.0B; HQ No. 18 Le Van Luong Cau Giay Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, MSME equipment finance, Climate assets, Electric cars and fleets, Residential rooftop solar, Electric two-wheelers
tenor_years allows: –8 (for Senior debt)

[12] F88. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[13] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[14] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[15] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

[16] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[17] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[18] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[19] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[20] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[21] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[22] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[23] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[24] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[25] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[26] M7-MFI (M7 Microfinance Institution). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: M7 Microfinance Institution.
geography allows: Vietnam
instrument allows: Senior debt
tenor_years allows: 0.5–2 (for Senior debt)

[27] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[28] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[29] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[30] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[31] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[32] Overlap Holdings. Type: Asset Manager / Fund. Home market: global.
Description: Connects startups with credit options and works with a broker-dealer on the debt side. Works with Apollo (takes 1% when brokering credit)
instrument allows: Senior debt
ticket_usd allows: –500000

[33] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[34] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[35] Top Corner Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt

[36] I Squared Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global infrastructure investment firm managing $40B+ in assets across diverse sectors.
geography allows: Global, Philippines, Indonesia, Thailand, Bangladesh, Pakistan, Japan, Vietnam
instrument allows: Senior debt
ticket_usd allows: 5000000–15000000

[37] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[38] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[39] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[40] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[41] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[42] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[43] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[44] 8090. Type: Asset Manager / Fund. Home market: global.
Description: Teams up with consultants and hard tech investors to connect startups with debt providers
instrument allows: Subordinated / mezzanine debt

[45] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[46] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[47] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[48] Schmidt Futures. Type: Foundation / Philanthropy. Home market: global.
Description: Climate focused foundation
geography allows: Vietnam, Indonesia
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[49] VPBank (Vietnam Prosperity Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Commercial JSB.
Description: Major listed JSCB; ranked among Vietnam's top 5 private banks by assets; strong SME and retail loan book; multiple DFI credit lines; charter capital VND 79,339.0B; HQ No. 89 Lang Ha Dong Da Hanoi
Mandate: Green/SME finance mandate under DFI credit lines; renewable energy; energy efficiency; women-owned SME
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Residential rooftop solar, Electric cars and fleets, Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go, Energy efficiency, Distributed and utility power

## TASK task_id: heldout_rag/245

### USER
Capital-stack slot: Equity (direct). Country of the project: Vietnam.

PROVIDER RECORDS
[0] Mekong Capital. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture

[1] Vietnam Equity Fund. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Norfund; sectors: Financial Services.
geography allows: Vietnam

[2] Vale Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate VC
geography allows: Indonesia, Vietnam
instrument allows: Equity (direct)

[3] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[4] Maj Invest Equity Vietnam. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[5] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[6] Do Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam

[7] VietinBank (Vietnam Joint Stock Commercial Bank for Industry and Trade). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Joint Stock Commercial Bank for Industry and Trade.
Description: State-controlled JSCB; listed on HOSE; one of Vietnam's four largest banks; industrial and trade finance; charter capital VND 53,699.9B; HQ No. 108 Tran Hung Dao Hoan Kiem Hanoi | [from TARA-03086] DFI client: 1 transaction(s) with IFC (2010–2010); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[8] Ascend Vietnam Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2017–2017); sectors: Financial Services.
geography allows: Vietnam

[9] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Bangladesh, Pakistan, Indonesia, Philippines, Thailand, Cambodia
instrument allows: Grant / technical assistance, Debt, Equity (direct)
sector allows: Electric cars and fleets, Climate-smart agriculture, Clean cooking, Behind-the-meter storage, EV charging, Climate assets, Commercial and industrial solar

[10] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[11] Capital S. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Capital S is an investor.
geography allows: Vietnam

[12] Asia Business Builders. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[13] AlteriQ Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: AlteriQ Capital is a capital partner committed to unlocking value and empowering growth. It provides tailored financial solutions to technology-enabled and high-growth businesses. It is based in Vietnam.
geography allows: Vietnam

[14] Home Credit Vietnam. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets, Electric two-wheelers
tenor_years allows: 0.5–3 (for Senior debt)

[15] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: ASEAN, Indonesia, Japan, Singapore, Philippines, Thailand, Vietnam, India
instrument allows: Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Commercial and industrial solar
ticket_usd allows: 100000–10000000

[16] Dragon Capital Group Limited. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 2 transaction(s) with IFC (2016–2020); sectors: Financial Services.
geography allows: Vietnam

[17] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[18] Dragon Capital (Vietnam Fund Management / DCVFM). Type: Asset Manager / Fund. Home market: Vietnam.
Also known as: Vietnam Fund Management / DCVFM.
geography allows: Vietnam

[19] 3Twelve Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: 3Twelve Capital invests, advises, and incubates crypto companies, with a focus on defi, gamefi, and infrastructure.
geography allows: Vietnam

[20] VinaCapital Group. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: Leading private equity and asset management firm; manages Vietnam Opportunity Fund (VOF on London Stock Exchange); VinaCapital Ventures for startups; not a traditional bank/MFI but significant private capital allocator in Vietnam
geography allows: Vietnam
instrument allows: Equity (direct)

[21] Supporting Vietnam’s Energy System And Renewable Energy Production. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[22] VP Bank (Vietnam Prosperity Joint Stock Commercial Bank). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Joint Stock Commercial Bank.
Description: DFI client: 12 transaction(s) with BII, DEG, FMO, IFC, Norfund, Proparco (2016–2026); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets

[23] Koru Venture Capital Pte. Ltd.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: convertible-debt, equity.
geography allows: Vietnam, Asia, Thailand, Philippines, Indonesia, Cambodia, Singapore
instrument allows: Equity (direct), Debt

[24] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[25] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[26] DD Holdings Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: DD Holdings Venture Capital is the investment arm of DD Holdings, a restaurant and amusement brand.
geography allows: Japan
sector allows: Climate assets

[27] Southeast ASIA Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 7 transaction(s) with FMO, IFC, Norfund (2021–2024); sectors: Financial Services, Real Estate and Housing.
geography allows: Vietnam
sector allows: Climate assets

[28] Vietnam International Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Independent financial leasing company; equipment and asset finance; charter capital VND 580B; HQ P 902 Centre Tower 72-74 Nguyen Thi Minh Khai District 3 HCMC
geography allows: Vietnam
sector allows: Climate assets, MSME equipment finance, Asset finance capability

[29] ASIA Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2002–2002); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[30] Maj Invest Southeast Asia. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[31] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[32] Vietcombank Financial Leasing Company Limited (VCBL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VCBL.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance

[33] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[34] SaiGon Joint Stock Bank (SGB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: SGB.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[35] BIDV-Sumi Trust Leasing Company Limited (BSL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: BSL.
Description: Financial leasing joint venture: BIDV and Sumitomo Mitsui Trust Bank Japan; equipment and infrastructure leasing; charter capital VND 895.6B; HQ 23rd Floor TNR Tower 54A Nguyen Chi Thanh Hanoi
geography allows: Vietnam
sector allows: Climate assets, Asset finance capability, MSME equipment finance

[36] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric two-wheelers, Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Distributed and utility power, Behind-the-meter storage

[37] AN BINH Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 2 transaction(s) with IFC (2010–2017); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[38] Viet Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Viet Capital was established to fully support Vietnam's economic reform process by identifying investment opportunities and then create value for both our investors and the enterprises. We look to maximize the benefits for all parties, and at the same time support the prosperity of the nation.
geography allows: Vietnam

[39] Andromeda Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Andromeda Capital's mission is to find, invest in, and build stronger sustainable businesses in both traditional and blockchain sectors.
geography allows: Thailand, Vietnam

[40] VINASHIN Finance Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company affiliated with VINASHIN (Vietnam Shipbuilding Industry Group); equipment and asset leasing; charter capital VND 300B; HQ No. 120 Hang Trong Hoan Kiem Hanoi
geography allows: Vietnam
sector allows: Asset finance capability, MSME equipment finance, Climate assets

[41] Hanoi Capital Securities. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
sector allows: Climate assets

[42] Viet Capital Securities (VIETCAP). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VIETCAP.
geography allows: Vietnam
sector allows: Climate assets

[43] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[44] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[45] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[46] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Indonesia, Philippines, Japan, Vietnam, Pakistan, Thailand, Bangladesh
instrument allows: Equity (direct)

[47] VI (vietnam Investments) FUND I, LP. Type: Asset Manager / Fund. Home market: Vietnam.
Also known as: vietnam Investments.
Description: DFI client: 1 transaction(s) with IFC (2008–2008); sectors: Financial Services.
geography allows: Vietnam

[48] Vietnam Investments Fund IV. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Norfund; sectors: Financial Services.
geography allows: Vietnam

[49] OCTAVE Capital Pte Ltd. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Vietnam. Financing: convertible-debt, equity.
geography allows: Vietnam, Indonesia
sector allows: Climate-smart agriculture

## TASK task_id: heldout_rag/1019

### USER
Capital-stack slot: Senior debt. Size: about USD 25.0 million. Country of the project: Bangladesh.

PROVIDER RECORDS
[0] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[1] Caritas Bangladesh. Type: Microfinance Institution (MFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
ticket_usd allows: 15–160 (for Senior debt)

[2] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[3] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[4] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[5] Islami Bank Bangladesh PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Residential rooftop solar, Climate assets, Solar home systems / pay-as-you-go
tenor_years only: –3 (for Senior debt)

[6] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[7] IPDC Finance PLC. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Bangladesh's oldest and top-ranked private non-bank financial institution (NBFI) established 1981; ranked #1 sustainable NBFI by Bangladesh Bank for 3 consecutive years (2022-2024); green and sustainable finance leader
Mandate: Bangladesh Bank green bond policy eligible sector lender; BDT 89.1B total assets (2024); sustainable finance mandate aligned to Paris Agreement and UNFCCC INDCs; Bangladesh Bank Sustainability Rating #1 NBFI 2022-2024
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate-smart agriculture, Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, Asset finance capability, Distributed and utility power

[8] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[9] Agrani Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Mini-grids, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), Solar irrigation / productive use, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Clean cooking, Energy efficiency, Utility-scale renewables, Climate assets

[10] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[11] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[12] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[13] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[14] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[15] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[16] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[17] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[18] Bank Asia PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[19] Bangladesh Development Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, Climate-smart agriculture, Distributed and utility power, MSME equipment finance

[20] Prime Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Climate-smart agriculture, Distributed and utility power, Climate assets, Energy efficiency

[21] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[22] International Bank for Reconstruction and Development (IBRD). Type: Multilateral Development Bank (MDB). Home market: global.
Also known as: IBRD.
Description: IBRD is the World Bank's sovereign lending institution.
currency allows: Hard currency (for Senior debt)
geography allows: Philippines, Vietnam, Pakistan, Indonesia, Thailand, Bangladesh, Japan
instrument allows: Senior debt
tenor_years only: –35 (for Senior debt)

[23] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[24] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[25] IDLC Finance PLC. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt, Equity (direct)
sector allows: Motorcycle finance (any drivetrain), Utility-scale renewables, Green buildings, Energy efficiency, Climate-smart agriculture, Climate assets

[26] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Mini-grids, Solar irrigation / productive use, Consumer durable finance, Solar home systems / pay-as-you-go, MSME equipment finance, Climate-smart agriculture, Commercial and industrial solar
tenor_years allows: 1–3 (for Senior debt)

[27] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[28] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[29] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[30] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[31] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Energy efficiency, Solar home systems / pay-as-you-go, Residential rooftop solar, Solar irrigation / productive use, Distributed and utility power, Commercial and industrial solar, Climate-smart agriculture, MSME equipment finance, Climate assets
tenor_years only: 3–

[32] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[33] House Building Finance Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar
tenor_years allows: 3–20 (for Senior debt)

[34] Bank Alfalah Limited. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: One of Pakistan's top commercial banks; Islamic and conventional banking; strong SME and green finance program; co-sponsored the Triconboston wind power consortium.
Mandate: SME access to finance; green banking; Islamic banking expansion; agri finance
geography allows: Pakistan
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Commercial and industrial solar, Electric two-wheelers, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Consumer durable finance
tenor_years allows: 3–10 (for Senior debt), –5, –12

[35] Phoenix Finance and Investments Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Leading non-banking financial institution in Bangladesh offering diverse financing solutions including auto loans, home loans, SME loans, corporate loans, and personal loans; 30-year operating history; 9 branches nationally
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[36] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[37] SME Development Bank (SME D Bank). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: SME D Bank.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: MSME equipment finance, Energy efficiency, Climate assets, Climate-smart agriculture, Electric mobility
tenor_years allows: –10 (for Senior debt), –2 (for Senior debt)

[38] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[39] United Commercial Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Climate-smart agriculture, Green buildings

[40] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[41] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[42] Shimanto Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[43] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[44] Foresight Group. Type: Asset Manager / Fund. Home market: global.
Description: Sustainability-focused investment manager
geography allows: Bangladesh, Vietnam
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 1000000–5000000

[45] Mutual Trust Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Electric mobility, Distributed and utility power, Climate assets

[46] EBO Cooperative Savings and Credit Society Limited. Type: Rural / Community Bank. Home market: Uganda.
currency allows: Uganda local currency (UGX)
geography allows: Uganda
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Solar home systems / pay-as-you-go, Residential rooftop solar, Commercial and industrial solar, MSME equipment finance, Clean cooking
tenor_years allows: –5 (for Senior debt)

[47] Capchase. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Working capital solutions
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 250000–5000000

[48] Bank of Punjab. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistani public-sector commercial bank; co-lender in 150MW Sukkur solar project alongside FMO and Faysal Bank (Feb 2021)
Mandate: Project finance for renewable energy; PKR-denominated local currency tranche
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt
sector allows: MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Residential rooftop solar, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go
tenor_years allows: –8 (for Senior debt)

[49] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000
