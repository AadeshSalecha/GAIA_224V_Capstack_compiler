# Batch hr3: 5 tasks from stage heldout_rag

Each task below is one independent model call. For each: SYSTEM is your instructions, USER is the input.
Answer every task on its own, as a fresh call would; do not carry judgements over or try to be consistent across tasks.

## SYSTEM (applies to every task in this batch)

You are a climate-finance analyst. You get one slot of a deal's capital stack and up to 50 capital-provider records retrieved from a database. Order the providers from most to least likely to fill this slot (provides this instrument, in this country or region, for this kind of asset, at about this size), judging from the records and what you know about the institutions. Missing information is not a reason to rank a provider last. Return every record number once, best first, each with a reason of at most 20 words.

## ANSWER FORMAT (every task)

Answer with one JSON object {"ranking": [{"doc": <record number>, "reason": "..."}, ...]}: every record number once, best first.
JSON schema: {"$defs":{"Item":{"properties":{"doc":{"title":"Doc","type":"integer"},"reason":{"title":"Reason","type":"string"}},"required":["doc","reason"],"title":"Item","type":"object"}},"properties":{"ranking":{"items":{"$ref":"#/$defs/Item"},"title":"Ranking","type":"array"}},"required":["ranking"],"title":"Rerank","type":"object"}

## TASK task_id: heldout_rag/956

### USER
Capital-stack slot: Equity (direct). Size: about USD 13.8 million. Country of the project: Vietnam.

PROVIDER RECORDS
[0] Mekong Capital. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam
instrument allows: Equity (direct)
sector allows: Climate-smart agriculture

[1] CRT Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: CRT Capital is the venture capital arm of Crypto Round Table.
geography allows: Vietnam

[2] Vale Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate VC
geography allows: Indonesia, Vietnam
instrument allows: Equity (direct)

[3] Vietnam Equity Fund. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with Norfund; sectors: Financial Services.
geography allows: Vietnam

[4] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[5] EQT Private Equity. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines, Japan
instrument allows: Equity (direct)
ticket_usd allows: 125000000–1500000000

[6] Maj Invest Equity Vietnam. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[7] 3Twelve Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: 3Twelve Capital invests, advises, and incubates crypto companies, with a focus on defi, gamefi, and infrastructure.
geography allows: Vietnam

[8] Capital S. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Capital S is an investor.
geography allows: Vietnam

[9] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[10] 3M. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture capital arm of 3M, investing from early to growth stages and offering minority growth financing
geography allows: Philippines, Thailand, Vietnam, Japan, Indonesia
instrument allows: Equity (direct)
sector allows: Electric mobility

[11] Saigon - Hanoi Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2023–2023); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Distributed and utility power, Climate assets, Utility-scale renewables, Electric mobility, Green buildings, Energy efficiency

[12] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[13] Atel Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focused on equipment leasing and financing for hardware and manufacturing companies
ticket_usd allows: 1000000–50000000

[14] PT1. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech venture investor
instrument allows: Equity (direct)
ticket_usd allows: 500000–4000000

[15] ADB Frontier. Type: Asset Manager / Fund. Home market: Thailand.
Description: AVPN member (private-equity-venture-capital); active in: Bangladesh, Indonesia, Pakistan, Philippines, Thailand, Vietnam. Financing: convertible-grant, equity.
geography allows: Vietnam, Bangladesh, Pakistan, Indonesia, Philippines, Thailand, Cambodia
instrument allows: Grant / technical assistance, Debt, Equity (direct)
sector allows: Electric cars and fleets, Climate-smart agriculture, Clean cooking, Behind-the-meter storage, EV charging, Climate assets, Commercial and industrial solar

[16] AN BINH Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 2 transaction(s) with IFC (2010–2017); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[17] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[18] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: ASEAN, Indonesia, Japan, Singapore, Philippines, Thailand, Vietnam, India
instrument allows: Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Commercial and industrial solar
ticket_usd allows: 100000–10000000

[19] Dragon Capital Group Limited. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 2 transaction(s) with IFC (2016–2020); sectors: Financial Services.
geography allows: Vietnam

[20] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[21] Dragon Capital (Vietnam Fund Management / DCVFM). Type: Asset Manager / Fund. Home market: Vietnam.
Also known as: Vietnam Fund Management / DCVFM.
geography allows: Vietnam

[22] AlteriQ Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: AlteriQ Capital is a capital partner committed to unlocking value and empowering growth. It provides tailored financial solutions to technology-enabled and high-growth businesses. It is based in Vietnam.
geography allows: Vietnam

[23] DD Holdings Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: DD Holdings Venture Capital is the investment arm of DD Holdings, a restaurant and amusement brand.
geography allows: Japan
sector allows: Climate assets

[24] BIDV-Sumi Trust Leasing Company Limited (BSL). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: BSL.
Description: Financial leasing joint venture: BIDV and Sumitomo Mitsui Trust Bank Japan; equipment and infrastructure leasing; charter capital VND 895.6B; HQ 23rd Floor TNR Tower 54A Nguyen Chi Thanh Hanoi
geography allows: Vietnam
sector allows: Climate assets, Asset finance capability, MSME equipment finance

[25] Ascend Vietnam Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2017–2017); sectors: Financial Services.
geography allows: Vietnam

[26] Koru Venture Capital Pte. Ltd.. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (impact-fund); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: convertible-debt, equity.
geography allows: Vietnam, Asia, Thailand, Philippines, Indonesia, Cambodia, Singapore
instrument allows: Equity (direct), Debt

[27] VP Bank (Vietnam Prosperity Joint Stock Commercial Bank). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Prosperity Joint Stock Commercial Bank.
Description: DFI client: 12 transaction(s) with BII, DEG, FMO, IFC, Norfund, Proparco (2016–2026); sectors: Financial Services.
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Climate assets

[28] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[29] Southeast ASIA Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 7 transaction(s) with FMO, IFC, Norfund (2021–2024); sectors: Financial Services, Real Estate and Housing.
geography allows: Vietnam
sector allows: Climate assets

[30] BIDV (Bank for Investment and Development of Vietnam JSC). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: BIDV; Bank for Investment and Development of Vietnam JSC.
Description: State-controlled JSCB; listed on HOSE; investment and development finance focus; Vietnam's first commercial bank green bond issuer (Oct 2023) and first sustainability bond issuer (Aug 2024); charter capital VND 57,004.3B; HQ No. 194 Tran Quang Khai Hoan Kiem Hanoi
Mandate: State-mandated investment and development finance; sustainability bond framework
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt, Guarantee / credit enhancement
sector allows: Consumer durable finance, Utility-scale renewables, Electric two-wheelers, Climate assets, Motorcycle finance (any drivetrain), Electric cars and fleets, Asset finance capability

[31] VietinBank (Vietnam Joint Stock Commercial Bank for Industry and Trade). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Vietnam Joint Stock Commercial Bank for Industry and Trade.
Description: State-controlled JSCB; listed on HOSE; one of Vietnam's four largest banks; industrial and trade finance; charter capital VND 53,699.9B; HQ No. 108 Tran Hung Dao Hoan Kiem Hanoi | [from TARA-03086] DFI client: 1 transaction(s) with IFC (2010–2010); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[32] Do Ventures. Type: Asset Manager / Fund. Home market: Vietnam.
geography allows: Vietnam

[33] Hybrid Energy Generation For Remote Islands In The Philippines. Type: Strategic Corporate / Captive Finance. Home market: Philippines.
Description: DFI client: 1 transaction(s) with Swedfund; sectors: Energy.
exclusion excludes: Does not take majority equity stakes; equity is always a minority stake
geography allows: Philippines
instrument allows: Grant / technical assistance, Senior debt, Equity (direct), Fund investment (LP commitment)
tenor_years allows: 5–7 (for Debt)
ticket_usd allows: 3000000–15000000, 3000000–15000000 (for Equity (direct))

[34] Agribank (Vietnam Bank for Agriculture and Rural Development). Type: State-Owned / Policy Bank. Home market: Vietnam.
Also known as: Vietnam Bank for Agriculture and Rural Development.
Description: Vietnam's largest bank by total assets; wholly state-owned; primary lender for agriculture and rural development; charter capital VND 51,638.6B; HQ No. 2 Lang Ha Ba Dinh Hanoi
Mandate: Agricultural modernization and rural finance mandate; SBV green credit program participant
currency allows: Vietnam local currency (VND)
geography allows: Cambodia, Vietnam
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets, Distributed and utility power, Utility-scale renewables

[35] Saigon Thuong TIN Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 2 transaction(s) with IFC (2002–2007); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[36] Asia Business Builders. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[37] Vietnam International Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Independent financial leasing company; equipment and asset finance; charter capital VND 580B; HQ P 902 Centre Tower 72-74 Nguyen Thi Minh Khai District 3 HCMC
geography allows: Vietnam
sector allows: Climate assets, MSME equipment finance, Asset finance capability

[38] ASIA Commercial Joint Stock BANK. Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFC (2002–2002); sectors: Financial Services.
geography allows: Vietnam
sector allows: Climate assets

[39] OCTAVE Capital Pte Ltd. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Vietnam. Financing: convertible-debt, equity.
geography allows: Vietnam, Indonesia
sector allows: Climate-smart agriculture

[40] BIG Capital. Type: Family Office. Home market: Vietnam.
Description: BIG Capital is an investment firm owned by Vu Quang Hoi, the founder of Bitexco.
geography allows: Vietnam

[41] VINASHIN Finance Leasing Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Description: Financial leasing company affiliated with VINASHIN (Vietnam Shipbuilding Industry Group); equipment and asset leasing; charter capital VND 300B; HQ No. 120 Hang Trong Hoan Kiem Hanoi
geography allows: Vietnam
sector allows: Asset finance capability, MSME equipment finance, Climate assets

[42] Center Back Capital. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Center Back Capital is a financial services company that provides financing to entrepreneurs. The company offers support and investment for their ventures. It is based in Vietnam.
geography allows: Vietnam

[43] Mandala Capital Limited. Type: Asset Manager / Fund. Home market: Indonesia.
Description: AVPN member (private-equity-venture-capital); active in: Indonesia, Philippines, Thailand, Vietnam. Financing: equity.
geography allows: Vietnam, Philippines, Thailand, Indonesia
sector allows: Climate-smart agriculture

[44] VCB Leasing Company Limited (Vietcombank Leasing). Type: Non-Bank Financial Institution (NBFI). Home market: Vietnam.
Also known as: Vietcombank Leasing.
Description: Financial leasing subsidiary of Vietcombank; equipment and asset leasing; charter capital VND 500B; HQ 25T1 N05 Hoang Dao Thuy Trung Hoa Cau Giay Hanoi
geography allows: Vietnam
sector allows: MSME equipment finance, Asset finance capability, Climate assets

[45] Maj Invest Southeast Asia. Type: Asset Manager / Fund. Home market: Vietnam.
Description: DFI client: 1 transaction(s) with IFU; sectors: Financial Services.
geography allows: Vietnam

[46] Holdstation. Type: Asset Manager / Fund. Home market: Vietnam.
Description: Holdstation is a company focused on decentralized finance, providing a self-custodial wallet and trading services within the cryptocurrency sector. The company offers a Web3 wallet for storing, swapping, and managing tokens and NFTs, as well as a Perpetual DEX that allows users to trade a variety of assets with high leverage. Holdstation's services are tailored for users in the decentralized finance industry. It was founded in 2022 and is based in Ho Chi Minh City, Vietnam.
geography allows: Vietnam

[47] EQT Value-Add Infrastructure. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor focused on essential services
geography allows: Pakistan, Thailand, Indonesia, Philippines, Bangladesh, Asia, Vietnam, Japan
instrument allows: Equity (direct)
ticket_usd allows: 500000000–1000000000

[48] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[49] Wavelength. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused venture investor
geography allows: Vietnam, Bangladesh
instrument allows: Equity (direct)
ticket_usd allows: 500000–5000000

## TASK task_id: heldout_rag/43

### USER
Capital-stack slot: Equity (direct). Country of the project: Japan.

PROVIDER RECORDS
[0] directX Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: directX Ventures is a corporate venture capital firm under L is B, focusing on digital transformation and artificial intelligence solutions within the corporate sector. The company provides DX and AI services to large companies, primarily in the BtoB sector. directX Ventures collaborates with Gazell Capital, a venture capital firm, to leverage their knowledge in the early-stage startup ecosystem. It is based in Japan.
geography allows: Japan
sector allows: Climate assets

[1] DD Holdings Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: DD Holdings Venture Capital is the investment arm of DD Holdings, a restaurant and amusement brand.
geography allows: Japan
sector allows: Climate assets

[2] Japan Post Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Japan Post Capital focuses on managing government-related business assets through public sector investment. The company invests in businesses to support regional companies and offers services. It serves the venture capital and corporate innovation sector. It was founded in 2017 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[3] Frontier Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Frontier Capital is a company focused on private equity investment and corporate support, operating within the finance, healthcare, and restaurant sectors. The company invests in and provides operational support to businesses in the healthcare and medical fields, as well as in the restaurant industry, primarily serving the healthcare, real estate, and restaurant management sectors. It was founded in 2022 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[4] Development Bank of Japan (DBJ). Type: State-Owned / Policy Bank. Home market: Japan.
Also known as: DBJ.
Description: Japan's policy-based development bank providing medium-to-long-term loans, equity investment, mezzanine finance, and advisory services. Acts as a value co-creation partner integrating investment, lending and advisory expertise. Focuses on domestic Japan infrastructure, green transition, and overseas expansion support for Japanese companies.
Mandate: Provides project finance and structured finance for renewable energy domestically and internationally; Sustainability Linked Loans tied to ESG targets; DBJ Green Building Certification for real estate; Transition Bonds for decarbonization programs; overseas expansion services for Japanese companies investing in clean energy internationally
geography allows: Japan, Pakistan, Global, Indonesia, Thailand, Bangladesh, Philippines, Vietnam
instrument allows: Senior debt, Subordinated / mezzanine debt, Fund investment (LP commitment), Equity (direct)
sector allows: EV charging, Energy efficiency, Utility-scale renewables, Green

[5] Japan Airlines Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japan Airlines Ventures is the corporate venture capital arm of the Japan Airlines Group, focusing on global investments and partnerships with innovative startups. The company seeks to create strategic growth and value for the JAL Group through open innovation. Japan Airlines Ventures operates from two locations, Silicon Valley and Tokyo, to support business development and startup investments. It is based in Tokyo, Japan. Japan Airlines Ventures operates as a subsidiary of Japan Airlines.
geography allows: Vietnam, Japan, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
sector allows: Climate assets

[6] Impact Venture Capital Japan. Type: Asset Manager / Fund. Home market: Japan.
Description: Impact Venture Capital is the corporate venture capital arm of LiB Consulting.
geography allows: Japan
sector allows: Climate assets

[7] Anchor Capital Group. Type: Asset Manager / Fund. Home market: Japan.
Description: Anchor Capital Group specializes in investment strategies and operates within the financial services sector. The company offers investments in growth and venture companies, value investments in undervalued businesses, succession investments for legacy planning, and joint ventures to support market entry and expansion. Anchor Capital Group primarily serves clients seeking financial growth and market positioning. It is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[8] JBA Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: JBA Capital (JBAキャピタル) is the equity investment arm of JBA Group.
geography allows: Japan
sector allows: Climate assets

[9] 9capital. Type: Asset Manager / Fund. Home market: Japan.
Description: 9capital is an investment firm that provides equity capital in the financial services sector. The firm supports companies that are exploring strategic opportunities. It is based in Japan.
geography allows: Japan
sector allows: Climate assets

[10] DLE Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: DLE Capital (DLEキャピタル) is an investment subsidiary of entertainment company DLE (TYO: 3686), focusing on venture capital and ICO investments.
geography allows: Japan
sector allows: Climate assets

[11] D&I Investment. Type: Asset Manager / Fund. Home market: Japan.
Description: D&I Investment is an investment firm. The firm is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[12] Keyaki Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Keyaki Capital is a VC-backed and tech-enabled financial services platform operating in the alternative investment markets. The company provides investment opportunities with a focus on greater access and transparency for Japanese high net worth clients. It is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[13] Hitachi Ventures. Type: Strategic Corporate / Captive Finance. Home market: Japan.
Description: Corporate venture arm of Hitachi
geography allows: Indonesia, Thailand, Pakistan, Vietnam, Bangladesh, India, Philippines, Japan
instrument allows: Equity (direct)
ticket_usd allows: 2000000–7000000

[14] for Startups Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: for Startups Capital is the corporate venture arm of for Startups.
geography allows: Japan
sector allows: Climate assets

[15] Cygames Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Cygames Capital is the corporate venture arm of Cygames. It was founded in 2022 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[16] Mitsubishi HC Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi HC Capital operates as a financial services company. It focuses on leasing, asset management and other financial solutions. The company offers services including leasing, environmental services, real estate services, asset management, private finance initiative (PFI) projects, overseas expansion support, and intermediary distribution business. It was founded in 1971 and is based in Tokyo, Japan.
geography allows: Thailand, Japan, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam
instrument allows: Senior debt, Equity (direct)
sector allows: EV charging, Climate assets, MSME equipment finance, Motorcycle finance (any drivetrain), Electric cars and fleets, Utility-scale renewables, Commercial and industrial solar, Behind-the-meter storage, Green buildings, Energy efficiency, Asset finance capability

[17] DG Daiwa Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: DG Daiwa Ventures is a venture capital firm focused on investing in startups with next-generation technologies across various sectors. It provides investment and business development support to startups specializing in deep-tech areas such as Blockchain, AI, Computer Vision, Cybersecurity, and Healthcare. DG Daiwa Ventures collaborates with DG Lab, an open innovation R&D organization, to select and support promising startups. It was founded in 2016 and is based in Tokyo, Japan. DG Daiwa Ventures operates as a subsidiary of Daiwa Securities Group and Digital Garage.
geography allows: Japan
sector allows: Climate assets

[18] AI Fusion Capital Group. Type: Asset Manager / Fund. Home market: Japan.
Description: AI Fusion Capital Group is a company focused on investment management within the financial services sector. The company engages in private equity and venture capital investments, as well as self-investment business and PIPEs (Private Investment in Public Equity). It was founded in 2024 and is based in Japan.
geography allows: Japan
sector allows: Climate assets

[19] Japan Energy Fund Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Japanese climate tech venture capital fund (founded 2019); invests in renewable energy startups globally; fund portfolio includes 5 companies selected for Global Cleantech 100 in 2024; focus on decarbonizing the grid and electrifying transport.
Mandate: Invests in climate tech to decarbonize the grid (generation and demand side) and electrify transport (EVs and charging infrastructure); global mandate; fund I (Turkey/Jordan); fund II (climate tech startups with BIPROGY/ENECHANGE/Toshiba/Sumitomo Mitsui Trust Bank)
geography allows: Global, Philippines, Bangladesh, Indonesia, Japan, Thailand, Pakistan, Vietnam
instrument allows: Equity (direct)
instrument excludes: Guarantee / credit enhancement, Debt
sector allows: Electric mobility, EV charging, Climate assets, Distributed and utility power, Utility-scale renewables

[20] YJ Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: YJ Capital is a venture capital firm that invests in the artificial intelligence and software sectors. It was founded in 2012 and is based in Tokyo, Japan. On April 01, 2021, the firm merged with LINE Ventures to form Z Venture Capital.
geography allows: Japan
sector allows: Climate assets

[21] LINE Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: LINE Ventures operates as a venture capital firm. It invests in startups within various sectors, primarily focusing on deep tech and artificial intelligence (AI). The company provides funding and support to startups making changes in society, leveraging resources from the LY Corporation Group. It was founded in 2014 and is based in Tokyo, Japan. In April 2021, LINE Ventures merged with YJ Capital to create Z Venture Capital.
geography allows: Japan
sector allows: Climate assets

[22] X Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: X Capital is an investor based in Japan.
geography allows: Japan
sector allows: Climate assets

[23] Asia Air Survey Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Asia Air Survey Venture Capital is the venture capital arm of Asia Air Survey. It was founded in 2024 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[24] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

[25] Hamashin Lease Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Hamashin Lease Capital, part of Hamamatsu Iwata Shinkin Bank's Hamashin Lease, is a venture capital fund that focuses on supporting pre-IPO companies.
geography allows: Japan
sector allows: Climate assets

[26] Takumi Capital Fund. Type: Asset Manager / Fund. Home market: Japan.
Description: Takumi Capital Fund is a venture capital firm that works with early-stage startups in Japan. The company's investment in startups addressing Japan's structural issues. Its activities include collaboration with entrepreneurs, providing investment support, and planning for M&A and IPO. It was founded in 2024 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[27] Hibishin Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Hibishin Capital is a venture capital firm owned by Fukuoka Hibiki Shinkin Bank.
geography allows: Japan
sector allows: Climate assets

[28] NHN Capital (Japan). Type: Asset Manager / Fund. Home market: Japan.
Also known as: Japan.
Description: NHN Capital is a corporate venture capital (CVC) arm of NHN Japan, which is in turn a subsidiary of NHN Entertainment (NHN엔터테인먼트) (KRX: 181710).
geography allows: Japan
sector allows: Climate assets

[29] Japan Bank for International Cooperation (JBIC). Type: Bilateral Development Finance Institution. Home market: Japan.
Also known as: JBIC.
Description: Japan's policy-based financial institution supporting international cooperation through export/import loans, overseas investment loans, equity investment, project finance, and guarantees. Supports Japanese companies' global expansion and advances sustainability through the GREEN (Global Action for Reconciling Economic Growth and Environmental Preservation) operations.
Mandate: Co-finances renewable energy projects globally and in Southeast Asia under the GREEN (Global Action for Reconciling Economic Growth and Environmental Preservation) program; provides overseas investment loans and project finance for distributed energy and grid infrastructure; supports co-financing of solar, geothermal, and offshore wind in developing countries including Indonesia and broader Asia Pacific
currency allows: Local currency
geography allows: Japan, Thailand, Asia, Africa, Philippines, Vietnam, Indonesia, ASEAN, Global, Pakistan, Bangladesh, Emerging m

[30] Future Design Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Future Design Capital is an investment firm.
geography allows: Japan
sector allows: Climate assets

[31] Japan Co-Invest IV. Type: Asset Manager / Fund. Home market: Japan.
Description: Japan Co-Invest IV Limited Partnership focuses on providing market intelligence and data analytics in the business sector. The company offers services that include real-time market intelligence derived from various data sources such as company data, patents, ESG metrics, funding information, and business news summaries. These services cater to corporates, private equity firms, and venture capitalists seeking data-driven insights. It is based in Japan.
geography allows: Japan
sector allows: Climate assets

[32] EDP Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture arm of EDP
geography allows: Japan, Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines
instrument allows: Equity (direct)
ticket_usd allows: 1000000–10000000

[33] East Ventures. Type: Asset Manager / Fund. Home market: Thailand.
geography allows: ASEAN, Indonesia, Japan, Singapore, Philippines, Thailand, Vietnam, India
instrument allows: Equity (direct)
sector allows: Climate assets, Climate-smart agriculture, Commercial and industrial solar
ticket_usd allows: 100000–10000000

[34] Japan Investment Corporation (JIC). Type: Sovereign Wealth Fund. Home market: Japan.
Also known as: JIC.
Description: Japan's state-backed strategic investment fund (METI-supervised); invests through JIC Capital / JIC Venture Growth funds incl. green transformation (GX) themes.
geography allows: Thailand, Japan, Vietnam, Pakistan, Indonesia, Bangladesh, Philippines
instrument allows: Fund investment (LP commitment), Equity (direct)
sector allows: Climate assets

[35] Kyogin Lease & Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Kyogin Lease & Capital, part of Bank of Kyoto, engages in the leasing and investment businesses.
geography allows: Japan
sector allows: MSME equipment finance, Climate assets, Asset finance capability

[36] Keio Venture Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Keio Venture Capital is the CVC of Keio Corp. It is based in Japan.
geography allows: Japan
sector allows: Climate assets

[37] CEJ Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: CEJ Capital, the VC arm of CYBERDYNE (TYO: 7779), invests in companies engaged in "human assistive technology" such as medical/healthcare, robotics, AI, Big Data, IoH/IoT (Internet of Humans/ Internet of Things) etc., which relate to fields of Cybernic Technology.
geography allows: Japan
sector allows: Climate assets

[38] Japan Investment Fund. Type: Asset Manager / Fund. Home market: Japan.
Description: Japan Investment Fund, commonly known as J-Fun, is a private equity fund management firm focused on supporting the growth of small and medium enterprises in Japan. The company specializes in private equity investments, venture capital, and managing government-backed investment funds. J-Fun's investment strategies encompass a variety of enterprises, particularly those with growth potential. It was founded in 2018 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[39] TotalEnergies Ventures. Type: Strategic Corporate / Captive Finance. Home market: global.
Description: Corporate venture & project equity
geography allows: Indonesia, Philippines, Japan, Vietnam, Pakistan, Thailand, Bangladesh
instrument allows: Equity (direct)

[40] EQT Private Equity. Type: Asset Manager / Fund. Home market: global.
Description: Global private equity investor
geography allows: Global, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Philippines, Japan
instrument allows: Equity (direct)
ticket_usd allows: 125000000–1500000000

[41] Awagin Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Awagin Capital is a venture capital firm and is based in Japan.
geography allows: Japan
sector allows: Climate assets

[42] Hakuhodo DY Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Hakuhodo DY Ventures is the corporate venture capital arm of Hakuhodo DY Holdings.
geography allows: Japan
sector allows: Climate assets

[43] Globalway Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: The firm is an VC investment arm of Globalway Inc., investing in early stage companies in the sector of internet and cloud computing businesses.
geography allows: Japan
sector allows: Climate assets

[44] Japan-EBRD Technical Cooperation Fund. Type: Bilateral Development Finance Institution. Home market: Japan.
Description: Japan government bilateral technical cooperation fund managed through EBRD; deploys capital
geography allows: Indonesia, Philippines, Japan, Vietnam, Pakistan, Bangladesh, Thailand
instrument allows: Grant / technical assistance

[45] Diamond Edge Ventures. Type: Asset Manager / Fund. Home market: Japan.
Description: Mitsubishi Corporation's corporate venture capital arm; invests in global technology startups focused on energy/environment/mobility/digital across seed to growth stages; confirms active investments in climate/energy tech.
Mandate: Corporate VC investing in energy/environment/mobility/digital startups; Mitsubishi Corporation strategic innovation arm; climate tech mandate
geography allows: Philippines, Pakistan, Japan, Global, Thailand, Indonesia, Vietnam, Bangladesh
instrument allows: Equity (direct)
sector allows: Electric mobility, Climate assets, Distributed and utility power

[46] Hachijuni Capital. Type: Asset Manager / Fund. Home market: Japan.
Description: Hachijuni Capital (八十二キャピタル), part of Hachijuni Bank, is a Japanese consulting firm.
geography allows: Japan
sector allows: Climate assets

[47] T Hands On Investment. Type: Asset Manager / Fund. Home market: Japan.
Description: The firm is a venture arm of Toyota Tsusho and Toyota Industries.
geography allows: Japan, Vietnam
sector allows: Climate assets

[48] xWIN Asset Management Japan. Type: Asset Manager / Fund. Home market: Japan.
Description: xWIN Asset Management Japan is the corporate venture arm of xWIN that invests in impactful Web3 projects. It was founded in 2022 and is based in Tokyo, Japan.
geography allows: Japan
sector allows: Climate assets

[49] Eight Roads. Type: Asset Manager / Fund. Home market: global.
Description: Global VC with Japan operations; active investor in Japan market.
geography allows: Japan, Indonesia, Thailand, Vietnam, Philippines

## TASK task_id: heldout_rag/930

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

## TASK task_id: heldout_rag/1221

### USER
Capital-stack slot: Senior debt. Size: about USD 21.6 million. Country of the project: Bangladesh.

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

[4] Ultra Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Focus on Energy Transition, Solar, Infrastructure
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[5] Saksiam Leasing PCL. Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
geography allows: Thailand
instrument allows: Senior debt
sector allows: Climate assets, Residential rooftop solar, Motorcycle finance (any drivetrain), Solar home systems / pay-as-you-go
tenor_years allows: 8–8 (for Senior debt)

[6] Islami Bank Bangladesh PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Residential rooftop solar, Climate assets, Solar home systems / pay-as-you-go
tenor_years only: –3 (for Senior debt)

[7] IPDC Finance PLC. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Bangladesh's oldest and top-ranked private non-bank financial institution (NBFI) established 1981; ranked #1 sustainable NBFI by Bangladesh Bank for 3 consecutive years (2022-2024); green and sustainable finance leader
Mandate: Bangladesh Bank green bond policy eligible sector lender; BDT 89.1B total assets (2024); sustainable finance mandate aligned to Paris Agreement and UNFCCC INDCs; Bangladesh Bank Sustainability Rating #1 NBFI 2022-2024
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate-smart agriculture, Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, Asset finance capability, Distributed and utility power

[8] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[9] Wollemi Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on Climate Impact, Food, Agriculture
instrument allows: Senior debt
ticket_usd allows: 5000000–30000000

[10] Agrani Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Mini-grids, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), Solar irrigation / productive use, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Clean cooking, Energy efficiency, Utility-scale renewables, Climate assets

[11] Bottleneck Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Senior debt

[12] Galway Sustainable Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure investor
geography allows: Pakistan, Thailand, Indonesia, Global, Philippines, Vietnam, Japan, Bangladesh
instrument allows: Senior debt
ticket_usd allows: 5000000–50000000

[13] Curve Point Capital. Type: Asset Manager / Fund. Home market: global.
Description: Super specialized and flexible - smaller scale
geography allows: Philippines, Japan, Pakistan, Global, Vietnam, Bangladesh, Indonesia, Thailand
instrument allows: Senior debt
ticket_usd allows: 2000000–15000000

[14] Generate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Sustainable infrastructure platform that builds, owns, operates, and finances clean energy, mobility, water, waste, and digital infrastructure projects.
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 10000000–100000000

[15] Seekloh Capital. Type: Asset Manager / Fund. Home market: global.
Description: Climate tech focused investor
instrument allows: Senior debt
ticket_usd allows: 50000–250000

[16] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[17] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[18] Vietcombank (Joint Stock Commercial Bank for Foreign Trade of Vietnam). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: Joint Stock Commercial Bank for Foreign Trade of Vietnam.
Description: State-controlled JSCB; listed on HOSE; largest by market cap; trade finance focus; charter capital VND 55,980.9B; HQ No. 198 Tran Quang Khai Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Electric two-wheelers, Electric cars and fleets, Utility-scale renewables, Climate assets
tenor_years allows: –8 (for Senior debt), –3 (for Senior debt)

[19] Bandera Capital. Type: Asset Manager / Fund. Home market: global.
Description: Multi-strategy investment firm
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 500000–2000000

[20] International Bank for Reconstruction and Development (IBRD). Type: Multilateral Development Bank (MDB). Home market: global.
Also known as: IBRD.
Description: IBRD is the World Bank's sovereign lending institution.
currency allows: Hard currency (for Senior debt)
geography allows: Philippines, Vietnam, Pakistan, Indonesia, Thailand, Bangladesh, Japan
instrument allows: Senior debt
tenor_years only: –35 (for Senior debt)

[21] Bank Asia PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[22] Bangladesh Development Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, Climate-smart agriculture, Distributed and utility power, MSME equipment finance

[23] Spring Lane Capital. Type: Asset Manager / Fund. Home market: global.
Description: Private investment firm providing project equity for small-scale sustainable infrastructure projects.
instrument allows: Senior debt
ticket_usd allows: 20000000–50000000

[24] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[25] Grameen Shakti. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-profit social enterprise under Grameen Bank; largest IDCOL partner organization for solar home systems in Bangladesh with 1.8M+ SHS installed covering 12 million rural beneficiaries
Mandate: IDCOL partner organization for SHS program; extends micro-credit loans to rural households for solar home system purchase; receives IDCOL grants and soft loans for on-lending
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Clean cooking, Mini-grids, Solar irrigation / productive use, Consumer durable finance, Solar home systems / pay-as-you-go, MSME equipment finance, Climate-smart agriculture, Commercial and industrial solar
tenor_years allows: 1–3 (for Senior debt)

[26] Homecoming Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on decarbonization and clean electrification
instrument allows: Senior debt
ticket_usd allows: –50000000

[27] Sun Savings Bank, Inc.. Type: Rural / Community Bank. Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: Asset finance capability, MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain)
tenor_years allows: –5 (for Senior debt)

[28] Orix Metro Leasing & Finance Corp.. Type: Non-Bank Financial Institution (NBFI). Home market: Philippines.
geography allows: Philippines
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate assets, Asset finance capability, Climate-smart agriculture, Motorcycle finance (any drivetrain)
tenor_years allows: 1–5 (for Senior debt)

[29] Prime Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Climate-smart agriculture, Distributed and utility power, Climate assets, Energy efficiency

[30] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Energy efficiency, Solar home systems / pay-as-you-go, Residential rooftop solar, Solar irrigation / productive use, Distributed and utility power, Commercial and industrial solar, Climate-smart agriculture, MSME equipment finance, Climate assets
tenor_years only: 3–

[31] IDLC Finance PLC. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt, Equity (direct)
sector allows: Motorcycle finance (any drivetrain), Utility-scale renewables, Green buildings, Energy efficiency, Climate-smart agriculture, Climate assets

[32] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[33] Capchase. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Working capital solutions
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 250000–5000000

[34] Phoenix Finance and Investments Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Leading non-banking financial institution in Bangladesh offering diverse financing solutions including auto loans, home loans, SME loans, corporate loans, and personal loans; 30-year operating history; 9 branches nationally
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[35] House Building Finance Company Ltd.. Type: Bilateral Development Finance Institution. Home market: Pakistan.
geography allows: Pakistan
instrument allows: Senior debt
sector allows: Solar home systems / pay-as-you-go, Residential rooftop solar
tenor_years allows: 3–20 (for Senior debt)

[36] TPBank (TienPhong Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: TienPhong Commercial JSB.
Description: Listed JSCB; digital-first bank; SBV systemically important; charter capital VND 22,016.0B; HQ No. 57 Ly Thuong Kiet Hoan Kiem Hanoi
currency allows: Vietnam local currency (VND)
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Utility-scale renewables, Residential rooftop solar, Motorcycle finance (any drivetrain), Electric cars and fleets, Consumer durable finance, Commercial and industrial solar, Solar home systems / pay-as-you-go, Climate assets, MSME equipment finance
tenor_years allows: –7 (for Senior debt)

[37] BDC Capital. Type: Multilateral Development Bank (MDB). Home market: global.
Description: Canadian development bank
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 2000000–10000000

[38] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[39] Hannon Armstrong / HASI. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: Hannon Armstrong.
Description: Sustainable infrastructure investor
instrument allows: Senior debt
ticket_usd allows: 5000000–25000000

[40] Keyframe. Type: Asset Manager / Fund. Home market: global.
Description: Infrastructure investor in energy and transport
instrument allows: Equity (direct), Senior debt
ticket_usd allows: 25000000–75000000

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

[43] United Commercial Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate assets, Energy efficiency, Climate-smart agriculture, Green buildings

[44] Foresight Group. Type: Asset Manager / Fund. Home market: global.
Description: Sustainability-focused investment manager
geography allows: Bangladesh, Vietnam
instrument allows: Senior debt, Equity (direct)
ticket_usd allows: 1000000–5000000

[45] MB Bank (Military Commercial JSB). Type: Commercial Bank (Private Domestic). Home market: Vietnam.
Also known as: MB Bank (Military Bank); Military Commercial JSB.
Description: Listed JSCB; military-linked; growing fintech and insurance subsidiary ecosystem; IFC Alliance for Green Commercial Banks member; charter capital VND 52,140.0B; HQ No. 18 Le Van Luong Cau Giay Hanoi
geography allows: Vietnam
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, MSME equipment finance, Climate assets, Electric cars and fleets, Residential rooftop solar, Electric two-wheelers
tenor_years allows: –8 (for Senior debt)

[46] Lendable. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Emerging markets debt provider
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Global, Vietnam, Emerging markets, Thailand
instrument allows: Debt, Subordinated / mezzanine debt

[47] EBO Cooperative Savings and Credit Society Limited. Type: Rural / Community Bank. Home market: Uganda.
currency allows: Uganda local currency (UGX)
geography allows: Uganda
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Solar home systems / pay-as-you-go, Residential rooftop solar, Commercial and industrial solar, MSME equipment finance, Clean cooking
tenor_years allows: –5 (for Senior debt)

[48] Boathouse Capital. Type: Asset Manager / Fund. Home market: global.
instrument allows: Subordinated / mezzanine debt
ticket_usd allows: 5000000–40000000

[49] SME Development Bank (SME D Bank). Type: Non-Bank Financial Institution (NBFI). Home market: Thailand.
Also known as: SME D Bank.
currency allows: Thailand local currency (THB)
geography allows: Thailand
instrument allows: Senior debt
sector allows: MSME equipment finance, Energy efficiency, Climate assets, Climate-smart agriculture, Electric mobility
tenor_years allows: –10 (for Senior debt), –2 (for Senior debt)

## TASK task_id: heldout_rag/24

### USER
Capital-stack slot: Debt. Country of the project: Bangladesh.

PROVIDER RECORDS
[0] Deliberate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on oceans and water technology
geography allows: Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Vietnam, Emerging markets, Asia
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–75000000

[1] Nexus for Development. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Philippines, Vietnam. Financing: debt.
geography allows: Bangladesh, Indonesia, Philippines, Vietnam, Cambodia
instrument allows: Debt
sector allows: Solar home systems / pay-as-you-go, Solar irrigation / productive use, Clean cooking, Mini-grids, MSME equipment finance, Climate-smart agriculture, Distributed and utility power
ticket_usd allows: 50000–500000 (for Senior debt)

[2] Private Infrastructure Development Group (PIDG). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: PIDG.
Description: AVPN member (impact-fund); active in: Bangladesh, Indonesia, Pakistan, Philippines, Vietnam. Financing: convertible-debt, debt, equity, grant.
currency allows: Hard currency, Local currency, Local currency (for Guarantee / credit enhancement)
exclusion excludes: Mining or mineral exploration and extraction, Electricity generation from the burning of coal or heavy fuel oil, Oil and gas exploration and production (upstream) and oil transportation for exports
geography allows: ASEAN, South Asia, Africa, Pakistan, Vietnam, Philippines, Indonesia, Bangladesh
instrument allows: Equity (direct), Insurance / reinsurance, Guarantee / credit enhancement, Subordinated / mezzanine debt, Senior debt, works through standalone onshore guarantee companies it invests in and sits on the boards of, Grant / technical assistance, Debt
sector allows: Electric two-wheelers, Electric mobility, Mini-grids, Distributed and utility power, Battery swapping, Commercial and indus

[3] Bangladesh Infrastructure Finance Fund Limited (BIFFL). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFFL.
Description: Government-owned infrastructure finance company; ADB investee for rooftop solar financing 2024; provides long-term loans to commercial and industrial rooftop solar projects.
Mandate: Rooftop solar and renewable energy infrastructure financing
currency allows: Bangladesh local currency (BDT), Local currency
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Energy efficiency, Solar home systems / pay-as-you-go, Residential rooftop solar, Solar irrigation / productive use, Distributed and utility power, Commercial and industrial solar, Climate-smart agriculture, MSME equipment finance, Climate assets
tenor_years only: 3–

[4] Agrani Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Mini-grids, Solar home systems / pay-as-you-go, Climate-smart agriculture, Motorcycle finance (any drivetrain), Solar irrigation / productive use, MSME equipment finance, Residential rooftop solar, Consumer durable finance, Clean cooking, Energy efficiency, Utility-scale renewables, Climate assets

[5] Bangladesh Development Bank PLC. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate assets, Climate-smart agriculture, Distributed and utility power, MSME equipment finance

[6] IPDC Finance PLC. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Bangladesh's oldest and top-ranked private non-bank financial institution (NBFI) established 1981; ranked #1 sustainable NBFI by Bangladesh Bank for 3 consecutive years (2022-2024); green and sustainable finance leader
Mandate: Bangladesh Bank green bond policy eligible sector lender; BDT 89.1B total assets (2024); sustainable finance mandate aligned to Paris Agreement and UNFCCC INDCs; Bangladesh Bank Sustainability Rating #1 NBFI 2022-2024
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: MSME equipment finance, Climate-smart agriculture, Motorcycle finance (any drivetrain), Energy efficiency, Green buildings, Asset finance capability, Distributed and utility power

[7] Mark1 Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Project finance specialist | Developer-as-a-Service for capital intensive, first of a kind industrial climate technologies.
geography allows: Pakistan, Thailand, Philippines, Bangladesh, Global, Indonesia, Japan, Vietnam
instrument allows: Senior debt

[8] Startup Bangladesh Limited (govt-backed VC). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: govt-backed VC.
geography allows: Bangladesh
instrument allows: Grant / technical assistance, Equity (direct), Fund investment (LP commitment)
sector allows: Distributed and utility power, Climate-smart agriculture, Electric cars and fleets

[9] Abu Dhabi Fund for Development. Type: Bilateral Development Finance Institution. Home market: global.
Description: Government development fund providing project financing and grants globally
geography allows: Thailand, Global, Philippines, Bangladesh, Indonesia, Pakistan, Vietnam, Japan
instrument allows: Grant / technical assistance, Equity (direct), Senior debt, Debt
sector allows: Distributed and utility power
tenor_years allows: –20 (for Senior debt)
ticket_usd allows: 10000000–500000000, 5000000–15000000 (for Senior debt)

[10] Lendable. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Emerging markets debt provider
geography allows: Pakistan, Philippines, Bangladesh, Indonesia, Global, Vietnam, Emerging markets, Thailand
instrument allows: Debt, Subordinated / mezzanine debt

[11] Phoenix Finance and Investments Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Leading non-banking financial institution in Bangladesh offering diverse financing solutions including auto loans, home loans, SME loans, corporate loans, and personal loans; 30-year operating history; 9 branches nationally
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Motorcycle finance (any drivetrain), MSME equipment finance, Climate assets

[12] Islami Bank Bangladesh PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Residential rooftop solar, Climate assets, Solar home systems / pay-as-you-go
tenor_years only: –3 (for Senior debt)

[13] IDLC Finance PLC. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt, Equity (direct)
sector allows: Motorcycle finance (any drivetrain), Utility-scale renewables, Green buildings, Energy efficiency, Climate-smart agriculture, Climate assets

[14] Bill &#038; Melinda Gates Foundation. Type: Foundation / Philanthropy. Home market: Bangladesh.
Also known as: Bill & Melinda Gates Foundation; Gates Foundation.
Description: AVPN member (foundation-trust); active in: Bangladesh, Indonesia, Pakistan. Financing: convertible-debt, convertible-grant, debt, equity, grant, guarantee. | [from TARA-01992] Global health and development philanthropy | [from TARA-06313] Global foundation with major programs and investments across South and Southeast Asia.
geography allows: Vietnam, Bangladesh, Philippines, Pakistan, Indonesia, South Asia, Thailand, Global
instrument allows: Guarantee / credit enhancement, Equity (direct), Grant / technical assistance, Debt
sector allows: Clean cooking, Climate-smart agriculture
Recorded deals: 1 in Pakistan (instrument unknown).

[15] Bank Asia PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Climate assets

[16] Meridian Finance and Investment Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank — website meridianfinance.com.bd not resolving at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Consumer durable finance, Climate assets

[17] Prime Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Green buildings, Climate-smart agriculture, Distributed and utility power, Climate assets, Energy efficiency

[18] InfraCo Asia. Type: Bilateral Development Finance Institution. Home market: Pakistan.
Description: PIDG's project development solution operating across 12 Asian countries including Pakistan; supports early-stage infrastructure projects; shareholder in InfraZamin Pakistan
Mandate: Early-stage infrastructure project development in 12 Asian countries; PIDG member; active in Pakistan as shareholder of InfraZamin Pakistan
geography allows: Pakistan, Vietnam, Thailand, Indonesia, Bangladesh, Philippines, Africa, South Asia, ASEAN, Asia
instrument allows: Senior debt, Equity (direct), Grant / technical assistance
sector allows: Behind-the-meter storage, Distributed and utility power, Solar irrigation / productive use, Clean cooking, Solar home systems / pay-as-you-go, Electric mobility, Mini-grids, Utility-scale renewables
ticket_usd allows: 5000000–25000000 (for Equity (direct))
Recorded deals: 1 in Pakistan (instrument unknown).

[19] Uttara Finance and Investments Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank — website www.uttarafinance.com returned 503 at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Climate assets

[20] IDCOL (Infrastructure Development Company Limited). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: IDCOL; Infrastructure Development Company Limited; Infrastructure Development Company Limited (IDCOL).
Description: Bangladesh's leading infrastructure finance intermediary; GCF and IFC investee; channels concessional finance for solar home systems renewable energy and energy efficiency at scale.
Mandate: Renewable energy lending; solar home systems; energy efficiency finance; GCF-accredited direct access entity
currency allows: US dollar (for Senior debt)
exclusion excludes: No direct loans to end users under the Domestic Biogas Program, No direct loans to end users under the SHS Program
geography allows: Bangladesh
instrument allows: Guarantee / credit enhancement, Grant / technical assistance, Senior debt, Debt
sector allows: Utility-scale renewables, Clean cooking, Climate assets, Solar home systems / pay-as-you-go, Mini-grids, Commercial and industrial solar, Solar irrigation / productive use, Energy efficiency
tenor_years only: –9 (for Senior 

[21] Fareast Finance & Investment Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: Far-East Finance & Investment Limited.
Description: Non-bank financial institution licensed by Bangladesh Bank under Finance Company Act; diversified financial services — website not resolving at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Climate assets

[22] Pentagreen Capital Fund Management Pte. Ltd. Type: Asset Manager / Fund. Home market: Bangladesh.
Description: AVPN member (corporate-financial-institutions); active in: Bangladesh, Indonesia, Philippines, Thailand, Vietnam. Financing: debt.
geography allows: Thailand, Indonesia, Philippines, India, Bangladesh, Vietnam, Cambodia
instrument allows: Subordinated / mezzanine debt, Debt, Guarantee / credit enhancement, Senior debt
sector allows: Utility-scale renewables, Energy efficiency, EV charging, Electric mobility, Electric cars and fleets

[23] Trellis. Type: Asset Manager / Fund. Home market: global.
Description: Catalytic capital provider for climate infrastructure
geography allows: Vietnam, East Africa, Africa, Philippines, Bangladesh, Indonesia, Thailand, Pakistan, Japan, Global
instrument allows: Debt, Grant / technical assistance, Equity (direct), Senior debt
sector allows: Climate-smart agriculture, Electric mobility, Distributed and utility power

[24] Bangladesh Krishi Bank. Type: State-Owned / Policy Bank. Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, MSME equipment finance, Climate assets

[25] Meridian Finance & Investment Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: BB-licensed multi-product NBFI (2015); corporate/SME/consumer + Shariah finance.
geography allows: Bangladesh
sector allows: Climate assets, Consumer durable finance, MSME equipment finance

[26] CAPM Venture Capital and Finance Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
geography allows: Bangladesh
sector allows: Climate assets

[27] Caritas Bangladesh. Type: Microfinance Institution (MFI). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
ticket_usd allows: 15–160 (for Senior debt)

[28] Standard Chartered Bangladesh. Type: Commercial Bank (International). Home market: Bangladesh.
Description: Foreign bank branch network of Standard Chartered PLC in Bangladesh.
currency allows: Bangladesh local currency (BDT)
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Utility-scale renewables, Climate-smart agriculture, Climate assets

[29] Dhaka Bank PLC. Type: Commercial Bank (Private Domestic). Home market: Bangladesh.
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate assets, Climate-smart agriculture

[30] Africa Finance Corporation (AFC). Type: Multilateral Development Bank (MDB). Home market: global.
Also known as: AFC.
geography allows: Africa
instrument allows: Equity (direct), Senior debt, Subordinated / mezzanine debt
sector allows: Distributed and utility power
ticket_usd allows: 1000000–20000000

[31] Abdul Monem Group. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Bangladesh conglomerate with diversified business interests including construction infrastructure beverages and other sectors.
Mandate: TARA-pilot-BGD
geography allows: Bangladesh

[32] People's Leasing and Financial Services Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank; leasing and financial services — no website URL confirmed at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: MSME equipment finance, Climate assets, Motorcycle finance (any drivetrain), Consumer durable finance

[33] Bangladesh Industrial Finance Company Limited (BIFC). Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Also known as: BIFC.
Description: Non-bank financial institution licensed by Bangladesh Bank; industrial finance — no website URL confirmed at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Climate assets, MSME equipment finance

[34] N.A. Bangladesh". Type: Commercial Bank (International). Home market: Bangladesh.
geography allows: Bangladesh
sector allows: Climate assets

[35] Union Capital Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank under Finance Company Act; capital and financial services
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Climate assets

[36] Pegasus Capital (Bangladesh). Type: Asset Manager / Fund. Home market: Bangladesh.
Also known as: Bangladesh.
geography allows: Bangladesh

[37] Leading Asia's Private Infrastructure Fund (LEAP). Type: Non-Bank Financial Institution (NBFI). Home market: global.
Also known as: LEAP.
Description: Joint ADB-JICA infrastructure co-financing fund for private sector projects across Asia | Total Annual Commitments: $1.5 billion (LEAP 2) | Cli Fi Commitments: ~$800M-1.2B
geography allows: Philippines, Thailand, Indonesia, Bangladesh, India, Vietnam, Asia, Japan, Pakistan
instrument allows: Senior debt, Equity (direct), Subordinated / mezzanine debt, Debt
sector allows: Utility-scale renewables, Energy efficiency, Distributed and utility power

[38] Hum Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Credit platform
instrument allows: Subordinated / mezzanine debt

[39] Agrani SME Finance Company Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank; SME-focused financing — no website URL confirmed at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: MSME equipment finance, Climate assets

[40] Architect Capital. Type: Non-Bank Financial Institution (NBFI). Home market: global.
Description: Provides specialized lending solutions for technology companies
instrument allows: Subordinated / mezzanine debt, Senior debt
ticket_usd allows: 5000000–20000000

[41] International Leasing and Financial Services Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank; leasing and financial services — no website URL confirmed at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: MSME equipment finance, Climate assets

[42] AT Capital Management Limited. Type: Asset Manager / Fund. Home market: Bangladesh.
geography allows: Bangladesh

[43] Srizony Bangladesh. Type: Strategic Corporate / Captive Finance. Home market: Bangladesh.
Description: Non-governmental organization (NGO); IDCOL partner organization for solar home system program; accounted for 5% of SHS installations under IDCOL program as of March 2014
Mandate: IDCOL SHS partner organization; micro-credit distribution of solar home systems
geography allows: Bangladesh
instrument allows: Senior debt
sector allows: Climate-smart agriculture, Solar home systems / pay-as-you-go, MSME equipment finance, Residential rooftop solar, Consumer durable finance

[44] Reliance Finance Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank — website www.reliancefinance.com.bd not resolving at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: Climate assets

[45] Circulate Capital. Type: Asset Manager / Fund. Home market: global.
Description: Focus on plastic reduction and circular economy
geography allows: Philippines, Indonesia, Pakistan, Vietnam, Bangladesh, Thailand, Global
instrument allows: Senior debt
ticket_usd allows: 500000–2000000

[46] Barclays. Type: Commercial Bank (International). Home market: global.
Description: UK bank; climate finance & advisory
geography allows: Philippines, Vietnam, Pakistan, Thailand, Indonesia, Bangladesh, Japan
instrument allows: Debt

[47] Pact. Type: Foundation / Philanthropy. Home market: global.
Description: US NGO/charity with development programs across Asia including TARA markets.
geography allows: Bangladesh, Vietnam, Indonesia

[48] Anchorless Bangladesh. Type: Asset Manager / Fund. Home market: Bangladesh.
geography allows: Bangladesh

[49] Premier Leasing & Finance Limited. Type: Non-Bank Financial Institution (NBFI). Home market: Bangladesh.
Description: Non-bank financial institution licensed by Bangladesh Bank; leasing and finance — website plfl.com.bd not resolving at time of research
Mandate: TARA-pilot-BGD
geography allows: Bangladesh
sector allows: MSME equipment finance, Motorcycle finance (any drivetrain), Climate assets
