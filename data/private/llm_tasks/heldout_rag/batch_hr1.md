# Batch hr1: 5 tasks from stage heldout_rag

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: heldout_rag/339

### USER
Capital-stack slot: Guarantee / credit enhancement. Size: about USD 2.5 million. Country of the project: Pakistan.

PROVIDER RECORDS
[0] InfraZamin Pakistan. Type: Credit Guarantor (non-DFI). Home market: Pakistan.
Also known as: Infra Zamin Pakistan Limited; Infrazamin.
Description: For-profit credit enhancement guarantee company providing partial credit guarantees for infrastructure and green finance projects in Pakistan; backed by PIDG, InfraCo Asia, GuarantCo and Karandaaz Pakistan; holds AAA/A1+ PACRA ratings | [from TARA-06228] Pakistan-based credit guarantee facility for infrastructure projects; created by PIDG's GuarantCo; active in Pakistan infrastructure financing.
Mandate: Partial credit guarantees for creditworthy infrastructure and green finance projects in Pakistan; addresses market failures in long-term local currency infrastructure financing; PKR 6.5 billion in guarantee approvals (2025); PKR 8.68 billion in private sector funds mobilized
currency allows: Pakistan local currency (PKR), Pakistan local currency (PKR) (for Guarantee / credit enhancement)
geography allows: Pakistan
geography only: Pakistan
instrument allows: Guarantee / credit enhancement
sector allows: Utility-scale renewables, Climate-sm

[1] National Credit Guarantee Company Limited. Type: Credit Guarantor (non-DFI). Home market: Pakistan.
Also known as: NCGCL.
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Guarantee / credit enhancement
sector allows: Energy efficiency, Climate-smart agriculture, MSME equipment finance, Distributed and utility power (for Guarantee / credit enhancement), Solar home systems / pay-as-you-go

[2] Credit Guarantee and Investment Facility (CGIF). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: CGIF.
Description: ADB trust fund established November 2010; funded by $700M in capital contributions from ADB; ASEAN member states; the People's Republic of China; Japan; and the Republic of Korea; provides local-currency bond guarantees to ASEAN+3 companies to facilitate access to regional bond markets.
Mandate: Local-currency bond guarantees for ASEAN+3 companies including Thai issuers; enables issuers to expand debt capital sources; raise funds in matching currencies and tenors; transcend sovereign ceilings for cross-border transactions; access new regional bond markets; Thailand cumulative guaranteed: $641M across 18 bond transactions (THB 28,867M in baht-denominated bonds; 2013–2024)
currency allows: Local currency (for Guarantee / credit enhancement), Thailand local currency (THB) (for Guarantee / credit enhancement)
currency only: Local currency (for Guarantee / credit enhancement)
geography allows: Philippines, Thailand, Indonesia, Cambodia, Vietnam, Japan

[3] Pakistan Microfinance Investment Company Limited (PMIC). Type: Apex / Wholesale Fund. Home market: Pakistan.
Also known as: PMIC.
Description: Pakistan's apex microfinance wholesale lender; on-lends to MFIs and microfinance banks; founded by PPAF and Karandaaz Pakistan with DFID/KfW support; also receives DFC guarantees.
Mandate: On-lending to MFIs for renewable energy, agri, livestock; 60%+ women borrowers
currency allows: Pakistan local currency (PKR) (for Guarantee / credit enhancement), Pakistan local currency (PKR), Euro
geography allows: Pakistan
instrument allows: Guarantee / credit enhancement, Grant / technical assistance, Senior debt, Debt, Equity (direct), Subordinated / mezzanine debt
sector allows: Solar home systems / pay-as-you-go, MSME equipment finance, Residential rooftop solar, Climate-smart agriculture, Consumer durable finance, Distributed and utility power

[4] JS Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistan's first GCF-accredited financial institution; implemented GCF-backed Pakistan Distributed Solar Project (SAP024, $54M); offers 'JS Smart Roshni' solar SME product
Mandate: Distributed solar PV for households, SMEs, agribusinesses across Pakistan; concessional financing via SBP scheme; GCF guarantee enables non-performing loan coverage
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Debt, Guarantee / credit enhancement
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Climate assets, Commercial and industrial solar, Residential rooftop solar, Solar home systems / pay-as-you-go
tenor_years allows: 1–3 (for Senior debt)

[5] ORIX LEASING PAKISTAN LIMITED. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Asset finance capability

[6] Fatima Gobi Ventures (Pvt) Limited. Type: Asset Manager / Fund. Home market: Pakistan.
Also known as: Pvt.
geography allows: Pakistan
instrument allows: Equity (direct)
sector allows: Consumer durable finance, Climate-smart agriculture
ticket_usd allows: 1000000–5000000 (for Equity (direct))

[7] Kashf Foundation. Type: Microfinance Institution (MFI). Home market: Pakistan.
Description: One of Pakistan's largest and oldest microfinance institutions; specializes in microcredit for women micro-entrepreneurs; backed by BII and Proparco; 797k+ active borrowers.
Mandate: Women micro-entrepreneurs; microcredit; micro-insurance; financial inclusion
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Debt, Insurance / reinsurance
sector allows: Climate-smart agriculture, Climate assets
tenor_years allows: 0.5–0.5 (for Senior debt)

[8] PAIR Investment Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Guarantee / credit enhancement, Senior debt
sector allows: Distributed and utility power, Climate-smart agriculture, MSME equipment finance, Utility-scale renewables

[9] MMBL (Mobilink Microfinance Bank / JazzCash). Type: Microfinance Institution (MFI). Home market: Pakistan.
Also known as: Mobilink Microfinance Bank / JazzCash.
Description: Microfinance bank and mobile financial services provider, part of Jazz/VEON group
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Residential rooftop solar, Solar irrigation / productive use, Climate-smart agriculture, Electric two-wheelers, Climate assets, Commercial and industrial solar, Consumer durable finance, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: 1–3 (for Senior debt)

[10] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Pakistan, Thailand, Indonesia, Bangladesh, Emerging markets, Philippines, Vietnam
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[11] Karandaaz Pakistan. Type: Bilateral Development Finance Institution. Home market: Pakistan.
Description: Not-for-profit financial inclusion organization funded by FCDO (UK) and Bill & Melinda Gates Foundation; promotes access to finance for underserved segments through commercial capital and digital finance
Mandate: Financial inclusion and digital financial services; funded by FCDO and Bill & Melinda Gates Foundation; also shareholder in PMIC and InfraZamin; promotes commercial capital for underserved segments
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Guarantee / credit enhancement, Debt, Equity (direct)
sector allows: Behind-the-meter storage, Climate-smart agriculture, Energy efficiency, Green buildings, Commercial and industrial solar, Electric mobility
ticket_usd allows: –5000000
Recorded deals: 2 in Pakistan (instrument unknown).

[12] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[13] BDC Capital. Type: Multilateral Development Bank (MDB). Home market: global.
Description: Canadian development bank
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 2000000–10000000

[14] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[15] i2i Venture Capital Fund I LP. Type: Asset Manager / Fund. Home market: Pakistan.
geography allows: Pakistan

[16] Bank of Punjab. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistani public-sector commercial bank; co-lender in 150MW Sukkur solar project alongside FMO and Faysal Bank (Feb 2021)
Mandate: Project finance for renewable energy; PKR-denominated local currency tranche
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt
sector allows: MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Residential rooftop solar, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go
tenor_years allows: –8 (for Senior debt)

[17] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[18] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[19] State Bank of Pakistan. Type: State-Owned / Policy Bank. Home market: Pakistan.
Description: Central bank of Pakistan; operates the SBP Financing Scheme for Renewable Energy (concessional refinance through banks/DFIs for solar and wind, incl. household/SME-scale) and prudentially regulates the microfinance-bank sector. CEFR Siem Reap participant.
currency allows: Local currency
geography allows: Pakistan
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Residential rooftop solar, Utility-scale renewables, Commercial and industrial solar, Climate-smart agriculture, Asset finance capability

[20] Lolc Microfinance Bank Limited (Pak Oman Microfinance Bank Limited). Type: Microfinance Institution (MFI). Home market: Pakistan.
Also known as: Pak Oman Microfinance Bank Limited.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, MSME equipment finance, Asset finance capability

[21] Zorays Solar Pakistan. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC firm; pioneer in net metering; offers solar financing via JS Bank at SBP scheme rate (6%, up to 60 installments); primary partner bank: JS Bank
Mandate: Net metering solar for residential and commercial; 6% markup, up to 60 months installments via JS Bank; JS Bank requires collateral (up to PKR 2.5M residential, PKR 10M commercial)
exclusion excludes: Financing does not cover battery costs; systems are net-metered only, No battery or hybrid system financing via the JS Bank channel
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Commercial and industrial solar, Residential rooftop solar
tenor_years allows: –5 (for Senior debt)

[22] House Building Finance Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar
tenor_years allows: 3–20 (for Senior debt)

[23] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[24] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[25] SME Leasing Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan
sector allows: MSME equipment finance

[26] Grays Leasing Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance

[27] Atlas Investment Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: DFI client: 1 transaction(s) with IFC (1996–1996); sectors: Financial Services.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Climate assets

[28] HBL Microfinance Bank Limited. Type: Microfinance Institution (MFI). Home market: Pakistan.
Also known as: HBL Microfinance Bank Limited (formerly The First Micro Finance Bank Ltd.).
Description: Pakistan's largest microfinance bank, formerly known as First MicroFinanceBank; subsidiary of HBL (Habib Bank Limited); serves low-income borrowers with a focus on rural and women borrowers.
Mandate: On-lending to microfinance borrowers; flood rehabilitation; rural/women MSMEs
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Solar home systems / pay-as-you-go, Climate assets, Solar irrigation / productive use, MSME equipment finance, Residential rooftop solar

[29] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[30] Bank Alfalah Limited. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: One of Pakistan's top commercial banks; Islamic and conventional banking; strong SME and green finance program; co-sponsored the Triconboston wind power consortium.
Mandate: SME access to finance; green banking; Islamic banking expansion; agri finance
geography allows: Pakistan
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Commercial and industrial solar, Electric two-wheelers, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Consumer durable finance
tenor_years allows: 3–10 (for Senior debt), –5, –12

[31] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[32] Capchase. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Working capital solutions
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 250000–5000000

[33] Credit Guarantee Schemes administered by the Bank of Tanzania (ECGS and SME-CGS). Type: Credit Guarantor (non-DFI). Home market: Tanzania.
Also known as: ECGS and SME-CGS.
Description: Two government credit guarantee schemes run by the Bank of Tanzania on behalf of the Government: Export Credit Guarantee Scheme (ECGS, est. July 2002) and SME Credit Guarantee Scheme (SME-CGS, est. Sept 2005). Not separate legal entities. Government is transforming them into an independent, jointly state/private-owned Credit Guarantee Corporation (draft regulations out for comment to 2 June 2026). Regulator-administered, so flag for dedup/human review.
Mandate: BoT page: ECGS guarantees up to 75% of principal on loans repayable within one year (earlier BoT/press text: 50% for longer facilities); SME-CGS guarantees up to 50% on loans from TZS 50 million to TZS 1.0 billion; borrower must be a registered, majority Tanzanian-owned business; all BoT-registered banks and financial institutions may participate.
currency allows: Tanzania local currency (TZS) (for Guarantee / credit enhancement)
geography allow

[34] Pak Brunei Investment Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Guarantee / credit enhancement, Senior debt
sector allows: Asset finance capability

[35] Invest Capital Investment Bank Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan

[36] SME Foundation (Govt Guarantee Window). Type: Credit Guarantor (non-DFI). Home market: Bangladesh.
Also known as: Govt Guarantee Window.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance

[37] First Capital Investments Limited. Type: Asset Manager / Fund. Home market: Pakistan.
geography allows: Pakistan

[38] First Fidelity Leasing Modaraba. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan
sector allows: MSME equipment finance

[39] NRSP Microfinance Bank Limited. Type: Microfinance Institution (MFI). Home market: Pakistan.
Also known as: NRSP Bank Limited.
Description: One of Pakistan's largest microfinance banks; transformed from NRSP (National Rural Support Programme), the country's largest rural development NGO; majority rural/agri focus.
Mandate: Microfinance for rural/agri borrowers; women financial inclusion; flood-resilient lending
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Equity (direct), Guarantee / credit enhancement, Senior debt
sector allows: Solar home systems / pay-as-you-go, MSME equipment finance, Climate assets, Residential rooftop solar, Climate-smart agriculture, Mini-grids, Commercial and industrial solar, Solar irrigation / productive use, Distributed and utility power
tenor_years allows: 0.25–5 (for Debt)

[40] Thai Credit Guarantee Corporation (TCG). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: TCG.
Description: State-owned credit guarantee corporation under Thailand's Ministry of Finance; established under the Small Industry Credit Guarantee Corporation Act B.E. 2534 (1991); enables SMEs and nano-finance borrowers to access bank credit by providing government-backed loan guarantees to participating financial institutions.
Mandate: Portfolio Guarantee Scheme (PGS) for SME bank loans; Quick Big Win guarantee program (THB 50,000M limit); EV pickup truck guarantee covering both combustion and electric pickups; nano-finance guarantee covering 70+ lenders supervised by Bank of Thailand; risk-based guarantee fees; SMEs must be registered Thai enterprises
currency allows: Thailand local currency (THB)
exclusion excludes: No credit guarantees for leasing companies unless financial institutions hold more than 50% of the shares
geography allows: Thailand
instrument allows: Guarantee / credit enhancement
sector allows: Distributed and utility power, MSME equipment finance, 

[41] InfraCo Asia. Type: Bilateral Development Finance Institution. Home market: Pakistan.
Description: PIDG's project development solution operating across 12 Asian countries including Pakistan; supports early-stage infrastructure projects; shareholder in InfraZamin Pakistan
Mandate: Early-stage infrastructure project development in 12 Asian countries; PIDG member; active in Pakistan as shareholder of InfraZamin Pakistan
geography allows: Pakistan, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, Africa, South Asia, ASEAN, Asia
instrument allows: Senior debt, Equity (direct), Grant / technical assistance
sector allows: Behind-the-meter storage, Distributed and utility power, Solar irrigation / productive use, Clean cooking, Solar home systems / pay-as-you-go, Electric mobility, Mini-grids, Utility-scale renewables
ticket_usd allows: 5000000–25000000 (for Equity (direct))
Recorded deals: 1 in Pakistan (instrument unknown).

[42] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[43] Lendable. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Emerging markets debt provider
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Global, Vietnam, Emerging markets, Thailand
instrument allows: Debt, Subordinated / mezzanine debt

[44] Primus Leasing Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
geography allows: Pakistan
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance

[45] Saudi Pak Industrial and Agricultural Investment Company (SAPICO). Type: Non-Bank Financial Institution (NBFI). Home market: Pakistan.
Also known as: SAPICO.
Description: Development financial institution jointly sponsored by the Kingdom of Saudi Arabia and Government of Pakistan; provides project financing, working capital, term finance certificates and leasing for industrial and agro-based projects
Mandate: Project financing, working capital loans, term finance certificates and leasing for industrial and agriculture-based projects in Pakistan; promotes investment with high value addition and export potential; total assets PKR 52,529 million (Dec 2025)
geography allows: Pakistan
instrument allows: Senior debt, Guarantee / credit enhancement, Equity (direct)
sector allows: Asset finance capability, Climate-smart agriculture, MSME equipment finance

[46] Trinity Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Equipment and venture debt provider
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–100000000

[47] Agricultural Guarantee Fund Pool (AGFP). Type: Credit Guarantor (non-DFI). Home market: Philippines.
Also known as: AGFP.
exclusion excludes: Guarantee does not cover fraud on the part of the participating lending institution
geography allows: Philippines
instrument allows: Guarantee / credit enhancement
sector allows: Climate-smart agriculture

[48] Standard Chartered Bank Pakistan Limited (SCBPL). Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Also known as: Pakistan; SCBPL; Standard Chartered Bank (Pakistan) Limited.
Description: Pakistani subsidiary of Standard Chartered PLC; leading trade finance and corporate bank in Pakistan; multiple IFC risk-participation facilities.
Mandate: Trade and working capital finance to Pakistani corporates and SME supply chains
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Climate assets
tenor_years allows: 1–5 (for Senior debt)

[49] United Nations Capital Development Fund (UNCDF). Type: Multilateral Development Bank (MDB). Home market: global.
Also known as: UNCDF.
Description: UN agency supporting financial inclusion in LDCs; operates in multiple TARA markets but is multilateral donor, not categorizable.
currency allows: Local currency
geography allows: Vietnam, Thailand, Bangladesh, Indonesia, Pakistan, Philippines
instrument allows: Senior debt, Grant / technical assistance, Guarantee / credit enhancement
sector allows: Distributed and utility power, Clean cooking
tenor_years allows: 10–15
ticket_usd allows: 200000–5000000, 500000–7000000, 250000–5000000

## TASK task_id: heldout_rag/180

### USER
Capital-stack slot: Guarantee / credit enhancement. Size: about USD 10.0 million. Country of the project: Thailand.

PROVIDER RECORDS
[0] Credit Guarantee and Investment Facility (CGIF). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: CGIF.
Description: ADB trust fund established November 2010; funded by $700M in capital contributions from ADB; ASEAN member states; the People's Republic of China; Japan; and the Republic of Korea; provides local-currency bond guarantees to ASEAN+3 companies to facilitate access to regional bond markets.
Mandate: Local-currency bond guarantees for ASEAN+3 companies including Thai issuers; enables issuers to expand debt capital sources; raise funds in matching currencies and tenors; transcend sovereign ceilings for cross-border transactions; access new regional bond markets; Thailand cumulative guaranteed: $641M across 18 bond transactions (THB 28,867M in baht-denominated bonds; 2013–2024)
currency allows: Local currency (for Guarantee / credit enhancement), Thailand local currency (THB) (for Guarantee / credit enhancement)
currency only: Local currency (for Guarantee / credit enhancement)
geography allows: Philippines, Thailand, Indonesia, Cambodia, Vietnam, Japan

[1] Thai Credit Guarantee Corporation (TCG). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: TCG.
Description: State-owned credit guarantee corporation under Thailand's Ministry of Finance; established under the Small Industry Credit Guarantee Corporation Act B.E. 2534 (1991); enables SMEs and nano-finance borrowers to access bank credit by providing government-backed loan guarantees to participating financial institutions.
Mandate: Portfolio Guarantee Scheme (PGS) for SME bank loans; Quick Big Win guarantee program (THB 50,000M limit); EV pickup truck guarantee covering both combustion and electric pickups; nano-finance guarantee covering 70+ lenders supervised by Bank of Thailand; risk-based guarantee fees; SMEs must be registered Thai enterprises
currency allows: Thailand local currency (THB)
exclusion excludes: No credit guarantees for leasing companies unless financial institutions hold more than 50% of the shares
geography allows: Thailand
instrument allows: Guarantee / credit enhancement
sector allows: Distributed and utility power, MSME equipment finance, 

[2] Summit Capital Leasing. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
currency allows: Thailand local currency (THB)
geography allows: Thailand
sector allows: Climate assets, MSME equipment finance, Motorcycle finance (any drivetrain)

[3] Honda Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric mobility
tenor_years allows: 1.5–4

[4] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[5] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[6] National Credit Guarantee Agency (NaCGA). Type: Credit Guarantor (non-DFI). Home market: Thailand.
Also known as: NaCGA.
Description: Cabinet-approved (August 13, 2024) agency to overhaul Thailand's credit guarantee system; planned to provide loan guarantees and financial advisory to SMEs and non-bank financial institutions; in active legislation drafting as of early 2025 by Ministry of Finance and Bank of Thailand; expected to operate as a government-supervised legal entity without being classified as a government institution or state enterprise. No operational website found; www.nacga.or.th does not resolve.
Mandate: Planned mandate: provide loan guarantees to financial and non-bank financial institutions; offer guaranteed securities and financial advisory services; develop a credit risk database for expedited SME credit access; assess credit risk from data verification through individual risk scoring; fee calculation; and guarantee certificate issuance; revenue from government contributions; lender fees; and applicant fees
geography allows: Thailand
instrument allows: Guarantee / 

[7] N-VEST Venture. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: Thailand
sector allows: Climate assets

[8] สหกรณ์ออมทรัพย์สันนิบาตสหกรณ์แห่งประเทศไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai savings cooperative (other form) registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1010002125381; based in Bangkok. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[9] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[10] Muangthai Capital Public Company Limited. Type: Microfinance Institution (MFI). Home market: Thailand.
Also known as: Muangthai Capital PCL (MTC).
Description: Non-bank financial institution providing nano finance, P-Loan, motorcycle hire-purchase, land title and vehicle title loans; 3.5M customers with ~8,000+ branches nationwide; BOT-supervised; serves farmers, daily wage earners, and laborers
Mandate: BOT personal loan under supervision for non-bank; nano finance; motorcycle hire-purchase; targets financial inclusion for underserved
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: MSME equipment finance, Consumer durable finance, Motorcycle finance (any drivetrain), Climate-smart agriculture
tenor_years allows: –6

[11] Export-Import Bank of Thailand. Type: State-Owned / Policy Bank. Home market: Thailand.
Also known as: Export-Import Bank of Thailand (EXIM Thailand).
Description: State-owned development finance institution (EXIM Thailand) mandated to support Thai exporters and importers through trade finance and related services.
Mandate: TARA-pilot-TH
currency allows: Thailand local currency (THB)
geography allows: Cambodia, Vietnam, Thailand
instrument allows: Insurance / reinsurance, Guarantee / credit enhancement, Senior debt
sector allows: Commercial and industrial solar, Electric buses, Climate assets, Utility-scale renewables, Distributed and utility power, Electric mobility, Electric cars and fleets
tenor_years allows: –10 (for Senior debt), –5 (for Senior debt)
ticket_usd only: –4000000 (for Senior debt)

[12] สหกรณ์ออมทรัพย์พนักงานการไฟฟ้าส่วนภูมิภาค จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai state-enterprise savings cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1020001825379; based in Bangkok. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[13] สหกรณ์ออมทรัพย์ครูชลบุรี จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai teachers' savings cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 2000000125044; based in Chon Buri. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[14] BDC Capital. Type: Multilateral Development Bank (MDB). Home market: global.
Description: Canadian development bank
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 2000000–10000000

[15] AEON Thana Sinsap (Thailand) Public Company Limited. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
Description: Consumer finance subsidiary of AEON Financial Group (Japan); provides credit cards, personal loans (One Loan, Happy Loan), auto loans, insurance products, and installment financing with 0% interest programs up to 24 months; SET listed (AEONTS)
Mandate: Personal loan and auto loan; BOT-supervised non-bank; credit card, cash advance, and installment financing
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Consumer durable finance, Motorcycle finance (any drivetrain)

[16] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[17] สหกรณ์ออมทรัพย์กลุ่มเกษตรไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai savings cooperative (other form) registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 6000000125569; based in Nakhon Sawan. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[18] ชุมนุมสหกรณ์เครดิตยูเนี่ยนส่วนกลาง จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai provincial savings-cooperative federation registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1020001925369; based in Bangkok. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[19] สหกรณ์เครดิตยูเนี่ยนตำบลเขาคอก จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai credit-union cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 3100000325608; based in Buri Ram. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[20] Asia Sermkij Leasing Public Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: Asia Sermkij Leasing PCL (ASK).
Description: Hire-purchase and personal loan company established 1984 by Bangkok Bank; provides automobile hire-purchase (new/used), personal loans, and floor plan financing for dealerships; SET listed (ASK); total assets ~THB 61.3 billion (~USD 1.75B)
Mandate: Automobile hire-purchase; personal loan and floor plan financing; BOT-supervised non-bank; vehicle collateral lending
geography allows: Thailand
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Climate assets, Commercial and industrial solar, Asset finance capability

[21] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[22] ชุมนุมสหกรณ์อิสลามแห่งประเทศไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai national savings-cooperative federation registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 9000000225552; based in Songkhla. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[23] Finnfund. Type: Bilateral Development Finance Institution. Home market: global.
Description: Finnish development financier | Finnish development finance company promoting sustainable economic growth | Total Annual Commitments: ~€300-500 million | Cli Fi Commitments: ~€150-250 million
currency allows: Local currency
geography allows: Vietnam, Asia, Thailand, Indonesia, Philippines, Bangladesh, Pakistan, Global
instrument allows: Equity (direct), Debt, Senior debt, Subordinated / mezzanine debt
instrument excludes: Grant / technical assistance
sector allows: Electric mobility, Clean cooking, Mini-grids, Energy efficiency, Solar home systems / pay-as-you-go
tenor_years allows: 5–15 (for Senior debt)
Recorded deals: 5 in Indonesia (instrument unknown); 3 in Thailand (instrument unknown); 2 in Thailand (Equity (direct)); 1 in Vietnam (instrument unknown); 1 in Indonesia (Senior debt); 1 in Vietnam (Senior debt).

[24] Decathlon Capital Partners. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Revenue-based financing provider
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–12000000

[25] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[26] สหกรณ์เครดิตยูเนี่ยนโนนนารายณ์ จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai credit-union cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 3200000125559; based in Surin. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[27] SME Development Bank (SME D Bank). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: SME D Bank.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: MSME equipment finance, Energy efficiency, Climate assets, Climate-smart agriculture, Electric mobility
tenor_years allows: –10 (for Senior debt), –2 (for Senior debt)

[28] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[29] Arun Plus (PTT) / On-ion. Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: PTT.
geography allows: Thailand
instrument allows: Equity (direct)
sector allows: Electric two-wheelers, Battery swapping, EV charging

[30] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[31] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[32] Ho Chi Minh City Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund established by HCMC People's Committee under Decree 34/2018/ND-CP; provides credit guarantees to SMEs with viable projects but insufficient collateral; non-profit; state charter capital VND 100B+
Mandate: Credit guarantee for SMEs in HCMC: 20%+ owner equity required; viable business plan; priority sectors; non-profit guarantee vehicle under Decree 34/2018/ND-CP
currency only: Vietnam local currency (VND) (for Guarantee / credit enhancement)
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[33] SCB 10X. Type: Asset Manager / Fund. Home market: Thailand.
Also known as: SCB 10X / SCBX.
Description: SCB 10X operates as the technology investment arm of SCBX Group, focusing on value creation through thinking and innovation in the financial services industry. The company provides venture capital investments, operates tech labs, and conducts research and development to explore innovations. SCB 10X serves the fintech, blockchain, and AI sectors, investing in startups to drive growth. It was founded in 2020 and is based in Bangkok, Thailand.
geography allows: Thailand, Vietnam, Philippines, Indonesia
sector allows: Climate assets

[34] ชุมนุมสหกรณ์เครดิตยูเนี่ยนแห่งประเทศไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai national credit-union federation registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1020000525223; based in Bangkok. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[35] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[36] Capchase. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Working capital solutions
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 250000–5000000

[37] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[38] Mercedes-Benz Leasing (Thailand). Type: Strategic Corporate / Captive Finance. Home market: Thailand.
Also known as: Thailand.
geography allows: Thailand
instrument allows: Insurance / reinsurance, Debt
sector allows: Motorcycle finance (any drivetrain), Asset finance capability, Electric cars and fleets
tenor_years allows: 3–6 (for Debt), 1–6 (for Debt)

[39] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[40] CircularIT Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Focus on circular economy and sustainability
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[41] ชุมนุมสหกรณ์ออมทรัพย์สาธารณสุขไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai group-specific savings-cooperative federation registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1200000125531; based in Nonthaburi. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[42] ชุมนุมสหกรณ์ออมทรัพย์ครูไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai group-specific savings-cooperative federation registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 4200000125534; based in Nonthaburi. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[43] Krungsri Auto (Ayudhya Capital Auto Lease). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: Ayudhya Capital Auto Lease; Krungsri Auto (Bank of Ayudhya) — EV / New Car HP.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: Electric cars and fleets, Electric two-wheelers, Asset finance capability, Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance
tenor_years allows: 1–7 (for Senior debt)

[44] สหกรณ์ออมทรัพย์การไฟฟ้าฝ่ายผลิตแห่งประเทศไทย จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai state-enterprise savings cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 1200000125225; based in Nonthaburi. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[45] สหกรณ์เครดิตยูเนี่ยนบ้านตะกรบ จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai credit-union cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 8400000425302; based in Surat Thani. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[46] Da Nang Credit Guarantee Fund for SMEs. Type: Credit Guarantor (non-DFI). Home market: Vietnam.
Description: Provincial credit guarantee fund under Da Nang People's Committee; Decree 34/2018/ND-CP; SME guarantee
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement)
geography allows: Vietnam
instrument allows: Guarantee / credit enhancement

[47] 10 Bridge Capital. Type: Asset Manager / Fund. Home market: Thailand.
Description: 10 Bridge Capital focuses on investment management, targeting small to medium-sized enterprises and mid-market companies across various sectors. The company offers financial investment services, including supply chain financing solutions and equity investments, to foster growth in its portfolio companies. It primarily serves sectors such as aerospace, wellness, restaurant, pharmaceuticals, manufacturing, elderly care, and industrial components. It was founded in 2016 and is based in Bangkok, Thailand.
geography allows: Thailand
sector allows: Climate assets

[48] สหกรณ์เครดิตยูเนี่ยนบ้านหลวง จำกัด. Type: Rural / Community Bank. Home market: Thailand.
Description: Thai credit-union cooperative registered with the Cooperative Promotion Department (CPD) under the Cooperative Societies Act; CPD registration no. 4100000425501; based in Udon Thani. Member-owned savings and credit institution; operating status per CPD. CPD cooperative directory (ทำเนียบสหกรณ์), BE 2567 / CE 2024 edition, fetched 2026-07-29.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets

[49] Restoration Seed Capital Facility (RSCF). Type: Apex / Wholesale Fund. Home market: global.
Also known as: RSCF.
Description: UN-implemented facility for FLR fund development; German-funded; covers Southeast Asia including multiple TARA markets.
geography allows: Indonesia, Vietnam, Philippines, Thailand

## TASK task_id: heldout_rag/221

### USER
Capital-stack slot: Debt. Size: about USD 150.0 million. Country of the project: Vietnam.

PROVIDER RECORDS
[0] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[1] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[2] Home Credit Vietnam. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets, Electric two-wheelers
tenor_years allows: 0.5–3 (for Senior debt)

[3] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[4] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[5] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[6] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[7] Techcombank (Vietnam Technological and Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Techcombank; Vietnam Technological and Commercial JSB.
Description: Listed JSCB; Vietnam's leading private bank by profit; digital banking leader; significant Masan Group relationship; charter capital VND 35,225B; HQ No. 191 Ba Trieu Hai Ba Trung Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Electric cars and fleets, Motorcycle finance (any drivetrain), MSME equipment finance, Utility-scale renewables, Electric mobility
tenor_years allows: –8 (for Senior debt)

[8] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[9] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[10] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[11] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[12] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[13] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[14] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[15] FE Credit. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Consumer durable finance, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate assets
tenor_years allows: 0.5–3

[16] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[17] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[18] Vietcombank Financial Leasing Company Limited (VCBL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VCBL.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance

[19] VINASHIN Finance Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company affiliated with VINASHIN (Vietnam Shipbuilding Industry Group); equipment and asset leasing; charter capital VND 300B; HQ No. 120 Hang Trong Hoan Kiem Hanoi
geography allows: Vietnam
sector allows: Asset finance capability, MSME equipment finance, Climate assets

[20] F88. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[21] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

[22] Hercules Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: One of the largest venture debt providers
geography allows: Global
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 20000000–250000000

[23] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[24] CEP (Capital Aid for Employment of the Poor Microfinance Institution Limited). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: Capital Aid for Employment of the Poor Microfinance Institution Limited.
Description: SBV formally licensed MFI (License 1234/GP-HCM Oct 28 2016); based in HCMC; serves urban and peri-urban poor; one of Vietnam's largest MFIs by borrower count; charter capital VND 907.9B; HQ No. 14C Cach Mang Thang Tam District 1 HCMC
Mandate: Micro-enterprise credit; employment support; savings for urban poor households; group lending
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Electric cars and fleets, MSME equipment finance

[25] 8090. Type: Asset Manager / Fund. Home market: global.
Description: Teams up with consultants and hard tech investors to connect startups with debt providers
instrument allows: Subordinated / mezzanine debt

[26] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[27] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[28] VCB Leasing Company Limited (Vietcombank Leasing). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: Vietcombank Leasing.
Description: Financial leasing subsidiary of Vietcombank; equipment and asset leasing; charter capital VND 500B; HQ 25T1 N05 Hoang Dao Thuy Trung Hoa Cau Giay Hanoi
geography allows: Vietnam
sector allows: MSME equipment finance, Asset finance capability, Climate assets

[29] AIIB (Asian Infrastructure Investment Bank). Type: Multilateral Development Bank (MDB). Home market: Vietnam.
Also known as: AIIB; Asian Infrastructure Investment Bank.
Description: China-initiated multilateral development bank focused on infrastructure development | Total Annual Commitments: ~$6-8 billion | Cli Fi Commitments: ~$4-6 billion
geography allows: Indonesia, Vietnam, Bangladesh, Thailand, Pakistan, Japan, Asia, Philippines, India
instrument allows: Senior debt
sector allows: Utility-scale renewables, Electric buses, MSME equipment finance, Electric cars and fleets, Electric mobility
ticket_usd allows: sweet spot; prefers not to exceed 30% of a financing [stated preference, not a limit]

[30] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[31] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[32] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[33] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Philippines, Thailand, Vietnam, Japan, Indonesia
instrument allows: Equity (direct)
sector allows: Electric mobility

[34] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[35] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[36] Ho Chi Minh City Development Bank (HDBank). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: HDBank; HDBank (Ho Chi Minh City Development Commercial JSB); HO CHI MINH CITY Development Joint; HO CHI MINH CITY Development Joint Stock Commercial BANK; HO CHI MINH CITY Developmentjoint Stock Commercial BANK; Ho Chi Minh City Development Commercial JSB.
Description: Listed JSCB; pioneer in international green bond issuance; $100M internationally placed green bond; charter capital VND 29,076.0B; HQ 25bis Nguyen Thi Minh Khai District 1 HCMC | [from TARA-02940] DFI client: 1 transaction(s) with FMO; sectors: Financial Services. | [from TARA-02941] DFI client: 4 transaction(s) with BII, DEG, IFC (2021–2024); sectors: Financial Services.
Mandate: Green bond proceeds: renewable energy; energy efficiency; EVs; green buildings
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency, MSME equipment finance, Green buildings, Electric mobility, Commercial and industrial solar, Distributed and utility power, Electric two-wheelers, Consu

[37] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[38] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[39] BDC Capital. Type: Multilateral Development Bank (MDB). Home market: global.
Description: Canadian development bank
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 2000000–10000000

[40] MB Bank (Military Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: MB Bank (Military Bank); Military Commercial JSB.
Description: Listed JSCB; military-linked; growing fintech and insurance subsidiary ecosystem; IFC Alliance for Green Commercial Banks member; charter capital VND 52,140.0B; HQ No. 18 Le Van Luong Cau Giay Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, MSME equipment finance, Climate assets, Electric cars and fleets, Residential rooftop solar, Electric two-wheelers
tenor_years allows: –8 (for Senior debt)

[41] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[42] VPBank (Vietnam Prosperity Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Commercial JSB.
Description: Major listed JSCB; ranked among Vietnam's top 5 private banks by assets; strong SME and retail loan book; multiple DFI credit lines; charter capital VND 79,339.0B; HQ No. 89 Lang Ha Dong Da Hanoi
Mandate: Green/SME finance mandate under DFI credit lines; renewable energy; energy efficiency; women-owned SME
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Residential rooftop solar, Electric cars and fleets, Climate-smart agriculture, Climate assets, Solar home systems / pay-as-you-go, Energy efficiency, Distributed and utility power

[43] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[44] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[45] VietinBank (Vietnam Joint Stock Commercial Bank for Industry and Trade). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Joint Stock Commercial Bank for Industry and Trade.
Description: State-controlled JSCB; listed on HOSE; one of Vietnam's four largest banks; industrial and trade finance; charter capital VND 53,699.9B; HQ No. 108 Tran Hung Dao Hoan Kiem Hanoi | [from TARA-03086] DFI client: 1 transaction(s) with IFC (2010–2010); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[46] BIG Capital. Type: Family Office. Home market: Vietnam.
Description: BIG Capital is an investment firm owned by Vu Quang Hoi, the founder of Bitexco.
geography allows: Vietnam

[47] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[48] I Squared Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global infrastructure investment firm managing $40B+ in assets across diverse sectors.
geography allows: Global, Philippines, Indonesia, Thailand, Bangladesh, Pakistan, Japan, Vietnam
instrument allows: Senior debt
ticket_usd allows: 5000000–15000000

[49] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

## TASK task_id: heldout_rag/269

### USER
Capital-stack slot: Debt. Size: about USD 39.0 million. Country of the project: Vietnam.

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

[2] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[3] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[4] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[5] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[6] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[7] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[8] SHB Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Consumer finance subsidiary of SHB Bank; personal loans
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Consumer durable finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: 0.5–3 (for Senior debt)

[9] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[10] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[11] Techcombank (Vietnam Technological and Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Techcombank; Vietnam Technological and Commercial JSB.
Description: Listed JSCB; Vietnam's leading private bank by profit; digital banking leader; significant Masan Group relationship; charter capital VND 35,225B; HQ No. 191 Ba Trieu Hai Ba Trung Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Electric cars and fleets, Motorcycle finance (any drivetrain), MSME equipment finance, Utility-scale renewables, Electric mobility
tenor_years allows: –8 (for Senior debt)

[12] Vietnam Bank for Social Policies (VBSP). Type: Apex / Wholesale Fund. Home market: Vietnam.
Also known as: VBSP.
Description: State-owned policy bank; non-profit; mandated for poverty reduction and social policy lending; largest microfinance provider in Asia by volume; wholesale/entrusted lender to mass organizations (VWU VNFU) and PCF network; $15.7B outstanding portfolio as of Dec 2024; charter capital VND 24,270.5B; HQ 169 Linh Duong Hoang Mai Hanoi
Mandate: State-mandated non-profit policy lending: poverty reduction; social housing; education loans; clean water and sanitation; production lending; SME employment credit; entrusted lending to mass organizations and PCF network
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Green buildings, Climate assets, Climate-smart agriculture
tenor_years only: –10, 15–25
ticket_usd only: –4300

[13] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[14] Hercules Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: One of the largest venture debt providers
geography allows: Global
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 20000000–250000000

[15] FE Credit. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Consumer durable finance, Electric two-wheelers, Motorcycle finance (any drivetrain), Climate assets
tenor_years allows: 0.5–3

[16] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[17] Mirae Asset Finance. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
sector allows: Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance, Residential rooftop solar, Electric two-wheelers, Electric cars and fleets, Solar home systems / pay-as-you-go
tenor_years allows: –4 (for Senior debt)

[18] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[19] F88. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[20] Vietcombank Financial Leasing Company Limited (VCBL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VCBL.
geography allows: Vietnam
sector allows: Motorcycle finance (any drivetrain), Climate assets, MSME equipment finance

[21] VINASHIN Finance Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company affiliated with VINASHIN (Vietnam Shipbuilding Industry Group); equipment and asset leasing; charter capital VND 300B; HQ No. 120 Hang Trong Hoan Kiem Hanoi
geography allows: Vietnam
sector allows: Asset finance capability, MSME equipment finance, Climate assets

[22] Vietnam – VEPF. Type: Asset Manager / Fund. Home market: Vietnam.
Description: State green fund
exclusion excludes: Does not lend to projects already benefiting from interest subsidies under other government policies
geography allows: Vietnam
instrument allows: Senior debt, Grant / technical assistance
sector allows: Distributed and utility power, Utility-scale renewables, Energy efficiency, Commercial and industrial solar
tenor_years allows: –10 (for Senior debt)
tenor_years only: –10 (for Senior debt)

[23] CEP (Capital Aid for Employment of the Poor Microfinance Institution Limited). Type: Microfinance Institution (MFI). Home market: Vietnam.
Also known as: Capital Aid for Employment of the Poor Microfinance Institution Limited.
Description: SBV formally licensed MFI (License 1234/GP-HCM Oct 28 2016); based in HCMC; serves urban and peri-urban poor; one of Vietnam's largest MFIs by borrower count; charter capital VND 907.9B; HQ No. 14C Cach Mang Thang Tam District 1 HCMC
Mandate: Micro-enterprise credit; employment support; savings for urban poor households; group lending
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Electric cars and fleets, MSME equipment finance

[24] VCB Leasing Company Limited (Vietcombank Leasing). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: Vietcombank Leasing.
Description: Financial leasing subsidiary of Vietcombank; equipment and asset leasing; charter capital VND 500B; HQ 25T1 N05 Hoang Dao Thuy Trung Hoa Cau Giay Hanoi
geography allows: Vietnam
sector allows: MSME equipment finance, Asset finance capability, Climate assets

[25] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[26] 8090. Type: Asset Manager / Fund. Home market: global.
Description: Teams up with consultants and hard tech investors to connect startups with debt providers
instrument allows: Subordinated / mezzanine debt

[27] Home Credit Vietnam Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Subsidiary of Home Credit Group (PPF Group Czech); consumer finance specializing in POS financing; strong rural and tier-2/3 city presence
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Electric two-wheelers, Motorcycle finance (any drivetrain), Consumer durable finance, Climate assets

[28] Toyota Financial Services Vietnam Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Captive auto finance subsidiary of Toyota; vehicle financing for Toyota and Lexus buyers in Vietnam
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[29] AIIB (Asian Infrastructure Investment Bank). Type: Multilateral Development Bank (MDB). Home market: Vietnam.
Also known as: AIIB; Asian Infrastructure Investment Bank.
Description: China-initiated multilateral development bank focused on infrastructure development | Total Annual Commitments: ~$6-8 billion | Cli Fi Commitments: ~$4-6 billion
geography allows: Indonesia, Vietnam, Bangladesh, Thailand, Pakistan, Japan, Asia, Philippines, India
instrument allows: Senior debt
sector allows: Utility-scale renewables, Electric buses, MSME equipment finance, Electric cars and fleets, Electric mobility
ticket_usd allows: sweet spot; prefers not to exceed 30% of a financing [stated preference, not a limit]

[30] BIG Capital. Type: Family Office. Home market: Vietnam.
Description: BIG Capital is an investment firm owned by Vu Quang Hoi, the founder of Bitexco.
geography allows: Vietnam

[31] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[32] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[33] Viet Capital Securities (VIETCAP). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: VIETCAP.
geography allows: Vietnam
sector allows: Climate assets

[34] Eastspring Investments Vietnam (Eastspring Vietnam). Type: Insurance Company. Home market: Vietnam.
Also known as: Eastspring Vietnam.
Description: Vietnam asset management subsidiary of Eastspring Investments (Prudential plc affiliate); institutional investor in BIDV green bond; fund management for institutional and retail clients
currency allows: Vietnam local currency (VND) (for Senior debt)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Energy efficiency

[35] BDC Capital. Type: Multilateral Development Bank (MDB). Home market: global.
Description: Canadian development bank
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 2000000–10000000

[36] VietinBank (Vietnam Joint Stock Commercial Bank for Industry and Trade). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Joint Stock Commercial Bank for Industry and Trade.
Description: State-controlled JSCB; listed on HOSE; one of Vietnam's four largest banks; industrial and trade finance; charter capital VND 53,699.9B; HQ No. 108 Tran Hung Dao Hoan Kiem Hanoi | [from TARA-03086] DFI client: 1 transaction(s) with IFC (2010–2010); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[37] Schmidt Futures. Type: Foundation / Philanthropy. Home market: global.
Description: Climate focused foundation
geography allows: Vietnam, Indonesia
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[38] VIB (Vietnam International Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam International Commercial JSB.
Description: Listed JSCB; auto finance and retail strength; charter capital VND 25,368.0B; HQ Sailing Tower No. 111A Pasteur District 1 HCMC
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets, Asset finance capability, Motorcycle finance (any drivetrain)
tenor_years allows: –8 (for Senior debt)

[39] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[40] 3Twelve Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: 3Twelve Capital invests, advises, and incubates crypto companies, with a focus on defi, gamefi, and infrastructure.
geography allows: Vietnam

[41] Capital S. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Capital S is an investor.
geography allows: Vietnam

[42] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[43] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[44] MB Bank (Military Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: MB Bank (Military Bank); Military Commercial JSB.
Description: Listed JSCB; military-linked; growing fintech and insurance subsidiary ecosystem; IFC Alliance for Green Commercial Banks member; charter capital VND 52,140.0B; HQ No. 18 Le Van Luong Cau Giay Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, MSME equipment finance, Climate assets, Electric cars and fleets, Residential rooftop solar, Electric two-wheelers
tenor_years allows: –8 (for Senior debt)

[45] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Philippines, Thailand, Vietnam, Japan, Indonesia
instrument allows: Equity (direct)
sector allows: Electric mobility

[46] Holdstation. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Holdstation is a company focused on decentralized finance, providing a self-custodial wallet and trading services within the cryptocurrency sector. The company offers a Web3 wallet for storing, swapping, and managing tokens and NFTs, as well as a Perpetual DEX that allows users to trade a variety of assets with high leverage. Holdstation's services are tailored for users in the decentralized finance industry. It was founded in 2022 and is based in Ho Chi Minh City, Vietnam.
geography allows: Vietnam

[47] Viettel Money (Viettel Group). Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Also known as: Viettel Group.
Description: Digital financial services arm of Viettel Group (Vietnam's largest telco; state-owned); mobile money platform with 10M+ registered users; financial inclusion through digital channels; formerly ViettelPay
Mandate: Digital financial inclusion via mobile money; micro-transactions; distribution of financial services in underserved rural areas via Viettel's nationwide network
geography allows: Vietnam

[48] Humble Growth. Type: Asset Manager / Fund. Home market: global.
Description: Consumer and CPG specialist
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 1000000–50000000

[49] Vale Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate VC
geography allows: Indonesia, Vietnam
instrument allows: Equity (direct)

## TASK task_id: heldout_rag/1077

### USER
Capital-stack slot: Senior debt. Size: about USD 30.0 million. Country of the project: Bangladesh.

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

[3] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[4] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[5] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[6] Islami Bank Bangladesh PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Residential rooftop solar, Climate assets, Solar home systems / pay-as-you-go
tenor_years only: –3 (for Senior debt)

[7] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[8] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[9] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[10] IPDC Finance PLC. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Bangladesh's oldest and top-ranked private non-bank financial institution (NBFI) established 1981; ranked #1 sustainable NBFI by Bangladesh Bank for 3 consecutive years (2022-2024); green and sustainable finance leader
Mandate: Bangladesh Bank green bond policy eligible sector lender; BDT 89.1B total assets (2024); sustainable finance mandate aligned to Paris Agreement and UNFCCC INDCs; Bangladesh Bank Sustainability Rating #1 NBFI 2022-2024
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate-smart agriculture, Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, Asset finance capability, Distributed and utility power

[11] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[12] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[13] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[14] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[15] Agrani Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Mini-grids, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), Solar irrigation / productive use, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Clean cooking, Energy efficiency, Utility-scale renewables, Climate assets

[16] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[17] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[18] International Bank for Reconstruction and Development (IBRD). Type: Multilateral Development Bank (MDB). Home market: global.
Also known as: IBRD.
Description: IBRD is the World Bank's sovereign lending institution.
currency allows: Hard currency (for Senior debt)
geography allows: Philippines, Vietnam, Pakistan, Indonesia, Thailand, Bangladesh, Japan
instrument allows: Senior debt
tenor_years only: –35 (for Senior debt)

[19] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[20] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[21] Bank Asia PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[22] Bangladesh Development Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, Climate-smart agriculture, Distributed and utility power, MSME equipment finance

[23] Prime Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Climate-smart agriculture, Distributed and utility power, Climate assets, Energy efficiency

[24] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[25] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[26] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Energy efficiency, Solar home systems / pay-as-you-go, Residential rooftop solar, Solar irrigation / productive use, Distributed and utility power, Commercial and industrial solar, Climate-smart agriculture, MSME equipment finance, Climate assets
tenor_years only: 3–

[27] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[28] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Mini-grids, Solar irrigation / productive use, Consumer durable finance, Solar home systems / pay-as-you-go, MSME equipment finance, Climate-smart agriculture, Commercial and industrial solar
tenor_years allows: 1–3 (for Senior debt)

[29] IDLC Finance PLC. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt, Equity (direct)
sector allows: Motorcycle finance (any drivetrain), Utility-scale renewables, Green buildings, Energy efficiency, Climate-smart agriculture, Climate assets

[30] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[31] House Building Finance Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar
tenor_years allows: 3–20 (for Senior debt)

[32] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[33] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[34] Phoenix Finance and Investments Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Leading non-banking financial institution in Bangladesh offering diverse financing solutions including auto loans, home loans, SME loans, corporate loans, and personal loans; 30-year operating history; 9 branches nationally
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[35] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[36] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[37] Bank Alfalah Limited. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: One of Pakistan's top commercial banks; Islamic and conventional banking; strong SME and green finance program; co-sponsored the Triconboston wind power consortium.
Mandate: SME access to finance; green banking; Islamic banking expansion; agri finance
geography allows: Pakistan
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Commercial and industrial solar, Electric two-wheelers, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets, Consumer durable finance
tenor_years allows: 3–10 (for Senior debt), –5, –12

[38] Upper90. Type: Asset Manager / Fund. Home market: global.
Description: Hybrid investment firm providing tailored debt and equity to technology startups with predictable revenue | Uses data to provide asset-backed credit facilities to technology companies with positive unit economics
instrument allows: Subordinated / mezzanine debt, Senior debt

[39] ACTIAM-FMO SME Finance Fund I. Type: Apex / Wholesale Fund. Home market: global.
Description: Joint FMO-ACTIAM blended finance SME fund; covers emerging markets including TARA regions.
currency allows: Local currency (for Senior debt)
geography allows: Emerging markets, Thailand, Bangladesh, Indonesia, Pakistan, Philippines, Vietnam
instrument allows: Debt, Senior debt
tenor_years only: –3 (for Senior debt)

[40] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[41] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[42] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[43] Top Corner Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt

[44] Capchase. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Working capital solutions
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 250000–5000000

[45] United Commercial Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Climate-smart agriculture, Green buildings

[46] Pubali Bank Limited. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
Description: One of Bangladesh's oldest and largest private commercial banks; BII investee for climate finance 2022; broad retail and SME lending network.
Mandate: Climate-aligned lending; SME finance
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Energy efficiency, Distributed and utility power, Climate assets, Green buildings, Climate-smart agriculture

[47] EBO Cooperative Savings and Credit Society Limited. Type: Rural / Community Bank. Home market: Uganda.
currency allows: Uganda local currency (UGX)
geography allows: Uganda
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Solar home systems / pay-as-you-go, Residential rooftop solar, Commercial and industrial solar, MSME equipment finance, Clean cooking
tenor_years allows: –5 (for Senior debt)

[48] City Bank PLC. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Also known as: City Bank.
Description: Private commercial bank established 1983; ranked #1 in Bangladesh Bank Sustainability Rating 2024 among all banks; disbursed BDT 3336 crore in Green Finance and BDT 40234 crore in Sustainable Finance in 2024
Mandate: Bangladesh Bank Sustainability Rating #1 2024; disbursed BDT 3336 crore in Green Finance and BDT 40234 crore in Sustainable Finance in 2024 far exceeding Bangladesh Bank targets
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Commercial and industrial solar, Energy efficiency, Distributed and utility power, Electric mobility, Electric two-wheelers, Green buildings, Motorcycle finance (any drivetrain), Climate-smart agriculture, MSME equipment finance, Electric cars and fleets
tenor_years allows: 24+ months on bike loan [originator profile from tracker, not interview; retail loan] (for Debt)
ticket_usd allows: up to BDT 10 lac per bike loan (BDT, not converted) [originator pr

[49] Foresight Group. Type: Asset Manager / Fund. Home market: global.
Description: Sustainability-focused investment manager
geography allows: Bangladesh, Vietnam
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 1000000–5000000
