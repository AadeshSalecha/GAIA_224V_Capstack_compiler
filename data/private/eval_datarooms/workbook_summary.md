# assetco_master_workbook.xlsx summary (last updated 26 Oct 2026 per Cover)

Parsed from XML (openpyxl absent; no network used).

## Sheets
- **Cover**: title, tab index, pipeline triage rubric (Scalability 40%, Partner 30%, Cash 20%, GAIA 10%), screening score bands, status definitions.
- **Process**: ten-stage gate process from intro call through NDA, internal brief, screening, structure proposal, Fund Forge TA, MOU/LOI, legal, to "financing package for lenders/investors" (stage 10, a deliverable, no named funders).
- **Copy of Screening Tool**: threshold gate plus 7-category scorecard, one block each for XSolar (Advance), SOLShare (Borderline), Inovasi (Decline), DE Energy (Borderline), BasiGo (Borderline), CEFIL (Borderline), Okapi (Advance). The "financing-market depth" score and notes mention local lenders and spreads, rarely by name.
- **Pipeline & Workplan**: master register of ~42 opportunities (AssetCo track and a CMRF track): status, stage, geography, Hyfin role, scores, latest news, next steps, blockers, links to briefs/LOIs/data rooms.
- **Additional Pipeline Candidates**: ~39 originator profiles (mostly EV/e-2W platforms in India, SE Asia, Pakistan) with contacts, financing strategy and past rounds. These are originators and their existing backers, not capital providers matched to an AssetCo.
- **Opps Origination**: ~26 regional VCs and funds that could bring deals (Lightrock, AC Ventures, ADB Ventures, Mirova, etc.), with tier and contact. Deal-sourcing list, not a funder shortlist.

## Data-room matches (Pipeline & Workplan rows)
Gridless (Assessing, Kenya), Ignite Power (Assessing, Tanzania first, Indonesia expansion; NDA pending), Oyika (Assessing, Indonesia), AETP (Assessing, Philippines; primary partner Progress Asia Capital), BasiGo (Cultivating, Rwanda then Kenya), GGI C&I Solar (Bangladesh/Nepal) = the C&I Solar Fund room, XSolar (Active Partnership, Vietnam), LEAP Fund (Solshares) = SOLshare Bangladesh (Active Partnership). The "Bingo" row (Kenya EV and battery-swap) is a different company from BasiGo.

## Are capital providers recorded per AssetCo?
Partly, and only informally. There is no structured "lenders/investors approached or shortlisted" column. Providers appear inside free-text columns (Last, Blocker, Notes) and Screening Tool notes. I extracted the named ones (relations are my inference from the wording) and appended them to `known_providers.csv` with source_file set to the sheet name:
- XSolar: OCB (in_discussion), ADB and IFC (target_named).
- SOLshare/LEAP: Renaissance Philanthropy (in_discussion). Dhaka banks are mentioned but unnamed.
- BasiGo: BII and Bank of Kigali (existing lenders).
- CEFIL (no data room): Tara, ClimateWorks, Growald (approached for grants).
- DE Energy: Trine and FinFund (in_discussion), IOB (hedge deposit bank, other).
- Okapi: Aquila (existing lender), 500 Global Malaysia (target_named).
- Inovasi: PT SMI (target_named). Japan OEMs w/ JBIC: JBIC (target_named, named in the opportunity title).

Nothing is recorded for Gridless, Ignite, Oyika, AETP or GGI. No sheet records a finalised funder for any AssetCo. Funders of CMRF-track originators (for example IFC, BII and Mirova backing ARC Ride) and the Additional Candidates' backers were left out because they are originator investors, not AssetCo funders.
