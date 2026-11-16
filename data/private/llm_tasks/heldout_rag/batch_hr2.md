# Batch hr2: 5 tasks from stage heldout_rag

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: heldout_rag/1021

### USER
Capital-stack slot: Senior debt. Country of the project: Philippines.

PROVIDER RECORDS
[0] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[1] Security Bank Corporation. Type: Commercial Bank (Private Domestic). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Commercial and industrial solar, Utility-scale renewables, Electric cars and fleets, Green buildings, Motorcycle finance (any drivetrain), Residential rooftop solar, MSME equipment finance, Solar home systems / pay-as-you-go, Climate assets
tenor_years allows: 1–5 (for Senior debt)

[2] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[3] HSBC Philippines. Type: Commercial Bank (International). Home market: Philippines.
geography allows: Vietnam, Japan, Thailand, Bangladesh, Philippines, Pakistan, Indonesia
instrument allows: Senior debt
sector allows: Energy efficiency, Green buildings, Climate assets, Electric mobility, Utility-scale renewables

[4] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric two-wheelers, Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Distributed and utility power, Behind-the-meter storage

[5] Home Credit Philippines. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric two-wheelers, Climate assets, Electric three-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance
tenor_years allows: 0.25–1

[6] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[7] Dumaguete City Development Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate-smart agriculture, MSME equipment finance, Asset finance capability, Climate assets

[8] JG Summit Holdings. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain)

[9] Global Dominion Financing Inc.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain), MSME equipment finance, Asset finance capability

[10] Republic of the Philippines (Bureau of the Treasury). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: Bureau of the Treasury.
Description: National government issuer of sovereign Sustainability Bonds under its 2021 Sustainable Finance Framework, financing/refinancing Eligible Green and Social Expenditures; publishes annual Sustainability Bond Allocation and Impact Report.
exclusion excludes: Does not finance fossil-fuel expenditures
geography allows: Philippines
instrument allows: Senior debt
sector allows: Distributed and utility power, Utility-scale renewables

[11] JPMorgan Chase Bank, Manila. Type: Commercial Bank (International). Home market: Philippines.
geography allows: Philippines, Pakistan, Vietnam, Indonesia, Bangladesh, Japan, Thailand
instrument allows: Senior debt
sector allows: Climate assets

[12] CARD Bank / CARD MRI. Type: Microfinance Institution (MFI). Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Climate-smart agriculture, MSME equipment finance, Solar home systems / pay-as-you-go, Residential rooftop solar

[13] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[14] Top Bank Philippines, Inc. (A Rural Bank). Type: Rural / Community Bank. Home market: Philippines.
Also known as: A Rural Bank.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance

[15] Al-Amanah Islamic Investment Bank of the Philippines. Type: Commercial Bank (Private Domestic). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Motorcycle finance (any drivetrain), Asset finance capability, Distributed and utility power, Climate assets

[16] WeCARE Philippines Microfinance Foundation, Inc.. Type: Microfinance Institution (MFI). Home market: Philippines.
Description: Microfinance foundation; MCPI regular member.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets
tenor_years allows: 0.5–3 (for Senior debt)
ticket_usd allows: 20–1700 (for Senior debt)

[17] BDO Unibank Inc.. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: Largest Philippine bank by assets; has issued five peso-denominated ASEAN Sustainability Bond tranches since January 2022, most recently a PHP 100 billion issuance listed on PDEx in January 2026, totaling over PHP 286.7 billion in prior sustainability bonds plus the new tranche.
currency allows: Philippines local currency (PHP)
exclusion excludes: Forced labour and child labour, Illegal logging, mining and fishing activities, Production of palm oil, Freight transportation where fossil fuel freight is more than 25% of tonnage
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric cars and fleets, Distributed and utility power, MSME equipment finance, Utility-scale renewables, Residential rooftop solar, Green buildings, Motorcycle finance (any drivetrain), EV charging, Energy efficiency, Electric mobility

[18] Toyota Financial Services Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt, Insurance / reinsurance
sector allows: Electric cars and fleets, MSME equipment finance, Motorcycle finance (any drivetrain), Asset finance capability

[19] Philippine Savings Bank. Type: Rural / Community Bank. Home market: Philippines.
Also known as: Philippine Savings Bank (PSBank).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric cars and fleets, Climate assets

[20] CARD SME Bank, Inc.. Type: State-Owned / Policy Bank. Home market: Philippines.
Description: Philippine bank (part of CARD MRI group) serving clients graduating from microfinance into small-business operations, addressing SME lending gaps.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance
tenor_years only: –0.49 (for Senior debt)

[21] National Electrification Administration (NEA). Type: Rural / Community Bank. Home market: Philippines.
Also known as: NEA.
currency allows: Philippines local currency (PHP) (for Senior debt)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Mini-grids, Climate assets, Distributed and utility power, Solar home systems / pay-as-you-go

[22] Rizal Commercial Banking Corporation (RCBC). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: RCBC.
Description: Universal bank; issued ASEAN's first peso-denominated green bond and has continued a series of ASEAN Sustainability Bonds, most recently raising a record PHP 20.5 billion Series G bond listed on PDEx in April 2026 (9th peso bond tap since 2019, aggregate PHP 119.5 billion).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables, Electric cars and fleets, Residential rooftop solar, Motorcycle finance (any drivetrain), Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go

[23] Union Bank of the Philippines. Type: Commercial Bank (Private Domestic). Home market: Philippines.
Also known as: Union Bank of the Philippines (UnionBank).
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets
tenor_years allows: –5 (for Senior debt)

[24] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[25] Pag-asa ng Masang Pinoy Microfinance Inc.. Type: Microfinance Institution (MFI). Home market: Philippines.
Description: Microfinance institution; MCPI regular member.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets
tenor_years allows: 0.5–0.5 (for Senior debt)

[26] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[27] Radiowealth Finance Company. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Consumer durable finance, Asset finance capability

[28] Cebuana Lhuillier Rural Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance
tenor_years allows: 0.25–1

[29] Metropolitan Bank & Trust Company (Metrobank). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: Metrobank; Metropolitan Bank and Trust Company.
Description: Universal bank; listed PHP 35 billion Series F ASEAN Sustainability Bonds on PDEx in April 2026 (its largest peso bond issuance to date); proceeds fund eligible green and social assets under Metrobank's Sustainable Finance Framework.
currency allows: Philippines local currency (PHP) (for Senior debt)
exclusion excludes: No proceeds to fossil-fuel power generation or transmission, or to activities supporting expansion of fossil fuel-based technologies
geography allows: Philippines
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Utility-scale renewables, Distributed and utility power, Climate-smart agriculture, Green buildings, Electric mobility, EV charging, Asset finance capability

[30] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[31] Philippine Veterans Bank. Type: Commercial Bank (Private Domestic). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Climate assets, Asset finance capability

[32] DBP Green Financing Program (Philippines). Type: Multilateral Development Bank (MDB). Home market: Philippines.
Also known as: Philippines.
Description: Development Bank of the Philippines green lines
geography allows: Philippines
instrument allows: Senior debt
sector allows: Energy efficiency, Utility-scale renewables, Climate-smart agriculture, MSME equipment finance

[33] Australia and New Zealand Banking Group Limited. Type: Commercial Bank (Private Domestic). Home market: Philippines.
currency allows: Local currency, Hard currency
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets

[34] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[35] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[36] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[37] EastWest Bank. Type: Commercial Bank (Private Domestic). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Electric cars and fleets, Climate assets

[38] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[39] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[40] Lattice Capital. Type: Asset Manager / Fund. Home market: global.
Description: Social Environmental Justice Credit focus
instrument allows: Senior debt

[41] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[42] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[43] CTBC Bank (Philippines) Corporation. Type: Commercial Bank (Private Domestic). Home market: Philippines.
Also known as: Philippines.
geography allows: Vietnam, Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance

[44] Narra Venture Capital. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: Philippines

[45] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[46] Asialink Finance Corporation. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
currency allows: Local currency
geography allows: Philippines
sector allows: Climate assets, Electric cars and fleets, MSME equipment finance, Motorcycle finance (any drivetrain)
tenor_years allows: –5

[47] Mitsubishi UFJ Financial Group (MUFG). Type: Commercial Bank (International). Home market: Japan.
Also known as: MUFG.
geography allows: Vietnam, Thailand, Indonesia, Philippines, Japan, Bangladesh, Pakistan
instrument allows: Senior debt
sector allows: Battery swapping, Motorcycle finance (any drivetrain), Electric buses, EV charging, Climate assets, Electric cars and fleets, Utility-scale renewables

[48] Southeast Country Bank Inc. (A Rural Bank). Type: Rural / Community Bank. Home market: Philippines.
Also known as: A Rural Bank.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance

[49] Global Social Impact Investments. Type: Asset Manager / Fund. Home market: Philippines.
Description: AVPN member (impact-fund); active in: Philippines, Thailand, Vietnam. Financing: debt, equity.
geography allows: Africa, Uganda, Vietnam, Thailand, Philippines
instrument allows: Senior debt, Debt, Equity (direct)
sector allows: Climate-smart agriculture, Electric cars and fleets

## TASK task_id: heldout_rag/278

### USER
Capital-stack slot: Guarantee / credit enhancement. Country of the project: Vietnam.

PROVIDER RECORDS
[0] Ho Chi Minh City Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund established by HCMC People's Committee under Decree 34/2018/ND-CP; provides credit guarantees to SMEs with viable projects but insufficient collateral; non-profit; state charter capital VND 100B+
Mandate: Credit guarantee for SMEs in HCMC: 20%+ owner equity required; viable business plan; priority sectors; non-profit guarantee vehicle under Decree 34/2018/ND-CP
currency only: Vietnam local currency (VND) (for Guarantee / credit enhancement)
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[1] Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[2] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[3] Da Nang Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund under Da Nang People's Committee; Decree 34/2018/ND-CP; SME guarantee
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement)
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[4] Can Tho Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund under Can Tho People's Committee; Decree 34/2018/ND-CP; SME guarantee
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[5] Techcombank (Vietnam Technological and Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Techcombank; Vietnam Technological and Commercial JSB.
Description: Listed JSCB; Vietnam's leading private bank by profit; digital banking leader; significant Masan Group relationship; charter capital VND 35,225B; HQ No. 191 Ba Trieu Hai Ba Trung Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Electric cars and fleets, Motorcycle finance (any drivetrain), MSME equipment finance, Utility-scale renewables, Electric mobility
tenor_years allows: –8 (for Senior debt)

[6] Credit Guarantee and Investment Facility (CGIF). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: CGIF.
Description: ADB trust fund established November 2010; funded by $700M in capital contributions from ADB; ASEAN member states; the People's Republic of China; Japan; and the Republic of Korea; provides local-currency bond guarantees to ASEAN+3 companies to facilitate access to regional bond markets.
Mandate: Local-currency bond guarantees for ASEAN+3 companies including Thai issuers; enables issuers to expand debt capital sources; raise funds in matching currencies and tenors; transcend sovereign ceilings for cross-border transactions; access new regional bond markets; Thailand cumulative guaranteed: $641M across 18 bond transactions (THB 28,867M in baht-denominated bonds; 2013–2024)
currency allows: Local currency (for Guarantee / credit enhancement), Thailand local currency (THB) (for Guarantee / credit enhancement)
currency only: Local currency (for Guarantee / credit enhancement)
geography allows: Philippines, Thailand, Indonesia, Cambodia, Vietnam, Japan

[7] Prudential Vietnam Assurance (Prudential Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Prudential Vietnam.
Description: Vietnam subsidiary of Prudential plc UK; institutional investor in BIDV's inaugural green bond (Oct 2023); significant institutional investor in Vietnam's sustainable finance market
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: Distributed and utility power
tenor_years allows: 20–30 (for Senior debt)

[8] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[9] Home Credit Vietnam. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets, Electric two-wheelers
tenor_years allows: 0.5–3 (for Senior debt)

[10] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[11] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[12] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[13] Binh Duong Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund under Binh Duong People's Committee; Decree 34/2018/ND-CP; major industrial province
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[14] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[15] Hanoi Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund established by Hanoi People's Committee under Decree 34/2018/ND-CP; provides credit guarantees to Hanoi-based SMEs
Mandate: Credit guarantee for Hanoi SMEs under Decree 34/2018/ND-CP; non-profit state guarantee vehicle
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[16] VCB Leasing Company Limited (Vietcombank Leasing). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: Vietcombank Leasing.
Description: Financial leasing subsidiary of Vietcombank; equipment and asset leasing; charter capital VND 500B; HQ 25T1 N05 Hoang Dao Thuy Trung Hoa Cau Giay Hanoi
geography allows: Vietnam
sector allows: MSME equipment finance, Asset finance capability, Climate assets

[17] CEP (Capital Aid for Employment of the Poor Microfinance Institution Limited). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: Capital Aid for Employment of the Poor Microfinance Institution Limited.
Description: SBV formally licensed MFI (License 1234/GP-HCM Oct 28 2016); based in HCMC; serves urban and peri-urban poor; one of Vietnam's largest MFIs by borrower count; charter capital VND 907.9B; HQ No. 14C Cach Mang Thang Tam District 1 HCMC
Mandate: Micro-enterprise credit; employment support; savings for urban poor households; group lending
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Electric cars and fleets, MSME equipment finance

[18] Vietcombank Financial Leasing Company Limited (VCBL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VCBL.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance

[19] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

[20] FE Credit. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Consumer durable finance, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate assets
tenor_years allows: 0.5–3

[21] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[22] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[23] VP Bank (Vietnam Prosperity Joint Stock Commercial Bank). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Joint Stock Commercial Bank.
Description: DFI client: 12 transaction(s) with BII, DEG, FMO, IFC, Norfund, Proparco (2016–2026); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets

[24] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[25] Viet Credit. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
sector allows: Climate assets, Consumer durable finance, Motorcycle finance (any drivetrain)

[26] VPBank (Vietnam Prosperity Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Commercial JSB.
Description: Major listed JSCB; ranked among Vietnam's top 5 private banks by assets; strong SME and retail loan book; multiple DFI credit lines; charter capital VND 79,339.0B; HQ No. 89 Lang Ha Dong Da Hanoi
Mandate: Green/SME finance mandate under DFI credit lines; renewable energy; energy efficiency; women-owned SME
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Residential rooftop solar, Electric cars and fleets, Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go, Energy efficiency, Distributed and utility power

[27] Ascend Vietnam Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2017–2017); sectors: Financial Services.
geography allows: Vietnam

[28] Do Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam

[29] BIDV-Sumi Trust Leasing Company Limited (BSL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: BSL.
Description: Financial leasing joint venture: BIDV and Sumitomo Mitsui Trust Bank Japan; equipment and infrastructure leasing; charter capital VND 895.6B; HQ 23rd Floor TNR Tower 54A Nguyen Chi Thanh Hanoi
geography allows: Vietnam
sector allows: Climate assets, Asset finance capability, MSME equipment finance

[30] VietinBank Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VietinBank Leasing Company Limited (VILC).
Description: Financial leasing subsidiary of VietinBank; equipment and asset leasing; charter capital VND 1,000B; HQ 16 Phan Dinh Phung Ba Dinh Hanoi
geography allows: Vietnam
sector allows: Climate assets, MSME equipment finance, Asset finance capability

[31] Viet Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Viet Capital was established to fully support Vietnam's economic reform process by identifying investment opportunities and then create value for both our investors and the enterprises. We look to maximize the benefits for all parties, and at the same time support the prosperity of the nation.
geography allows: Vietnam

[32] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[33] Cooperative Bank of Vietnam (Co-opBank). Type: Rural / Community Bank. Home market: Vietnam.
Also known as: Co-opBank.
Description: Sole licensed cooperative bank in Vietnam; apex institution for the People's Credit Fund (PCF) network; formerly Central People's Credit Fund est. 1995; restructured to Co-opBank 2013; holds SBV License No. 166/GP-NHNN. Network model: Vietnam's ~1,181 commune-level PCFs are represented in this database by three rows — Co-opBank (apex), VAPCF (association) and the PCF Network — rather than enumerated individually, because they are statutorily members of one Co-opBank. This mirrors the treatment of Japan's JA Bank (one Norinchukin-centred network row, not ~3,181 local co-ops) per the federated-network rule in docs/community_finance_benchmarks_2026-07.md.
Mandate: Cooperative capital intermediation; provide financial support and capital intermediation to People's Credit Funds; entrusted lending support for PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets

[34] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[35] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[36] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[37] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[38] F88. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[39] Touchstone Partners. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam

[40] VINASHIN Finance Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company affiliated with VINASHIN (Vietnam Shipbuilding Industry Group); equipment and asset leasing; charter capital VND 300B; HQ No. 120 Hang Trong Hoan Kiem Hanoi
geography allows: Vietnam
sector allows: Asset finance capability, MSME equipment finance, Climate assets

[41] Mekong Capital. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture

[42] VietinBank (Vietnam Joint Stock Commercial Bank for Industry and Trade). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Joint Stock Commercial Bank for Industry and Trade.
Description: State-controlled JSCB; listed on HOSE; one of Vietnam's four largest banks; industrial and trade finance; charter capital VND 53,699.9B; HQ No. 108 Tran Hung Dao Hoan Kiem Hanoi | [from TARA-03086] DFI client: 1 transaction(s) with IFC (2010–2010); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[43] Vietnam International Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Independent financial leasing company; equipment and asset finance; charter capital VND 580B; HQ P 902 Centre Tower 72-74 Nguyen Thi Minh Khai District 3 HCMC
geography allows: Vietnam
sector allows: Climate assets, MSME equipment finance, Asset finance capability

[44] Viet Capital Securities (VIETCAP). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VIETCAP.
geography allows: Vietnam
sector allows: Climate assets

[45] Kexim Vietnam Leasing Company. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company; subsidiary of Korea Eximbank (Export-Import Bank of Korea); equipment and project leasing; charter capital VND 1,085.31B; HQ Diamond Plaza No. 34 Le Duan District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, MSME equipment finance, Asset finance capability

[46] VPBank SMBC Finance Company Limited (FE Credit brand). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: FE Credit brand.
Description: Consumer finance company; subsidiary of VPBank (SMBC holds 49% stake); largest consumer finance company in Vietnam by market share; personal loans; consumer credit; insurance
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3

[47] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Vietnam, East Africa, Africa, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Japan, Global
instrument allows: Debt, Grant / technical assistance, Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[48] SaiGon Joint Stock Bank (SGB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: SGB.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[49] Vale Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate VC
geography allows: Indonesia, Vietnam
instrument allows: Equity (direct)

## TASK task_id: heldout_rag/119

### USER
Capital-stack slot: Equity (direct). Country of the project: Philippines.

PROVIDER RECORDS
[0] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[1] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric two-wheelers, Asset finance capability, MSME equipment finance, Motorcycle finance (any drivetrain), Distributed and utility power, Behind-the-meter storage

[2] Navegar I Parallel L.P.. Type: Asset Manager / Fund. Home market: Philippines.
Description: DFI client: 1 transaction(s) with FMO; sectors: Financial Services.
geography allows: Philippines

[3] PMB Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Thailand, Indonesia, Bangladesh, Philippines, Japan, Vietnam, Pakistan, Global
instrument allows: Equity (direct)

[4] Philippine Equity Partners. Type: Asset Manager / Fund. Home market: Philippines.
Description: Philippine Equity Partners (PEP) PEP is engaged in trade execution and co-branded research for BofA Securities.
geography allows: Philippines

[5] Navegar (Navegar I Parallel L.P. / Navegar Partners). Type: Asset Manager / Fund. Home market: Philippines.
Also known as: Navegar; Navegar I Parallel L.P. / Navegar Partners.
Description: Manila-based, Philippines-focused, sector-agnostic private equity fund providing growth capital to SMEs, with emphasis on domestic consumer and services export sectors. Founded 2012, managed by Nori Poblador and Javier Infante in partnership with Brummer & Partners.
geography allows: Philippines
instrument allows: Equity (direct)

[6] Vestas Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Wind OEM corporate venture
geography allows: Philippines, Vietnam, Indonesia, Pakistan, Thailand, Japan, Bangladesh
instrument allows: Equity (direct)

[7] Narra Venture Capital. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: Philippines

[8] LG Technology Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: LG corporate VC
geography allows: Philippines, Pakistan, Vietnam, Bangladesh, Japan, Indonesia, Thailand
instrument allows: Equity (direct)

[9] TPG. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Equity (direct)

[10] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[11] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[12] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Indonesia, Philippines, Japan, Vietnam, Pakistan, Thailand, Bangladesh
instrument allows: Equity (direct)

[13] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: ASEAN, Indonesia, Japan, Singapore, Philippines, Thailand, Vietnam, India
instrument allows: Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Commercial and industrial solar
ticket_usd allows: 100000–10000000

[14] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, ASEAN, South Asia, Pakistan, Asia, Philippines, Bangladesh, Vietnam, Thailand, Japan
instrument allows: Equity (direct), Grant / technical assistance
sector allows: Climate-smart agriculture, Behind-the-meter storage, Energy efficiency, Electric two-wheelers, Electric cars and fleets, Clean cooking, Battery swapping, Electric three-wheelers, Distributed and utility power, Electric mobility
ticket_usd allows: –4000000

[15] directX Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: directX Ventures is a corporate venture capital firm under L is B, focusing on digital transformation and artificial intelligence solutions within the corporate sector. The company provides DX and AI services to large companies, primarily in the BtoB sector. directX Ventures collaborates with Gazell Capital, a venture capital firm, to leverage their knowledge in the early-stage startup ecosystem. It is based in Japan.
geography allows: Japan
sector allows: Climate assets

[16] Google. Type: Strategic Corporate / Captive Finance. Home market: global.
geography allows: Indonesia, Japan, Vietnam, Pakistan, Thailand, Bangladesh, Philippines
instrument allows: Equity (direct), Grant / technical assistance
sector allows: Energy efficiency

[17] InfraCo Asia. Type: Bilateral Development Finance Institution. Home market: Pakistan.
Description: PIDG's project development solution operating across 12 Asian countries including Pakistan; supports early-stage infrastructure projects; shareholder in InfraZamin Pakistan
Mandate: Early-stage infrastructure project development in 12 Asian countries; PIDG member; active in Pakistan as shareholder of InfraZamin Pakistan
geography allows: Pakistan, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, Africa, South Asia, ASEAN, Asia
instrument allows: Senior debt, Equity (direct), Grant / technical assistance
sector allows: Behind-the-meter storage, Distributed and utility power, Solar irrigation / productive use, Clean cooking, Solar home systems / pay-as-you-go, Electric mobility, Mini-grids, Utility-scale renewables
ticket_usd allows: 5000000–25000000 (for Equity (direct))
Recorded deals: 1 in Pakistan (instrument unknown).

[18] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Bangladesh, Pakistan, Indonesia, Philippines, Thailand, Cambodia
instrument allows: Grant / technical assistance, Debt, Equity (direct)
sector allows: Electric cars and fleets, Climate-smart agriculture, Clean cooking, Behind-the-meter storage, EV charging, Climate assets, Commercial and industrial solar

[19] Aboitiz Equity Ventures / AboitizPower. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
sector allows: Utility-scale renewables, Asset finance capability, Commercial and industrial solar, Residential rooftop solar, Battery swapping, Solar home systems / pay-as-you-go, Electric two-wheelers
tenor_years allows: –5

[20] PLDT Capital. Type: Asset Manager / Fund. Home market: Philippines.
Description: PLDT Capital, the investment arm of Philippine Long Distance Telephone Company (PLDT), is targeting investments in mobile engagement platforms, content, e-commerce and digital services.
geography allows: Philippines

[21] Peace and Equity Foundation (PEF). Type: Foundation / Philanthropy. Home market: Philippines.
Also known as: PEF.
Description: Independent non-stock, non-profit foundation established 2001 that stewards an endowment fund to invest in social enterprises providing livelihood, community finance access, and renewable energy to poor Filipino households.
Mandate: Invests in social enterprises (MFIs, cooperatives, community organizations) serving farming and fishing households; Solares Project targets 6,000 off-grid households in Region 12 for renewable-energy-based electricity, livelihood, and financing access.
currency allows: Philippines local currency (PHP)
geography allows: Philippines
instrument allows: Grant / technical assistance
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Climate-smart agriculture, MSME equipment finance

[22] Metro Pacific Investments (MPIC). Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Also known as: MPIC.
geography allows: Philippines
instrument allows: Equity (direct)
sector allows: Utility-scale renewables

[23] Gobi-Core Philippines Fund. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: Philippines

[24] Vale Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate VC
geography allows: Indonesia, Vietnam
instrument allows: Equity (direct)

[25] Mekong Capital. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture

[26] Capas Investment PTE. Limited. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Philippines

[27] Navegar I LP. Type: Asset Manager / Fund. Home market: Philippines.
Description: DFI client: 1 transaction(s) with IFC (2012–2012); sectors: Financial Services.
geography allows: Philippines

[28] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[29] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[30] LeapFrog Investments. Type: Asset Manager / Fund. Home market: global.
Also known as: LeapFrog Investments.
geography allows: Bangladesh, Japan, Vietnam, Pakistan, Africa, Thailand, Indonesia, Philippines, India
instrument allows: Subordinated / mezzanine debt, Equity (direct)
sector allows: Commercial and industrial solar, Electric mobility, Battery swapping

[31] JG Digital Equity Ventures. Type: Asset Manager / Fund. Home market: Philippines.
Description: JG Digital Equity Ventures is the venture arm of JG Summit Holdings.
geography allows: Philippines

[32] Carabao Capital Global Pte Ltd.. Type: Asset Manager / Fund. Home market: Philippines.
Description: DFI client: 1 transaction(s) with IFC (2024–2024); sectors: Financial Services.
geography allows: Philippines

[33] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Vietnam, East Africa, Africa, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Japan, Global
instrument allows: Debt, Grant / technical assistance, Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[34] Global Social Impact Investments. Type: Asset Manager / Fund. Home market: Philippines.
Description: AVPN member (impact-fund); active in: Philippines, Thailand, Vietnam. Financing: debt, equity.
geography allows: Africa, Uganda, Vietnam, Thailand, Philippines
instrument allows: Senior debt, Debt, Equity (direct)
sector allows: Climate-smart agriculture, Electric cars and fleets

[35] Actis. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity firm focused on sustainable infrastructure investments in emerging markets | Emerging markets investor
geography allows: Thailand, Global, Vietnam, Indonesia, Asia, Pakistan, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 50000000–200000000

[36] ABB Technology Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Industrial VC
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan
instrument allows: Equity (direct)

[37] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[38] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Philippines, Thailand, Vietnam, Japan, Indonesia
instrument allows: Equity (direct)
sector allows: Electric mobility

[39] Navegar III L.P.. Type: Asset Manager / Fund. Home market: Philippines.
Description: DFI client: 1 transaction(s) with FMO; sectors: Financial Services.
geography allows: Philippines

[40] Arcanys Ventures. Type: Asset Manager / Fund. Home market: Philippines.
Description: Arcanys Ventures is a venture capital firm that specializes in providing operational support and tech equity to startups in the technology sector. The company offers a strategic work-for-equity model, supplying startups with in-house software engineering teams and senior tech advisors to accelerate product development without the need for traditional capital raising. Arcanys Ventures primarily engages with companies in the late-seed and series A stages, offering hands-on technical and operational assistance to help scale their businesses. It was founded in 2010 and is based in Cebu City, Philippines.
geography allows: Philippines

[41] Audacy. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Philippines, Thailand. Financing: convertible-debt, equity.
geography allows: Philippines, Indonesia, Global, Thailand
instrument allows: Equity (direct)
sector allows: Behind-the-meter storage, Energy efficiency

[42] Foxmont Capital Partners. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: Philippines

[43] DD Holdings Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: DD Holdings Venture Capital is the investment arm of DD Holdings, a restaurant and amusement brand.
geography allows: Japan
sector allows: Climate assets

[44] Partners Group. Type: Asset Manager / Fund. Home market: global.
Description: Global private markets investor | Global private markets firm
geography allows: Pakistan, Thailand, Indonesia, Bangladesh, Philippines, Vietnam, Japan, Global
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 50000000–500000000

[45] Asialink Finance Corporation. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
currency allows: Local currency
geography allows: Philippines
sector allows: Climate assets, Electric cars and fleets, MSME equipment finance, Motorcycle finance (any drivetrain)
tenor_years allows: –5

[46] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[47] SB Capital Investment Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
sector allows: Climate assets

[48] Hyundai CRADLE. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Hyundai innovation & venture
geography allows: Thailand, Pakistan, Vietnam, Japan, Bangladesh, Indonesia, Philippines
instrument allows: Equity (direct)

[49] Affirma Capital. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: equity.
geography allows: Philippines, Thailand, Vietnam, Indonesia
sector allows: Climate-smart agriculture

## TASK task_id: heldout_rag/196

### USER
Capital-stack slot: Equity (direct). Country of the project: Thailand.

PROVIDER RECORDS
[0] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: ASEAN, Indonesia, Japan, Singapore, Philippines, Thailand, Vietnam, India
instrument allows: Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Commercial and industrial solar
ticket_usd allows: 100000–10000000

[1] Summit Capital Leasing. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
currency allows: Thailand local currency (THB)
geography allows: Thailand
sector allows: Climate assets, MSME equipment finance, Motorcycle finance (any drivetrain)

[2] InnoSpace (Thailand). Type: Asset Manager / Fund. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
sector allows: Climate assets

[3] N-VEST Venture. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: Thailand
sector allows: Climate assets

[4] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[5] North Haven THAI Private Equity, LP. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2018–2018); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[6] PTT PCL / PTT Oil & Retail (OR). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: OR.
geography allows: Thailand
instrument allows: Equity (direct)
sector allows: Battery swapping, EV charging, Electric two-wheelers

[7] DWS Alternative Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor focused on energy and transport
geography allows: Thailand, Bangladesh, Indonesia, Pakistan, Vietnam
instrument allows: Equity (direct), Senior debt

[8] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Bangladesh, Pakistan, Indonesia, Philippines, Thailand, Cambodia
instrument allows: Grant / technical assistance, Debt, Equity (direct)
sector allows: Electric cars and fleets, Climate-smart agriculture, Clean cooking, Behind-the-meter storage, EV charging, Climate assets, Commercial and industrial solar

[9] Arun Plus (PTT) / On-ion. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: PTT.
geography allows: Thailand
instrument allows: Equity (direct)
sector allows: Electric two-wheelers, Battery swapping, EV charging

[10] 9 Basil. Type: Asset Manager / Fund. Home market: Thailand.
Description: 9 Basil is an independent funds management business operating within the private equity industry. The company's main service is investing in Southeast Asian businesses, particularly in Thailand, where they identify sectors of extraordinary growth and companies with exceptional business models and leadership. They then develop relationships with these companies, strengthening them through their network, ideas, and capital allocation. It was founded in 2019 and is based in Bangkok, Thailand.
geography allows: Vietnam, Indonesia, Philippines, Thailand
sector allows: Climate assets

[11] PTT ExpresSo / PTT Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: Emerging markets, Thailand, Global
instrument allows: Equity (direct), Fund investment (LP commitment)
sector allows: Climate assets, Distributed and utility power, Electric mobility

[12] Oyika (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand, Indonesia, Cambodia
sector allows: Battery swapping, Electric two-wheelers

[13] Thai Union Group Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: Thai Union Group Ventures, the venture arm of Thai Union Group, aims to invest in food-tech startups. The corporate venture capital firm will focus on three strategic areas under foodtech, namely, alternative protein, functional nutrition and value chain technology.
geography allows: Thailand
sector allows: Climate assets

[14] PMB Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Thailand, Indonesia, Bangladesh, Philippines, Japan, Vietnam, Pakistan, Global
instrument allows: Equity (direct)

[15] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Indonesia, Philippines, Japan, Vietnam, Pakistan, Thailand, Bangladesh
instrument allows: Equity (direct)

[16] Thai Credit Retail Bank. Type: Commercial Bank (Private Domestic). Home market: Thailand.
Description: DFI client: 1 transaction(s) with DEG; sectors: Financial Services.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[17] EQT Private Equity. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines, Japan
instrument allows: Equity (direct)
ticket_usd allows: 125000000–1500000000

[18] Mekong Capital. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture

[19] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[20] Beacon Venture Capital. Type: Asset Manager / Fund. Home market: Thailand.
Also known as: Beacon VC (Kasikornbank); Kasikornbank.
Description: Beacon Venture Capital is a corporate venture capital fund affiliated with Kasikornbank PLC that focuses on investments in the technology sector. The fund provides funding and support to startups in financial technology, consumer lifestyle, and deep technology sectors, including artificial intelligence and enterprise IT. Beacon VC serves the technology startup ecosystem, with an emphasis on those with potential synergies to the banking and financial services industry. It was founded in 2016 and is based in Bangkok, Thailand. Beacon Venture Capital operates as a subsidiary of Kasikornbank.
geography allows: Thailand
sector allows: Climate assets

[21] Lombard Asia IV LP. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 2 transaction(s) with IFC (2012–2012); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[22] NEXTER Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: NEXTER Ventures is the venture capital arm of Nexter Group.
geography allows: Thailand
sector allows: Climate assets

[23] Indochine International. Type: Asset Manager / Fund. Home market: Thailand.
Description: Indochine International is an investment and financial advisory company that has investments in, and partnerships with, a variety of Manufacturing, Warehousing, Logistics, Sports, and Technology businesses across China, India, Myanmar, Singapore, and Thailand.
geography allows: Thailand
sector allows: Climate assets

[24] Salo Tech Thailand Ltd.. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Description: DFI client: 1 transaction(s) with Finnfund; sectors: Energy.
geography allows: Thailand

[25] VTB BANK Europe Limited. Type: Commercial Bank (Private Domestic). Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2008–2008); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[26] Lakeshore Capital I LP. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2013–2013); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[27] TPG. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Equity (direct)

[28] Asia Plus Securities. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
sector allows: Climate assets

[29] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[30] Thai Wah Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: Thai Wah Ventures is the venture arm of Thai Wah. It is discovering and supporting aspiring entrepreneurs who specialize in food technologies.
geography allows: Thailand
sector allows: Climate assets

[31] Lombard Asia V L.P.. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 1 transaction(s) with Proparco; sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[32] Mercedes-Benz Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Insurance / reinsurance, Debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Electric cars and fleets
tenor_years allows: 3–6 (for Debt), 1–6 (for Debt)

[33] Export-Import Bank of Thailand. Type: State-Owned / Policy Bank. Home market: Thailand.
Also known as: Export-Import Bank of Thailand (EXIM Thailand).
Description: State-owned development finance institution (EXIM Thailand) mandated to support Thai exporters and importers through trade finance and related services.
Mandate: TARA-pilot-TH
currency allows: Thailand local currency (THB)
geography allows: Cambodia, Vietnam, Thailand
instrument allows: Insurance / reinsurance, Guarantee / credit enhancement, Senior debt
sector allows: Commercial and industrial solar, Electric buses, Climate assets, Utility-scale renewables, Distributed and utility power, Electric mobility, Electric cars and fleets
tenor_years allows: –10 (for Senior debt), –5 (for Senior debt)
ticket_usd only: –4000000 (for Senior debt)

[34] Next Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: Next Ventures is a Corporate Venture Capital Investment Firm under T.K.S. Technologies, a service provider and tech ecosystem builder for sustainable growth. Next Ventures was established with a mission to build a growth launchpad, providing strategic investments with a focus on helping startups and searching for opportunities to connect and build long-term business relationships in the future. It allocates venture capital for Early Stage, Seed Fund, and Series A-B investments. Next Ventures was founded in 2021 and is based in Bangkok, Thailand.
geography allows: Thailand
sector allows: Climate assets

[35] Actis. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity firm focused on sustainable infrastructure investments in emerging markets | Emerging markets investor
geography allows: Thailand, Global, Vietnam, Indonesia, Asia, Pakistan, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 50000000–200000000

[36] 10 Bridge Capital. Type: Asset Manager / Fund. Home market: Thailand.
Description: 10 Bridge Capital focuses on investment management, targeting small to medium-sized enterprises and mid-market companies across various sectors. The company offers financial investment services, including supply chain financing solutions and equity investments, to foster growth in its portfolio companies. It primarily serves sectors such as aerospace, wellness, restaurant, pharmaceuticals, manufacturing, elderly care, and industrial components. It was founded in 2016 and is based in Bangkok, Thailand.
geography allows: Thailand
sector allows: Climate assets

[37] 2C2P PTE Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2019–2019); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[38] Toyota Leasing (Thailand) Co.. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand; Toyota Leasing (Thailand) — captive.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Electric cars and fleets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: 1–7

[39] Deutsche Bank, Bangkok. Type: Commercial Bank (International). Home market: Thailand.
geography allows: Pakistan, Bangladesh, Indonesia, Philippines, Vietnam, Japan, Thailand
sector allows: Climate assets

[40] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[41] SCB 10X. Type: Asset Manager / Fund. Home market: Thailand.
Also known as: SCB 10X / SCBX.
Description: SCB 10X operates as the technology investment arm of SCBX Group, focusing on value creation through thinking and innovation in the financial services industry. The company provides venture capital investments, operates tech labs, and conducts research and development to explore innovations. SCB 10X serves the fintech, blockchain, and AI sectors, investing in startups to drive growth. It was founded in 2020 and is based in Bangkok, Thailand.
geography allows: Thailand, Vietnam, Philippines, Indonesia
sector allows: Climate assets

[42] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[43] Lombard Thailand Intermediate Fund, LLC.. Type: Asset Manager / Fund. Home market: Thailand.
Description: DFI client: 1 transaction(s) with IFC (2000–2000); sectors: Financial Services.
geography allows: Thailand
sector allows: Climate assets

[44] สหกรณ์ออมทรัพย์สันนิบาตสหกรณ์แห่งประเทศไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai savings cooperative (other form) registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1010002125381; based in Bangkok. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[45] Cascade Investment. Type: Family Office. Home market: global.
Description: Family office of Bill Gates
geography allows: Global, Japan, Indonesia, Thailand, Pakistan, Philippines, Bangladesh, Vietnam
instrument allows: Equity (direct)

[46] Siam Alpha Equity. Type: Asset Manager / Fund. Home market: Thailand.
Description: Siam Alpha Equity is the ultimate fund manager for Pacific Alpha Equity and direct fund manager of KTB VC fund and Siam Alpha One.
geography allows: Thailand
sector allows: Climate assets

[47] LeapFrog Investments. Type: Asset Manager / Fund. Home market: global.
Also known as: LeapFrog Investments.
geography allows: Bangladesh, Japan, Vietnam, Pakistan, Africa, Thailand, Indonesia, Philippines, India
instrument allows: Subordinated / mezzanine debt, Equity (direct)
sector allows: Commercial and industrial solar, Electric mobility, Battery swapping

[48] สหกรณ์เครดิตยูเนี่ยนตำบลเขาคอก จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai credit-union cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 3100000325608; based in Buri Ram. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[49] TOP Ventures. Type: Asset Manager / Fund. Home market: Thailand.
Description: TOP Ventures is the corporate venture arm of Thai Oil Public Company Limited. It invests in startups in the manufacturing technology industry. It was founded in 2019 and is based in Bangkok, Thailand.
geography allows: Thailand
sector allows: Climate assets

## TASK task_id: heldout_rag/1016

### USER
Capital-stack slot: Senior debt. Size: about USD 5.0 million. Country of the project: Vietnam.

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

[9] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[10] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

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

[14] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[15] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[16] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[17] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[18] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[19] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[20] M7-MFI (M7 Microfinance Institution). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: M7 Microfinance Institution.
geography allows: Vietnam
instrument allows: Senior debt
tenor_years allows: 0.5–2 (for Senior debt)

[21] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[22] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[23] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[24] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[25] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[26] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[27] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[28] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[29] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[30] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[31] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[32] Overlap Holdings. Type: Asset Manager / Fund. Home market: global.
Description: Connects startups with credit options and works with a broker-dealer on the debt side. Works with Apollo (takes 1% when brokering credit)
instrument allows: Senior debt
ticket_usd allows: –500000

[33] Top Corner Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt

[34] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[35] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[36] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[37] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[38] VPBank (Vietnam Prosperity Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Commercial JSB.
Description: Major listed JSCB; ranked among Vietnam's top 5 private banks by assets; strong SME and retail loan book; multiple DFI credit lines; charter capital VND 79,339.0B; HQ No. 89 Lang Ha Dong Da Hanoi
Mandate: Green/SME finance mandate under DFI credit lines; renewable energy; energy efficiency; women-owned SME
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Residential rooftop solar, Electric cars and fleets, Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go, Energy efficiency, Distributed and utility power

[39] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[40] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[41] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[42] 8090. Type: Asset Manager / Fund. Home market: global.
Description: Teams up with consultants and hard tech investors to connect startups with debt providers
instrument allows: Subordinated / mezzanine debt

[43] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[44] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[45] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[46] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[47] I Squared Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global infrastructure investment firm managing $40B+ in assets across diverse sectors.
geography allows: Global, Philippines, Indonesia, Thailand, Bangladesh, Pakistan, Japan, Vietnam
instrument allows: Senior debt
ticket_usd allows: 5000000–15000000

[48] CEP (Capital Aid for Employment of the Poor Microfinance Institution Limited). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: Capital Aid for Employment of the Poor Microfinance Institution Limited.
Description: SBV formally licensed MFI (License 1234/GP-HCM Oct 28 2016); based in HCMC; serves urban and peri-urban poor; one of Vietnam's largest MFIs by borrower count; charter capital VND 907.9B; HQ No. 14C Cach Mang Thang Tam District 1 HCMC
Mandate: Micro-enterprise credit; employment support; savings for urban poor households; group lending
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Electric cars and fleets, MSME equipment finance

[49] Foresight Group. Type: Asset Manager / Fund. Home market: global.
Description: Sustainability-focused investment manager
geography allows: Bangladesh, Vietnam
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 1000000–5000000
