# Batch cr2: 3 tasks from stage casestudy

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: casestudy/solshare/rag/1

### USER
Capital-stack slot: Debt. Size: about USD 1.2 million. Tenor: 2 years. Country of the project: Bangladesh. Sector: Electric three-wheelers, EV charging, Commercial and industrial solar.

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

[5] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[6] ADB Ventures. Type: Asset Manager / Fund. Home market: Philippines.
exclusion excludes: Public sector or sovereign entities are not eligible; only private sector companies are supported
geography allows: Indonesia, Asia, ASEAN, South Asia, Bangladesh, Thailand, Philippines, Japan, Vietnam, Pakistan
instrument allows: Grant / technical assistance, Equity (direct), Subordinated / mezzanine debt
sector allows: Electric cars and fleets, Energy efficiency, Climate-smart agriculture, Clean cooking, Electric three-wheelers, Behind-the-meter storage, Electric mobility, Distributed and utility power, Electric two-wheelers, Battery swapping
ticket_usd allows: –4000000
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Vietnam (Subordinated / mezzanine debt).

[7] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[8] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[9] Mitsui & Co.. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Major Japanese sogo shosha with diversified investments across energy transition infrastructure and SE Asia operations; invests in distributed energy platforms and energy access projects in Asia Pacific.
Mandate: Energy transition and distributed energy investment mandate; Asia Pacific infrastructure; energy access investments aligned with SE Asia development goals; Mitsui & Co. Ventures for startup co-investments
exclusion excludes: No new interests in thermal coal mines, No new coal-fired power projects
geography allows: Bangladesh, Global, Indonesia, Asia, Thailand, Vietnam, Philippines, Japan
instrument allows: Senior debt, Equity (direct), Fund investment (LP commitment)
sector allows: Electric buses, Motorcycle finance (any drivetrain), Utility-scale renewables, Distributed and utility power, MSME equipment finance, Commercial and industrial solar, Electric cars and fleets
Recorded deals: 1 in Japan (Fund investment (LP commitment)); 1 in Japan (Equity (direct)).

[10] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[11] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[12] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[13] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Commercial and industrial solar, MSME equipment finance, Climate-smart agriculture, Solar home systems / pay-as-you-go, Mini-grids, Solar irrigation / productive use, Consumer durable finance
tenor_years allows: 1–3 (for Senior debt)

[14] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[15] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[16] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[17] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[18] Nizam Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan solar EPC developer and 25% equity partner in 150MW Sukkur solar project; offers commercial solar with multiple bank financing partners (JS Bank, Meezan, Faysal, Alfalah)
Mandate: Solar EPC + financing facilitation for commercial and SME customers; bank-partnered installment programs; utility-scale project equity
geography allows: Pakistan
instrument allows: Equity (direct), Debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar, Mini-grids, MSME equipment finance, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage

[19] Reon Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistan's largest solar EPC company (500MW+ installed); offers PPA and Energy-as-a-Service models for commercial/industrial customers
Mandate: Long-term PPA (10-15 years) for C&I solar; BESS integration; telecom tower energy; industrial sector (textile exporters seeking tariffs below PKR 15/unit)
geography allows: Bangladesh, Pakistan
sector allows: Commercial and industrial solar, Behind-the-meter storage, Mini-grids, EV charging
tenor_years allows: 10–15

[20] Lendable Asset Management LLC. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Philippines, Uganda, India, South Asia, Africa, Vietnam, Indonesia, Bangladesh
instrument allows: Debt
sector allows: Electric cars and fleets, Clean cooking, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go, MSME equipment finance, Electric three-wheelers, Commercial and industrial solar, Consumer durable finance, Electric two-wheelers

[21] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[22] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement), Local currency, Local currency (for Guarantee / credit enhancement), Hard currency
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: Vietnam, Indonesia, Pakistan, Philippines, Bangladesh, Africa, South Asia, ASEAN
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Subordinated / mezzanine debt, Guarantee / credit enhancement, works through standalone onshore guarantee companies it invests in and sits on the boards of, Insurance / reinsurance, Debt
sector allows: Climate-smart agriculture, broad infrastructure, Electri

[23] Beximco Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Bangladesh's largest private sector conglomerate; issued Bangladesh's first-ever private sector Green Sukuk Al Istisna'a (BDT 30 billion) in 2021 to finance two solar power plants (200 MW Teesta Solar and Korotoa Solar) and textile expansion
Mandate: Issued BDT 30B Green Sukuk Al Istisna'a (2021); 50% privately placed; 25% to shareholders; 25% public IPO; 9% base return; 5-year tenure; conversion rights to equity; proceeds for Teesta Solar (200MW) and Korotoa Solar power plants plus textile machinery
geography allows: Bangladesh
sector allows: Utility-scale renewables, Climate assets

[24] Mitsubishi Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's largest and most diversified sogo shosha (trading house); deploys equity and structured capital across energy transition including solar power development SE Asia grid infrastructure and distributed energy; has an established energy transition investment arm.
Mandate: Energy transition investment mandate; solar and wind power development across Asia; SE Asia distributed energy and infrastructure; EV value chain investments; Mitsubishi Innovation Center for open innovation
exclusion excludes: Will not develop any new coal-fired power generation projects in general
geography allows: Asia, Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Commercial and industrial solar, Battery swapping, Electric mobility, Utility-scale renewables
Recorded deals: 3 in Japan (Equity (direct)); 1 in Philippines (Equity (direct)); 1 in Thailand (Equity (direct)).

[25] JS Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistan's first GCF-accredited financial institution; implemented GCF-backed Pakistan Distributed Solar Project (SAP024, $54M); offers 'JS Smart Roshni' solar SME product
Mandate: Distributed solar PV for households, SMEs, agribusinesses across Pakistan; concessional financing via SBP scheme; GCF guarantee enables non-performing loan coverage
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Guarantee / credit enhancement, Debt
sector allows: Climate assets, Electric two-wheelers, Climate-smart agriculture, Solar home systems / pay-as-you-go, Residential rooftop solar, Commercial and industrial solar, MSME equipment finance, Motorcycle finance (any drivetrain), Solar irrigation / productive use
tenor_years allows: 1–3 (for Senior debt)

[26] Startup Bangladesh Limited (govt-backed VC). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: govt-backed VC.
geography allows: Bangladesh
instrument allows: Equity (direct), Fund investment (LP commitment), Grant / technical assistance
sector allows: Electric cars and fleets, Distributed and utility power, Climate-smart agriculture
Recorded deals: 1 in Bangladesh (Equity (direct)); 1 in Bangladesh (Grant / technical assistance).

[27] Segue Sustainable Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Principal investment firm providing development capital for renewable energy projects and enabling infrastructure.
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[28] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Japan, Indonesia, Philippines, Thailand, Vietnam
instrument allows: Equity (direct)
sector allows: Electric mobility

[29] Mitsubishi HC Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi HC Capital operates as a financial services company. It focuses on leasing, asset management and other financial solutions. The company offers services including leasing, environmental services, real estate services, asset management, private finance initiative (PFI) projects, overseas expansion support, and intermediary distribution business. It was founded in 1971 and is based in Tokyo, Japan.
geography allows: Thailand, Japan, Pakistan, Vietnam, Bangladesh, Indonesia, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Asset finance capability, Electric cars and fleets, Energy efficiency, Commercial and industrial solar, Climate assets, EV charging, Green buildings, MSME equipment finance, Motorcycle finance (any drivetrain), Behind-the-meter storage

[30] Mitsubishi HC Capital Trust Corporation. Type: Non-Bank Financial Institution (NBFI). Home market: Japan.
Description: Trust and equipment leasing arm of Mitsubishi HC Capital; serves as trustee in solar project green bond structures (trust ABS/ABL); GX Assessment Lease program for renewable energy assets.
Mandate: Trustee and structured finance for solar project green bonds; GX Assessment Lease program (leasing renewable energy assets to corporate clients); confirmed green bond issuer in Ministry of Environment portal
geography allows: Japan, Global
instrument allows: Senior debt
sector allows: Utility-scale renewables

[31] PT. Solar Kita Teknologi. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Indonesian residential and commercial solar panel system provider offering on-grid, hybrid and off-grid solutions with real-time monitoring via mobile app. 5025 MWh total production.
Mandate: Residential solar installation and financing; B2C and B2B solar PV systems
geography allows: Indonesia
instrument allows: Debt
sector allows: Commercial and industrial solar, Distributed and utility power, Residential rooftop solar
tenor_years allows: 0.25–3, 1–5

[32] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[33] Renewable Energy Performance Platform 2 (REPP 2.0). Type: Apex / Wholesale Fund. Home market: global.
Also known as: REPP; REPP 2; REPP 2.0.
Description: Blended-finance platform approved by the Green Climate Fund in October 2023 (FP222) with USD 50m of GCF financing and USD 200m co-financing (USD 250m total), implemented by accredited entity Camco Management Limited and under implementation, estimated completion December 2044.
Mandate: Blended finance for small-scale renewable energy in nine sub-Saharan countries: Cameroon, DR Congo, Lesotho, Madagascar, Malawi, Niger, Nigeria, Sierra Leone, Zambia.
geography allows: Kenya

[34] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[35] Sumitomo Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: One of Japan's five major trading houses (sogo shosha); issued green bonds in 2025; major renewable energy developer in SE Asia including power projects in Philippines Indonesia Thailand Vietnam.
Mandate: Issues green bonds for renewable energy and sustainability projects; develops solar and wind power projects across SE Asia; energy transition mandate as sogo shosha
exclusion excludes: No further investment in thermal coal mine development projects, No new coal-fired power generation business (IPP or EPC)
geography allows: Japan, Singapore, Africa, Global, Asia, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Utility-scale renewables, Commercial and industrial solar, Energy efficiency, Solar home systems / pay-as-you-go, Mini-grids, Green buildings
Recorded deals: 1 in Japan (Equity (direct)); 1 in Vietnam (Equity (direct)).

[36] Global Sustainable Future. Type: Asset Manager / Fund. Home market: global.
Description: Focus on energy and mobility investments
geography allows: Thailand, Japan, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Distributed and utility power
ticket_usd allows: 50000–100000

[37] Panasonic Holdings Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's diversified electronics and energy conglomerate; major global manufacturer of solar panels and lithium-ion batteries (including Tesla partnership); EV battery supply chain through Panasonic Energy; Panasonic Homes (ZEH/solar homes).
Mandate: Solar panel manufacturing; EV battery production (Panasonic Energy); ZEH smart home energy systems (Panasonic Homes); energy storage systems; strategic investment in energy transition hardware ecosystem
geography allows: Global, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan
instrument allows: Equity (direct)
sector allows: Climate assets

[38] Meezan Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistan's largest Islamic bank offering Shariah-compliant solar panel financing under SBP Renewable Energy Scheme
Mandate: Shariah-compliant solar financing for residential and SME customers; system 1kW-1MW; tenure up to 5 years; 6% p.a. markup under SBP scheme
currency allows: Pakistan local currency (PKR)
exclusion excludes: Does not finance batteries under Meezan Solar
geography allows: Pakistan
instrument allows: Senior debt, Debt
sector allows: Climate-smart agriculture, Residential rooftop solar, Motorcycle finance (any drivetrain), Commercial and industrial solar, Solar home systems / pay-as-you-go, Electric two-wheelers, Consumer durable finance, Climate assets
tenor_years allows: 1–5

[39] Faysal Bank. Type: Commercial Bank (Private Domestic). Home market: Pakistan.
Description: Pakistani Islamic bank offering 'Faysal Islami Solar Ease' under Diminishing Musharakah; also co-financed Scatec/Nizam Energy 150MW Sukkur solar project
Mandate: Retail: 4KW-50KW solar, PKR 100K-10M, KIBOR+3%, Diminishing Musharakah, cities Karachi/Lahore/Islamabad/Rawalpindi. Utility: PKR-denominated project finance co-lender alongside FMO.
currency allows: Pakistan local currency (PKR)
geography allows: Pakistan
instrument allows: Senior debt, Debt
sector allows: Electric two-wheelers, Commercial and industrial solar, Behind-the-meter storage, Solar home systems / pay-as-you-go, MSME equipment finance, Motorcycle finance (any drivetrain), Residential rooftop solar, Consumer durable finance, Utility-scale renewables, Distributed and utility power, Climate ass
tenor_years allows: 1–7 (for Debt)

[40] Premier Energy. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC and developer; listed as authorized channel for SBP solar financing (PKR 500K-10M); solar financing page references SBP scheme
Mandate: PKR 500K-10M solar financing facilitation under SBP scheme
geography allows: Pakistan

[41] SBEnergy Corp. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: SoftBank Group's renewable energy subsidiary; Japan's leading private solar and wind developer; develops and operates large-scale solar farms across Japan and SE Asia; captive financing arm for SoftBank Group's energy transition investments.
Mandate: Japan's largest private solar developer (part of SoftBank Vision Fund ecosystem); develops utility-scale solar and wind in Japan; SE Asia energy transition ambitions; captive project finance for SoftBank Group renewable portfolio
geography allows: Indonesia, Thailand, Vietnam, Asia, Japan, Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables

[42] ORIX Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's leading diversified financial services and investment company; major renewable energy project owner/operator with ~826MW domestic solar capacity; issues green bonds for solar development; virtual PPA (FIP) program launched May 2024.
Mandate: Owns/operates approximately 237 solar and energy storage facilities (826MW total capacity as of March 2025); issues green bonds for renewable energy development; launched virtual PPA initiative using FIP program May 2024; ORIX green bond proceeds fund solar power generation business
exclusion excludes: No investing or lending involving controversial weapons (cluster munitions, antipersonnel landmines, chemical, biological, depleted uranium, nuclear weapons, firearms)
geography allows: Thailand, Japan, Indonesia, Philippines, Global, Asia, Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, MSME equipment finance, EV charging, Consumer durabl

[43] Scatec Solar Bangladesh B.V.. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Bangladesh
sector allows: Utility-scale renewables

[44] Fortescue Energy Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm focusing on industrial decarbonization
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 2000000–8000000

[45] Electrum. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Gojek-TBS EV joint venture — Indonesia's #1 electric motorcycle brand with 350+ battery swap stations. Offers in-house EV financing from Rp 45000/day. 10000+ active users.
Mandate: EV financing and battery swap network; captive finance for electric motorcycle fleet; Gojek driver programme
currency allows: Indonesia local currency (IDR)
geography allows: Indonesia
sector allows: MSME equipment finance, Battery swapping, Electric two-wheelers, Electric cars and fleets

[46] Microsoft Climate Innovation Fund. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: $1B fund for climate tech
geography allows: Bangladesh, Thailand, Pakistan, Vietnam, Japan, Philippines, Indonesia
instrument allows: Equity (direct), Senior debt

[47] Nari Maitree. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-governmental organization; listed in CAMPE NGO directory for Bangladesh; referenced as an IDCOL solar partner but scope of IDCOL engagement not confirmed from primary source
Mandate: IDCOL SHS partner organization
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go

[48] Aboitiz Equity Ventures / AboitizPower. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, Battery swapping, Electric two-wheelers, Solar home systems / pay-as-you-go, Asset finance capability
tenor_years allows: –5

[49] K4 Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: K4 Ventures is the corporate venture capital arm of Kansai Electric Power Company. It invests in areas such as energy storage, mobility, AI, IoT, big data, and robotics.
geography allows: Japan
instrument allows: Equity (direct)
instrument excludes: Debt
sector allows: Residential rooftop solar, Electric three-wheelers, Climate assets, Electric buses, EV charging, Electric cars and fleets, Electric mobility, Solar home systems / pay-as-you-go

## TASK task_id: casestudy/xsolar/rag/0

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


PROVIDER RECORDS
[0] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[1] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[2] ORIX Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's leading diversified financial services and investment company; major renewable energy project owner/operator with ~826MW domestic solar capacity; issues green bonds for solar development; virtual PPA (FIP) program launched May 2024.
Mandate: Owns/operates approximately 237 solar and energy storage facilities (826MW total capacity as of March 2025); issues green bonds for renewable energy development; launched virtual PPA initiative using FIP program May 2024; ORIX green bond proceeds fund solar power generation business
exclusion excludes: No investing or lending involving controversial weapons (cluster munitions, antipersonnel landmines, chemical, biological, depleted uranium, nuclear weapons, firearms)
geography allows: Thailand, Japan, Indonesia, Philippines, Global, Asia, Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, MSME equipment finance, EV charging, Consumer durabl

[3] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[4] Verdant Energy Vietnam Services Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Vietnam operating subsidiary of Verdant Energy (Singapore; A.P. Moller Capital-backed); issued Vietnam's first C&I solar green bond (2026); 58 MW C&I solar project pipeline
Mandate: C&I solar project development and green bond finance; 58 MW solar pipeline in Vietnam; proceeds to construct C&I solar projects; 15-year PIDG-guaranteed green bond
geography allows: Vietnam
sector allows: Climate assets, Commercial and industrial solar

[5] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[6] Global Sustainable Future. Type: Asset Manager / Fund. Home market: global.
Description: Focus on energy and mobility investments
geography allows: Thailand, Japan, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Distributed and utility power
ticket_usd allows: 50000–100000

[7] Fortescue Energy Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm focusing on industrial decarbonization
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 2000000–8000000

[8] Xurya Daya Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Rooftop solar ESCO offering zero upfront cost financing for residential and commercial solar installations across Indonesia. IFC-backed; B Corp and ISO certified.
Mandate: Distributed rooftop solar financing; zero upfront ESCO model; commercial and industrial clients; IFC partnership
geography allows: Indonesia
sector allows: Behind-the-meter storage, Commercial and industrial solar, MSME equipment finance, Mini-grids

[9] EVNFinance (EVN Finance Joint Stock Company). Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Also known as: EVN Finance Joint Stock Company.
Description: Finance company under Vietnam Electricity Group (EVN); Vietnam's inaugural internationally-verified green bond issuer (Oct 2022); primary in-market institution for solar rooftop and renewable energy loans to C&I and household customers | [from TARA-02912] DFI client: 3 transaction(s) with BIO, FMO; sectors: Financial Services.
Mandate: Solar rooftop and ground-mounted solar project lending for C&I and household customers; green bond framework aligned to Green Bond Principles; longer-term loans enabled by GuarantCo guarantee
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Commercial and industrial solar, Residential rooftop solar, MSME equipment finance, Distributed and utility power, Utility-scale renewables

[10] Sky Solar Holdings, Ltd.. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Solar developer with regional operations in SE Asia; invests in utility-scale solar projects.
geography allows: Thailand, Philippines, Vietnam

[11] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[12] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar irrigation / productive use, Commercial and industrial solar, Climate-smart agriculture, Utility-scale renewables, MSME equipment finance, Energy efficiency, Climate assets, Solar home systems / pay-as-you-go, Distributed and utility power, Residential rooftop solar
tenor_years only: 3–

[13] DOE GGRF+. Type: Apex / Wholesale Fund. Home market: global.
Description: $27 billion U.S. federal program funding clean energy and climate projects to reduce greenhouse gas emissions
instrument allows: Senior debt, Grant / technical assistance

[14] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[15] Microsoft Climate Innovation Fund. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: $1B fund for climate tech
geography allows: Bangladesh, Thailand, Pakistan, Vietnam, Japan, Philippines, Indonesia
instrument allows: Equity (direct), Senior debt

[16] Zorays Solar Pakistan. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC firm; pioneer in net metering; offers solar financing via JS Bank at SBP scheme rate (6%, up to 60 installments); primary partner bank: JS Bank
Mandate: Net metering solar for residential and commercial; 6% markup, up to 60 months installments via JS Bank; JS Bank requires collateral (up to PKR 2.5M residential, PKR 10M commercial)
exclusion excludes: No battery or hybrid system financing via the JS Bank channel, Financing does not cover battery costs; systems are net-metered only
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Residential rooftop solar, Commercial and industrial solar
tenor_years allows: –5 (for Senior debt)

[17] Overlap Holdings. Type: Asset Manager / Fund. Home market: global.
Description: Connects startups with credit options and works with a broker-dealer on the debt side. Works with Apollo (takes 1% when brokering credit)
instrument allows: Senior debt
ticket_usd allows: –500000

[18] Orion Infrastructure Capital. Type: Asset Manager / Fund. Home market: global.
Description: OIC Credit Opportunities Fund IV focusing on sustainable infrastructure
instrument allows: Senior debt

[19] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[20] SEACEF (Southeast Asia Clean Energy Facility) / Clime Capital. Type: Asset Manager / Fund. Home market: global.
Also known as: Southeast Asia Clean Energy Facility.
Description: Singapore-based blended-finance facility managed by Clime Capital Management. SEACEF II reached final close at USD 175M in 2024, deploying early-stage high-risk capital to renewable energy platforms, distributed energy, energy efficiency, e-mobility and grid management across Vietnam, Indonesia and the Philippines. Portfolio includes Mober (PH, EV logistics, USD 6M, 2024) and Nami Distributed Energy (VN, C&I rooftop solar, USD 10M, 2024). Featured on Tara Climate Foundation's Sustainable Finance page.
geography allows: Philippines, Indonesia, Vietnam, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Electric mobility, Commercial and industrial solar, Energy efficiency, Distributed and utility power, Utility-scale renewables, Electric cars and fleets, Behind-the-meter storage
ticket_usd allows: –10000000 (for Senior debt), 6800000–10000000 (for Equity (direct))
Recorded deals: 2 in Philippi

[21] Quantum Energy Partners. Type: Asset Manager / Fund. Home market: global.
Description: Energy transition investor
geography allows: Vietnam, Indonesia
instrument allows: Senior debt
ticket_usd allows: 20000000–300000000

[22] Columbia Lake Partners. Type: Asset Manager / Fund. Home market: global.
Description: Growth debt provider for technology companies
ticket_usd allows: 5000000–25000000

[23] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[24] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement), Local currency, Local currency (for Guarantee / credit enhancement), Hard currency
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: Vietnam, Indonesia, Pakistan, Philippines, Bangladesh, Africa, South Asia, ASEAN
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Subordinated / mezzanine debt, Guarantee / credit enhancement, works through standalone onshore guarantee companies it invests in and sits on the boards of, Insurance / reinsurance, Debt
sector allows: Climate-smart agriculture, broad infrastructure, Electri

[25] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[26] SunSeed. Type: Asset Manager / Fund. Home market: global.
Description: Investment fund providing innovative capital solutions for emerging climate infrastructure companies. Recently launched credit fund focused on structured finance for climate projects
geography allows: Vietnam, Indonesia
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 5000000–20000000

[27] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[28] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[29] SBEnergy Corp. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: SoftBank Group's renewable energy subsidiary; Japan's leading private solar and wind developer; develops and operates large-scale solar farms across Japan and SE Asia; captive financing arm for SoftBank Group's energy transition investments.
Mandate: Japan's largest private solar developer (part of SoftBank Vision Fund ecosystem); develops utility-scale solar and wind in Japan; SE Asia energy transition ambitions; captive project finance for SoftBank Group renewable portfolio
geography allows: Indonesia, Thailand, Vietnam, Asia, Japan, Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables

[30] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[31] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[32] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[33] CircularIT Ventures. Type: Asset Manager / Fund. Home market: global.
Description: Focus on circular economy and sustainability
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[34] Candide Group. Type: Asset Manager / Fund. Home market: global.
Description: $48M impact-focused debt fund financing climate justice solutions for historically marginalized communities.
instrument allows: Subordinated / mezzanine debt, Senior debt

[35] Aboitiz Equity Ventures / AboitizPower. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, Battery swapping, Electric two-wheelers, Solar home systems / pay-as-you-go, Asset finance capability
tenor_years allows: –5

[36] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain)
tenor_years allows: 8–8 (for Senior debt)

[37] Equinor. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Energy company with investment capabilities
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Thailand, Vietnam, Japan, Global
instrument allows: Equity (direct)
ticket_usd allows: 10000000–500000000

[38] Schmidt Futures. Type: Foundation / Philanthropy. Home market: global.
Description: Climate focused foundation
geography allows: Vietnam, Indonesia
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 500000–2000000

[39] Segue Sustainable Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Principal investment firm providing development capital for renewable energy projects and enabling infrastructure.
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[40] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[41] Sustainable Asia Renewable Assets Pte. Ltd.. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[42] Supporting Vietnam’s Energy System And Renewable Energy Production. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[43] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Thailand, Philippines, Bangladesh, Pakistan, Indonesia, Cambodia
instrument allows: Grant / technical assistance, Equity (direct), Debt
sector allows: Behind-the-meter storage, Commercial and industrial solar, EV charging, Clean cooking, Electric cars and fleets, Climate-smart agriculture, Climate assets

[44] I Squared Capital. Type: Asset Manager / Fund. Home market: global.
Description: Global infrastructure investment firm managing $40B+ in assets across diverse sectors.
geography allows: Indonesia, Philippines, Bangladesh, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 5000000–15000000

[45] Celsius Industries. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech investor focused on energy and manufacturing
geography allows: Pakistan, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
ticket_usd allows: –5000000

[46] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[47] PT1. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech venture investor
instrument allows: Equity (direct)
ticket_usd allows: 500000–4000000

[48] ACEN Corporation. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: Ayala Group's renewable energy platform; issued maiden peso-denominated ASEAN Green Bonds of PHP 10 billion (8.6x oversubscribed) in September 2022 on PDEx to fund Philippine solar farms (San Marcelino, Arayat-Mexico, Cagayan). ACEN and parent ACEIC have raised an aggregate ~US$1.6 billion in Green Bonds since 2019.
geography allows: Indonesia, Philippines, Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables

[49] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Pakistan, Japan, Vietnam, Philippines, East Africa, Indonesia, Global, Thailand, Bangladesh, Africa
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

## TASK task_id: casestudy/xsolar/rag/1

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


PROVIDER RECORDS
[0] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Japan, Asia, India
instrument allows: Senior debt, Equity (direct), Debt, Subordinated / mezzanine debt
sector allows: Energy efficiency, Utility-scale renewables, Distributed and utility power

[1] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Vietnam, Philippines, Indonesia, Cambodia, Bangladesh
instrument allows: Debt
sector allows: Solar irrigation / productive use, Solar home systems / pay-as-you-go, Mini-grids, Climate-smart agriculture, MSME equipment finance, Clean cooking, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[2] ORIX Corporation. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Japan's leading diversified financial services and investment company; major renewable energy project owner/operator with ~826MW domestic solar capacity; issues green bonds for solar development; virtual PPA (FIP) program launched May 2024.
Mandate: Owns/operates approximately 237 solar and energy storage facilities (826MW total capacity as of March 2025); issues green bonds for renewable energy development; launched virtual PPA initiative using FIP program May 2024; ORIX green bond proceeds fund solar power generation business
exclusion excludes: No investing or lending involving controversial weapons (cluster munitions, antipersonnel landmines, chemical, biological, depleted uranium, nuclear weapons, firearms)
geography allows: Thailand, Japan, Indonesia, Philippines, Global, Asia, Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, MSME equipment finance, EV charging, Consumer durabl

[3] Sky Solar Holdings, Ltd.. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Solar developer with regional operations in SE Asia; invests in utility-scale solar projects.
geography allows: Thailand, Philippines, Vietnam

[4] Verdant Energy Vietnam Services Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Vietnam operating subsidiary of Verdant Energy (Singapore; A.P. Moller Capital-backed); issued Vietnam's first C&I solar green bond (2026); 58 MW C&I solar project pipeline
Mandate: C&I solar project development and green bond finance; 58 MW solar pipeline in Vietnam; proceeds to construct C&I solar projects; 15-year PIDG-guaranteed green bond
geography allows: Vietnam
sector allows: Climate assets, Commercial and industrial solar

[5] Xurya Daya Indonesia. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Rooftop solar ESCO offering zero upfront cost financing for residential and commercial solar installations across Indonesia. IFC-backed; B Corp and ISO certified.
Mandate: Distributed rooftop solar financing; zero upfront ESCO model; commercial and industrial clients; IFC partnership
geography allows: Indonesia
sector allows: Behind-the-meter storage, Commercial and industrial solar, MSME equipment finance, Mini-grids

[6] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 10000000–100000000

[7] Microsoft Climate Innovation Fund. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: $1B fund for climate tech
geography allows: Bangladesh, Thailand, Pakistan, Vietnam, Japan, Philippines, Indonesia
instrument allows: Equity (direct), Senior debt

[8] Simusolar. Type: Strategic Corporate / Captive Finance. Home market: Tanzania.
Description: Tanzania-headquartered solar distributor: 'distributing, financing, and servicing productive use equipment in East Africa' (customised solar water pumping systems for farmers); GOGLA member (Operator/Distributor B2C), CEO Marianne Walpert. | Own site (fetched 2026-10-09): founded 2016; mission 'Enabling prosperity through financed Productive Equipment Access'; products: surface and submersible solar water pumps and agricultural processing machines; sells via distributors. Site text now says customers 'across Uganda and beyond'.
geography allows: Uganda, East Africa, Tanzania
instrument allows: Debt
sector allows: Commercial and industrial solar, Climate-smart agriculture, Solar irrigation / productive use, MSME equipment finance, Solar home systems / pay-as-you-go
tenor_years allows: –1.83 (for Debt)

[9] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Solar irrigation / productive use, Commercial and industrial solar, Climate-smart agriculture, Utility-scale renewables, MSME equipment finance, Energy efficiency, Climate assets, Solar home systems / pay-as-you-go, Distributed and utility power, Residential rooftop solar
tenor_years only: 3–

[10] EVNFinance (EVN Finance Joint Stock Company). Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Also known as: EVN Finance Joint Stock Company.
Description: Finance company under Vietnam Electricity Group (EVN); Vietnam's inaugural internationally-verified green bond issuer (Oct 2022); primary in-market institution for solar rooftop and renewable energy loans to C&I and household customers | [from TARA-02912] DFI client: 3 transaction(s) with BIO, FMO; sectors: Financial Services.
Mandate: Solar rooftop and ground-mounted solar project lending for C&I and household customers; green bond framework aligned to Green Bond Principles; longer-term loans enabled by GuarantCo guarantee
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Commercial and industrial solar, Residential rooftop solar, MSME equipment finance, Distributed and utility power, Utility-scale renewables

[11] PT1. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech venture investor
instrument allows: Equity (direct)
ticket_usd allows: 500000–4000000

[12] Climate Investment Funds. Type: Apex / Wholesale Fund. Home market: global.
Description: One of largest climate finance mechanisms accelerating clean technology deployment | Total Annual Commitments: $12.5 billion (pledged) | Cli Fi Commitments: ~$2-3 billion (annual)
currency allows: Euro, Local currency (for Subordinated / mezzanine debt), Local currency (for Senior debt), US dollar
geography allows: Pakistan, Bangladesh, Global, Indonesia, Thailand, Vietnam, Japan, Emerging markets, Philippines
instrument allows: Senior debt, Equity (direct), Guarantee / credit enhancement, Grant / technical assistance
sector allows: Energy efficiency, Distributed and utility power, Electric mobility, Climate assets

[13] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Bangladesh, Vietnam
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

[14] SEACEF (Southeast Asia Clean Energy Facility) / Clime Capital. Type: Asset Manager / Fund. Home market: global.
Also known as: Southeast Asia Clean Energy Facility.
Description: Singapore-based blended-finance facility managed by Clime Capital Management. SEACEF II reached final close at USD 175M in 2024, deploying early-stage high-risk capital to renewable energy platforms, distributed energy, energy efficiency, e-mobility and grid management across Vietnam, Indonesia and the Philippines. Portfolio includes Mober (PH, EV logistics, USD 6M, 2024) and Nami Distributed Energy (VN, C&I rooftop solar, USD 10M, 2024). Featured on Tara Climate Foundation's Sustainable Finance page.
geography allows: Philippines, Indonesia, Vietnam, ASEAN
instrument allows: Equity (direct), Senior debt
sector allows: Electric mobility, Commercial and industrial solar, Energy efficiency, Distributed and utility power, Utility-scale renewables, Electric cars and fleets, Behind-the-meter storage
ticket_usd allows: –10000000 (for Senior debt), 6800000–10000000 (for Equity (direct))
Recorded deals: 2 in Philippi

[15] Global Sustainable Future. Type: Asset Manager / Fund. Home market: global.
Description: Focus on energy and mobility investments
geography allows: Thailand, Japan, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines
instrument allows: Senior debt
sector allows: Electric mobility, Distributed and utility power
ticket_usd allows: 50000–100000

[16] Scatec. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Norwegian renewable energy developer; 75% equity holder in 150MW Sukkur solar project (Pakistan); financial close Feb 2021, $100M total investment
Mandate: Utility-scale solar equity investment in emerging markets; 75% equity typical; project finance with DFI debt
geography allows: Emerging markets, Philippines, Pakistan, Vietnam, Thailand, Indonesia, Bangladesh
instrument allows: Equity (direct)
sector allows: Utility-scale renewables, Distributed and utility power

[17] DOE GGRF+. Type: Apex / Wholesale Fund. Home market: global.
Description: $27 billion U.S. federal program funding clean energy and climate projects to reduce greenhouse gas emissions
instrument allows: Senior debt, Grant / technical assistance

[18] Fortescue Energy Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm focusing on industrial decarbonization
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Senior debt
ticket_usd allows: 2000000–8000000

[19] Openspace Ventures. Type: Asset Manager / Fund. Home market: Philippines.
geography allows: ASEAN, Bangladesh, Philippines
instrument allows: Equity (direct), Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Electric two-wheelers, Distributed and utility power, Asset finance capability, Behind-the-meter storage, Motorcycle finance (any drivetrain)
Recorded deals: 2 in Bangladesh (Equity (direct)).

[20] Sustainable Asia Renewable Assets Pte. Ltd.. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with FMO; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[21] Zorays Solar Pakistan. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar EPC firm; pioneer in net metering; offers solar financing via JS Bank at SBP scheme rate (6%, up to 60 installments); primary partner bank: JS Bank
Mandate: Net metering solar for residential and commercial; 6% markup, up to 60 months installments via JS Bank; JS Bank requires collateral (up to PKR 2.5M residential, PKR 10M commercial)
exclusion excludes: No battery or hybrid system financing via the JS Bank channel, Financing does not cover battery costs; systems are net-metered only
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Residential rooftop solar, Commercial and industrial solar
tenor_years allows: –5 (for Senior debt)

[22] Aboitiz Equity Ventures / AboitizPower. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
geography allows: Philippines
sector allows: Commercial and industrial solar, Residential rooftop solar, Utility-scale renewables, Battery swapping, Electric two-wheelers, Solar home systems / pay-as-you-go, Asset finance capability
tenor_years allows: –5

[23] Atlas Solar Limited. Type: Strategic Corporate / Captive Finance. Home market: Pakistan.
Description: Pakistani solar IPP; 100MW solar PV project in Punjab; developed by Atlas Group (local Pakistani conglomerate); BII-financed project finance.
Mandate: Clean energy; solar power generation; local sponsor development
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Utility-scale renewables

[24] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Fund investment (LP commitment), Grant / technical assistance, Equity (direct), Senior debt
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[25] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Vietnam local currency (VND) (for Guarantee / credit enhancement), Local currency, Local currency (for Guarantee / credit enhancement), Hard currency
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: Vietnam, Indonesia, Pakistan, Philippines, Bangladesh, Africa, South Asia, ASEAN
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Subordinated / mezzanine debt, Guarantee / credit enhancement, works through standalone onshore guarantee companies it invests in and sits on the boards of, Insurance / reinsurance, Debt
sector allows: Climate-smart agriculture, broad infrastructure, Electri

[26] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[27] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[28] Supporting Vietnam’s Energy System And Renewable Energy Production. Type: Strategic Corporate / Captive Finance. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
geography allows: Vietnam
sector allows: Utility-scale renewables

[29] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Thailand, Philippines, Bangladesh, Pakistan, Indonesia, Cambodia
instrument allows: Grant / technical assistance, Equity (direct), Debt
sector allows: Behind-the-meter storage, Commercial and industrial solar, EV charging, Clean cooking, Electric cars and fleets, Climate-smart agriculture, Climate assets

[30] Uganda Energy Credit Capitalisation Company. Type: Apex / Wholesale Fund. Home market: Uganda.
Description: Government institution set up under the Companies Act as a company limited by guarantee (no share capital), operationalised 2009; shareholders: Ministry of Finance, Planning and Economic Development, Ministry of Energy and Mineral Development, Private Sector Foundation of Uganda. Administers the Uganda Energy Capitalisation Trust pooling government/development-partner resources. Typed Apex/Wholesale Fund (not Credit Guarantor) because its main instrument today is the Credit Support Facility: lines of credit through partner financial institutions for on-lending, plus results-based grants and TA.
Mandate: Main objective (Company Overview page): 'to provide financial, technical and other support for Renewable Energy Projects and Programmes'; set up as a Credit Support Institution working with financial institutions and development partners (https://www.ueccc.or.ug/about-ueccc/our-history/). Credit Support Facility (https://www.ueccc.or.ug/credit-support-facility/): lines of credit

[31] RE Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Swiss Corporate Venture Capital arm of Romande Energie, investing in cleantech and proptech startups to advance energy transition and climate solutions.
instrument allows: Equity (direct)
ticket_usd allows: –1000000

[32] Equinor. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Energy company with investment capabilities
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Thailand, Vietnam, Japan, Global
instrument allows: Equity (direct)
ticket_usd allows: 10000000–500000000

[33] SunSeed. Type: Asset Manager / Fund. Home market: global.
Description: Investment fund providing innovative capital solutions for emerging climate infrastructure companies. Recently launched credit fund focused on structured finance for climate projects
geography allows: Vietnam, Indonesia
instrument allows: Senior debt, Subordinated / mezzanine debt
ticket_usd allows: 5000000–20000000

[34] Lightrock. Type: Asset Manager / Fund. Home market: global.
Also known as: Lightrock.
Description: Climate impact focused growth investor
geography allows: Emerging markets, India, Vietnam
instrument allows: Equity (direct), Debt
sector allows: Climate assets, Asset finance capability
ticket_usd allows: 10000000–40000000

[35] Gravity Climate Fund. Type: Asset Manager / Fund. Home market: global.
Description: Israeli early-stage VC investing in climate tech
instrument allows: Equity (direct)
ticket_usd allows: 3000000–9300000

[36] Quantum Energy Partners. Type: Asset Manager / Fund. Home market: global.
Description: Energy transition investor
geography allows: Vietnam, Indonesia
instrument allows: Senior debt
ticket_usd allows: 20000000–300000000

[37] Overlap Holdings. Type: Asset Manager / Fund. Home market: global.
Description: Connects startups with credit options and works with a broker-dealer on the debt side. Works with Apollo (takes 1% when brokering credit)
instrument allows: Senior debt
ticket_usd allows: –500000

[38] Hamamatsu Photonics Corporate Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Hamamatsu Photonics Corporate Venture Capital, part of Hamamatsu Photonics (浜松ホトニクス) (TYO: 6965), invests in early-stage startups in the medical & life science areas, as well as automotive, IoT, and AI fields.
geography allows: Japan
sector allows: Climate assets

[39] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: India, ASEAN, Japan, Vietnam, Indonesia, Thailand, Philippines, Singapore
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture, Commercial and industrial solar, Climate assets
ticket_usd allows: 100000–10000000

[40] Celsius Industries. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech investor focused on energy and manufacturing
geography allows: Pakistan, Bangladesh, Indonesia, Thailand, Vietnam
instrument allows: Equity (direct), Senior debt
ticket_usd allows: –5000000

[41] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Japan, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Utility-scale renewables, Climate assets, EV charging, Electric mobility, Distributed and utility power

[42] 100x Impact. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: grant.
geography allows: Indonesia, Vietnam, Philippines, Pakistan, Thailand
sector allows: Climate-smart agriculture

[43] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Pakistan, Japan, Vietnam, Philippines, East Africa, Indonesia, Global, Thailand, Bangladesh, Africa
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[44] Honda Xcelerator Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Honda Xcelerator Ventures operates as a program focused on open innovation and corporate venturing within the mobility sector. The company engages in partnerships, co-development, and investments to support technology development and business model changes. Honda Xcelerator Ventures serves innovators and startups in the automotive and technology industries. Honda Xcelerator Ventures was formerly known as Honda Innovations. It was founded in 2015 and is based in Tokyo, Japan.
geography allows: Vietnam, Japan, Global, Indonesia, Thailand
instrument allows: Equity (direct)
sector allows: Climate assets, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[45] CarbonFix. Type: Asset Manager / Fund. Home market: global.
Description: Early-stage climate technology funder
geography allows: Bangladesh, Philippines, Indonesia, Thailand, Pakistan, Vietnam, Japan, Global
instrument allows: Equity (direct), Grant / technical assistance, Senior debt
ticket_usd allows: 250000–250000

[46] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Global, Philippines, Japan, Vietnam, Bangladesh, Pakistan, Thailand, Indonesia
instrument allows: Equity (direct)
sector allows: Climate assets, Distributed and utility power, Electric mobility
Recorded deals: 1 in Japan (Equity (direct)).

[47] LeapFrog Investments. Type: Asset Manager / Fund. Home market: global.
Also known as: LeapFrog Investments.
geography allows: Indonesia, Thailand, Pakistan, Vietnam, Bangladesh, Japan, India, Africa, Philippines
instrument allows: Subordinated / mezzanine debt, Equity (direct)
sector allows: Commercial and industrial solar, Electric mobility, Battery swapping

[48] Sinar Mas Group. Type: Strategic Corporate / Captive Finance. Home market: Indonesia.
Description: Major Indonesian conglomerate with agribusiness (Sinar Mas Agribusiness), financial services (Bank Sinarmas, Sinar Mas Multifinance), pulp/paper, property, energy/infrastructure subsidiaries. Website www.sinarmas.com returned HTTP 503 Service Unavailable at time of validation.
Mandate: Conglomerate with financial services (Bank Sinarmas, multifinance) and energy subsidiaries; known palm oil and agribusiness operations with community/smallholder programs
geography allows: Indonesia
sector allows: MSME equipment finance, Electric two-wheelers, Motorcycle finance (any drivetrain), Commercial and industrial solar
tenor_years allows: –3

[49] SBEnergy Corp. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: SoftBank Group's renewable energy subsidiary; Japan's leading private solar and wind developer; develops and operates large-scale solar farms across Japan and SE Asia; captive financing arm for SoftBank Group's energy transition investments.
Mandate: Japan's largest private solar developer (part of SoftBank Vision Fund ecosystem); develops utility-scale solar and wind in Japan; SE Asia energy transition ambitions; captive project finance for SoftBank Group renewable portfolio
geography allows: Indonesia, Thailand, Vietnam, Asia, Japan, Philippines
instrument allows: Senior debt
sector allows: Utility-scale renewables
