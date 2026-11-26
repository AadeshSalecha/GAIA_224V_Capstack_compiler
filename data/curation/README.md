# GAIA duplicate-institution analysis and ID lookup

Read-only analysis (SELECT only) of Supabase project `mpraefffesshegofgfbr`, run 2026-11-11. No data was changed.

Files:
- `merge_map.csv`: one row per member of each reviewed group.
- `id_lookup.csv`: Task 2 lookups (DFIs and interviewed institutions).

## Method

1. Built scope set S (4,608 active rows; 950 with evidence; 1,076 Spine/Global) using the long-tail and evidence rules from the brief.
2. Generated candidate pairs/groups by five signals (SQL below). pg_trgm is installed.
3. Judged each candidate by reading name, country, category, website and a ~100 character description snippet. Names only; no contact data was read or recorded.
4. Checked every proposed same-entity pair against `fuzzy_pair_verdicts` (all 54 rows have verdict DISTINCT). No same_entity pair appears there. One DISTINCT pair (BRAC Bank PLC vs the MRA-licensed "brac" MFI) is consistent with this work: BRAC Bank is not grouped with the BRAC NGO/MFI rows.
5. Proposed primary = most evidence types (dossier, web_research score, transactions), then longest combined text (description + mandate + preference notes + track record), then non-REVIEW category, then shorter name.
6. `unique_fields_contributed` compares each non-primary row to its primary field by field (empty in primary but present in member; description flagged "different text" when the first 40 characters differ). Evidence rows are listed as "re-point on merge".

### Conventions in `merge_map.csv`
- `relation` = the row's relation to the group's primary. The primary row itself is `same_entity`.
- `related` rows (local subsidiary, branch, programme, fund, parent) must NOT be merged. They sit in the same group only so the link is recorded.
- Groups starting `R-` are related-only clusters; the first listed row is the anchor (usually the parent) and is marked primary only as an anchor.
- Groups ALACAP, GOOGLE, MARUBENI, SMINV, JGSUMMIT, SANMIGUEL have a single same_entity row (self) and are related-only in effect.
- `proposed_alias` on a non-primary same_entity row = that row's name plus any acronym in parentheses. On a primary row it holds extra aliases to add (marked "add to primary").
- `category_conflict` also fires (marked "no member conflict") where all members share a category that looks wrong.

## Candidate-generation SQL (as run)

Common prefix (scope set S with normalised name and registrable domain):

```sql
with ev as materialized (
  select canonical_id from cefr_dossiers
  union select canonical_id from sector_scores where basis='web_research'
  union select investor_canonical_id from transactions
  union select counterparty_canonical_id from transactions where counterparty_canonical_id is not null),
s as materialized (
  select v.canonical_id id, v.name, v.inferred_country ctry, v.investor_type_resolved cat, v.website,
         (v.canonical_id in (select canonical_id from ev)) hev
  from v_institutions v
  where status='active' and (
    not (investor_type_resolved in ('Rural / Community Bank','Microfinance Institution (MFI)')
         or (investor_type_resolved like 'Non-Bank%'
             and (investor_type_raw in ('Specialized Lender','Fintech / Digital Lending') or investor_type_raw is null)))
    or v.canonical_id in (select canonical_id from ev))),
n as materialized (
  select *,
    nullif(trim(regexp_replace(regexp_replace(regexp_replace(lower(regexp_replace(name,'\([^)]*\)','','g')),
      '\m(ltd|limited|plc|inc|incorporated|pt|tbk|co|corp|corporation|llc|sa|ag|gmbh|bv|nv|company|the)\M','','g'),
      '[^a-z0-9 ]',' ','g'),'\s+',' ','g')),'') nn,
    case when website ~ '\.' then regexp_replace(regexp_replace(split_part(regexp_replace(lower(website),'^[a-z]+://',''),'/',1),
      '^www\d*\.',''),'^(.*\.)?([^.]+\.(co|com|org|gov|ac|or|go|net|edu)\.[a-z]{2})$|^(.*\.)?([^.]+\.[a-z]+)$','\2\5') end dom
  from s)
```

Signals:

```sql
-- 1 identical normalised name
select a.id, b.id from n a join n b on a.nn=b.nn and a.id<b.id;
-- 2 same registrable domain (groups of 2..6 rows, >1 distinct flattened name, generic domains excluded)
select dom, string_agg(id||':'||name, ' | ') from n
where dom is not null and length(dom)>4 and dom not in ('linkedin.com','facebook.com','google.com','twitter.com',
  'wikipedia.org','bloomberg.com','crunchbase.com','instagram.com','youtube.com','x.com','wordpress.com','weebly.com','blogspot.com')
group by dom having count(*) between 2 and 6 and count(distinct regexp_replace(lower(name),'[^a-z0-9]','','g'))>1;
-- 3 alias equality (aliases from institution_aliases plus the row's own flattened name; aliases shared by 4+ rows dropped as noise)
select x.canonical_id, y.canonical_id from institution_aliases x join institution_aliases y
  on x.alias_norm=y.alias_norm and x.canonical_id<y.canonical_id where length(x.alias_norm)>3;
-- 4 acronym in "(ACR)" or "ACR - Full Name" / "ACR / ..." patterns equal to another row's name
--   (extract with regexp_matches(name,'\(([A-Za-z][A-Za-z0-9&\.\- ]{1,11})\)','g') and split_part on ' – ', ' - ', ' / '),
--   joined to rows whose name before the first "(", dash or slash equals it.
-- 5 trigram similarity >= 0.6 on a second normalisation (adds public/company/joint/stock to the stop list),
--   same country or one side Spine/Global, at least one side Spine/Global or with evidence
select a.id, b.id, similarity(a.nn,b.nn) from n a join n b
  on a.id<b.id and a.nn<>b.nn and (a.hev or b.hev or a.ctry in ('Spine','Global') or b.ctry in ('Spine','Global'))
 and (a.ctry=b.ctry or a.ctry in ('Spine','Global') or b.ctry in ('Spine','Global')) and similarity(a.nn,b.nn)>=0.6;
```

Evidence flags used for lookups: dossier (D) in `cefr_dossiers`, web research (W) in `sector_scores` with basis `web_research`, transactions (T) as investor or counterparty.

## Counts

| Item | Count |
|---|---|
| Scope set S | 4,608 rows (950 with evidence, 1,076 Spine/Global) |
| Raw candidates: identical normalised name | 86 pairs |
| Raw candidates: shared domain (2-6 rows, differing names) | 161 domains (3 domains with more than 6 rows skipped) |
| Raw candidates: alias equality | 383 pairs (about 29 left after dropping auto-generated country/generic aliases) |
| Raw candidates: acronym patterns | about 170 pair hits (most are country or branch false positives) |
| Raw candidates: trigram >= 0.6 | 912 pairs (591 involve Spine/Global) |
| Groups recorded in merge_map.csv | 141 (89 confirmed same-entity groups, 52 related-only clusters) |
| Rows that would be merged away (same-entity, non-primary) | 97 |
| Related rows recorded (not to be merged) | 98 |
| Groups with a category conflict or flagged mis-tag | 47 |

Confirmed same-entity groups by cause: acronym_vs_full_name 41, spelling_variant 27, global_layer_vs_country_run 16, other 3, former_name 2. (translated_name and same_source_double_entry: none confirmed.)

Confirmed groups by confidence: high 78, medium 10, low 1.

Confirmed groups by category of the primary row: Commercial Bank (Private Domestic) 33, Asset Manager / Fund 8, Bilateral DFI 7, Insurance Company 7, REVIEW 6, Non-Bank Financial Institution 6, Foundation / Philanthropy 4, Strategic Corporate 4, MDB 3, Commercial Bank (International) 3, Credit Guarantor 3, MFI 2, Pension Fund 2, Sovereign Wealth Fund 1.

Notes on cause (inference): 22 of the same-entity groups are Indonesian regional development banks (one short-brand row and one OJK-register legal-name row) and about 10 are Vietnamese banks/lenders with a short row plus a "DFI client" row. These come from different import sources, so a merge rule keyed on website domain plus the "PT BPD" / "Bank <region>" pattern would catch many of them.

## Main findings

- The four known examples are confirmed: British International Investment (3 rows), DEG (2), US DFC (2), Proparco (2).
- Other DFI/MDB duplicates: AIIB (Vietnam row + Spine row), EBRD, FinDev Canada, OeEB, KfW vs KfW Development Bank, UK Export Finance.
- Mis-tagged categories seen while checking (inference, not changed): US DFC 02593, KfW Development Bank, OeEB and BNDES tagged MDB; BRAC Bank and City Bank (Bangladesh) tagged Strategic Corporate; "BIO" tagged Asset Manager.
- Country-subsidiary pairs sharing a name (Bank of India Kenya/Uganda, Access Bank Kenya/Rwanda, Sanlam Allianz, I&M, MUA, ICEA Lion, Mayfair, Watu, Guaranty Trust and others) are separate legal entities and are `related`, not merged.

## Reviewed and rejected (kept distinct, not in merge_map.csv)

- Same name, different institutions: Exim Bank (Uganda) vs Exim Bank PLC (Bangladesh); Southeast Bank (Bangladesh) vs Southeast Bank (SEB) Vietnam; Standard Bank PLC Bangladesh vs Thailand; Prime Bank Bangladesh vs Kenya; Jubilee Life Pakistan vs Kenya; AC Ventures (Indonesia) vs AC Ventures (Ayala, Philippines); National Social Security Fund Kenya / Uganda / Tanzania; SCB (Siam Commercial) vs SCB (SaiGon Commercial); SEB vs Southeast Bank; SVB (South Vietnam Bank) vs Silicon Valley Bank; IIF (Islamic Infrastructure Fund) vs IIF (Indonesia Infrastructure Finance); DBS (Daridra Bimochon Shangstha, Bangladesh MFI) vs DBS Bank.
- Managed funds or programmes (not merged with the parent): ACTIAM-FMO SME Finance Fund, SBI-FMO fund, IFC MCPP and other IFC programmes, KLP Norfund Investments, ADB Ventures / ADB Frontier / ADB-Private Sector Window, MIGA FASTF and the IDA-MIGA facility, "Green financing" programme rows (BNDES, SIDBI, PT SMI, KfW), Indonesia Infrastructure Finance vs IIF.
- Other near names: PT AB Sinar Mas Multifinance vs PT Sinar Mas Multifinance (two licensed companies), Credit Guarantee Fund for SMEs vs provincial guarantee funds, VI Fund I/II/IV, Excelsior Vietnam funds, Lakeshore and Lombard funds, NRB Bank vs NRBC Bank (DISTINCT verdict), Fukuoka/Shizuoka and similar bank pairs, asset managers sharing the words "Asset Management" or "Capital Partners".

## What was NOT checked

- Rows outside scope set S were not scanned for duplicates (only Task 2 searched all 12,164 active rows). Duplicates inside the long-tail rows, or between S and non-S rows, are not covered.
- Merged/excluded rows (`status` not active) were ignored; `merged_into` chains were not reviewed.
- Judgements use names, websites and a ~100 character snippet only. Full descriptions, dossiers and transaction counterparties were not read; no external web lookups.
- Domain groups with more than 6 rows (3 domains) were skipped; domains were extracted by a regex, not a public-suffix list. Rows with no website were found only by name, alias, acronym or trigram signals.
- Trigram matching ran on a pruned set (at least one side Spine/Global or with evidence); same-country, no-evidence, non-global pairs were only reviewed at similarity 0.72 and above.
- Foreign-bank branch rows in Vietnam (Hanoi vs HCMC) and Indonesia/Philippines/Thailand branches were treated as related, not merged; whether the owner wants branches merged into one legal entity is a policy decision.
- Aliases already in `institution_aliases` were used as a signal but proposed aliases were not de-duplicated against that table.
- No attempt to decide the final category of merged groups; `category_conflict` gives a suggestion only.
- `unique_fields_contributed` is based on field presence and the first 40 characters of the description, not a full text diff; `*_mapped` fields were treated as present when non-empty.

## Low-confidence and medium-confidence groups for human review

Low:
- PRUDENTIAL: "Prudential" (empty row) could be Prudential plc or Prudential Financial (PGIM). Merged into plc by name only.
- ALACAP: ALA Capital Limited in Kenya and Uganda, identical names, probably separate licensed entities (recorded as related).
- MARUBENI: combined "Marubeni Corporation + Marubeni Ventures" row vs Marubeni Ventures (recorded as related).
- R-INFRACO (InfraCo vs InfraCo Asia), R-ALLSPRING, R-CROSSB: relationships unverified.

Medium (confirmed same entity but worth a check):
- BRAC (NGO vs MRA-licensed MFI; category decides long-tail status; the fuzzy verdict list keeps BRAC Bank separate).
- DHAMANA (Kenya vs Tanzania "Limited" row; may be a local entity).
- ZEPRE (Kenya vs Rwanda; Rwanda row may be a regional office).
- ATIDI is high; CANCLIMATE (renamed facility, inconsistent categories; may belong under fund_or_facility), KFW (KfW vs its development division), NUVEEN, ALLSTATE, 3CAIRNS, KRUNGSRIFC, KAIZEN.
- Task 2 rows with unconfirmed identity: Alterra (02075 is "CPI", 01915 is "Alterra"), both name-only REVIEW rows with no description or website.

## Task 2 summary

See `id_lookup.csv`. Not in GAIA: Monetary Authority of Singapore / FAST-P, Green Guarantee Company, Ecofy (India). Found only as country run, with no Spine/Global parent: FMO (Pakistan-tagged row only), Standard Chartered (country branch/subsidiary rows only), GCF (Pakistan-tagged), PIDG (Bangladesh-tagged). DFC, BII, DEG, Proparco, AIIB, OCB, PT SMI and Dhamana each have 2-3 rows.

## REVIEW row categorisation (2026-11-11)

Method: read-only SELECT of all 452 active rows in public.v_institutions with investor_type_resolved='REVIEW' (419 in Spine/Global, 33 country-layer). Each row was categorised by Claude from its own text and general knowledge of the institution (basis gaia_text or well_known). No web searches were run (0); opaque name-only rows were marked UNKNOWN/review instead of guessed. Optimised for recall: keep=yes whenever plausibly a capital provider. Output: review_categories.csv (452 rows = 452 query rows). Nothing was written to the database.

Counts by proposed_category:
- Asset Manager / Fund: 150
- UNKNOWN: 46
- NOT_A_CAPITAL_PROVIDER: 39
- Commercial Bank (Private Domestic): 33
- Non-Bank Financial Institution (NBFI): 28
- State-Owned / Policy Bank: 28
- Strategic Corporate / Captive Finance: 22
- Sovereign Wealth Fund: 22
- Pension Fund: 16
- Insurance Company: 16
- Foundation / Philanthropy: 14
- Commercial Bank (International): 9
- Apex / Wholesale Fund: 7
- Multilateral Development Bank (MDB): 7
- Bilateral Development Finance Institution: 7
- Family Office: 6
- Credit Guarantor (non-DFI): 2

Counts by keep:
- yes: 367
- review: 46
- no: 39

Counts by confidence:
- high: 252
- medium: 119
- low: 81

Counts by basis:
- gaia_text: 271
- well_known: 181

Rows needing human review (keep=review, UNKNOWN; 46):
TARA-01860 (20 Gates), TARA-01861 (24AM), TARA-01866 (8090), TARA-01869 (A-CAP), TARA-01898 (AI Collaborative), TARA-01903 (Alagna), TARA-01979 (Bayshore), TARA-01983 (Bergman), TARA-01988 (Beyond zero), TARA-01999 (BLOC power), TARA-02001 (Blue earth), TARA-02004 (Blue Elephant), TARA-02029 (Camco Clean Energy), TARA-02064 (Climate Lead), TARA-02071 (Cool Climate Collective), TARA-02075 (CPI), TARA-02078 (CREO), TARA-02099 (DPI), TARA-02109 (EcoShift Collective), TARA-02124 (Element), TARA-02129 (Empower New Energy), TARA-02165 (Fingreegreen), TARA-02177 (FOUNT), TARA-02196 (Getti), TARA-02228 (GUS), TARA-02233 (Hellios), TARA-02237 (High Tide), TARA-02293 (KlirMark), TARA-02313 (Lionhead), TARA-02334 (Mercury), TARA-02381 (Nysno), TARA-02402 (Optimum Green UAE), TARA-02406 (Overlap Holdings), TARA-02411 (Parteach), TARA-02415 (Pegasus), TARA-02417 (Perl Street), TARA-02418 (Persistent), TARA-02456 (Relidano), TARA-02459 (Rising Tide), TARA-02494 (SIMA), TARA-02894 (PT Cavron Global), TARA-06227 (Government of Indonesia), TARA-06444 (Bach Khang Viet Nam Company Limited), TARA-06481 (Global Green Growth Institute (GGGI)), TARA-06580 (Zarea Limited), TARA-KE-COOPERATIVEALLIANCEKENYACAK (Cooperative Alliance of Kenya (CAK))

Also worth a check: low-confidence keep=yes rows (see confidence column) and suspected duplicates noted in the note column (e.g. AIMCo x2, ABSA x2, Cerberus x2, Allspring x2, Galvanize x2, Three Cairns x2, Hannon Armstrong x2, NextEra x2, Norfand likely Norfund).

## Web check of UNKNOWN rows (2026-11-11)

Scope: the 46 `UNKNOWN` / `keep=review` rows in `review_categories.csv`, plus TARA-02541 ("Tara"). Only those rows were edited (basis set to `web`); row count stays 452.

Counts (UNKNOWN rows): before 46, after 22.
- Resolved 24: Asset Manager / Fund 12, NOT_A_CAPITAL_PROVIDER 10, Foundation / Philanthropy 1 (High Tide), State-Owned / Policy Bank 1 (Nysno).
- NOT_A_CAPITAL_PROVIDER: BLOC power, Climate Lead, CPI, CREO, Perl Street, PT Cavron Global, Government of Indonesia, GGGI, Zarea Limited, Cooperative Alliance of Kenya. Overall `keep=no` rises 39 to 49; `keep=yes` 367 to 381; `keep=review` 46 to 22.
- TARA-02541 "Tara": now Foundation / Philanthropy (yes, low), probably Tara Climate Foundation (Singapore); an internal programme cannot be ruled out from the name alone.

Searches: about 45 name-only web searches (one per row, a few with a second angle), using generic context words (investor, fund, climate, family office). No organisation or person names were included in queries. Search results are noisy aggregator pages, so several matches are medium/low confidence and flagged "probably" in the note; Hellios (probable misspelling of Helios Investment Partners) is low.

Still UNKNOWN (22; no match or several unrelated organisations share the name): 20 Gates, 24AM, A-CAP, AI Collaborative, Alagna, Bayshore, Bergman, Blue Elephant, DPI, EcoShift Collective, Element, Fingreegreen, Getti, GUS, KlirMark, Lionhead, Mercury, Optimum Green UAE, Parteach, Relidano, Rising Tide, Bach Khang Viet Nam Company Limited. These need a manual look at the source list or contact details.

## Unlinked role-tag pool: resolution and new providers (2026-11-11)

Files: `pool_resolution.csv` (one row per distinct pool institution) and `new_providers.csv` (new rows, ids `G224-00001` to `G224-00041`, a separate id space; none exist in GAIA). Script: `build_pool_csvs.py` (session scratchpad). All DB work was read-only SELECT.

Selection SQL (pool rows):

```sql
select pool_id, name, cefr_role, scale_expected, geo_raw
from public.cefr_role_tags
where canonical_id is null
  and cefr_role in ('enabler_guarantor','enabler_dfi','asset_owner','enabler_conglomerate_fo')
  and scale_expected >= 0.5
order by lower(name);
```

The brief named the role `conglomerate_fo`; the table value is `enabler_conglomerate_fo`. Unlinked rows with scale >= 0.5 in scope: asset_owner 3, enabler_conglomerate_fo 10, enabler_dfi 52, enabler_guarantor 26 (total 91, below the 150 threshold, so no restriction was needed). Other roles with scale >= 0.5 (not_relevant 130, originator_bank 19, originator_nonbank 34) were out of scope. The 91 pool rows reduce to 87 distinct institutions: SanlamAllianz Re (2 rows), Fanisi (3 rows) and Klinchenberg (2 rows) were merged.

Matching: pg_trgm `similarity(lower(name), normalised pool name) >= 0.45` against `institutions` (all statuses) and `institution_aliases.alias_norm`, top 3 per row; plus substring probes on acronyms and distinctive tokens (about 90 keywords); merged rows followed through `merged_into` (e.g. TARA-01920 to TARA-01900, TARA-02171/TARA-01058 to TARA-01188, TARA-02457/TARA-06530 to TARA-06403). Judgement was by reading candidates; subsidiaries and parents were not equated.

Counts by verdict (87): new 41, related_existing 16, existing 8, not_a_capital_provider 11, unresolved 7, junk 4. (`unresolved` is an extra verdict for names that could not be confirmed on the web.)

New rows by category (41): Asset Manager / Fund 13, Strategic Corporate / Captive Finance 9, Apex / Wholesale Fund 5, Insurance Company 4, Credit Guarantor (non-DFI) 4, Non-Bank Financial Institution (NBFI) 4, Multilateral Development Bank (MDB) 1, Pension Fund 1.

Searches run: about 55 name-only web searches plus 2 page fetches (one 404), roughly one per institution, using generic words such as reinsurance, guarantee, fund, about. No Hyfin, GAIA or personal names were used. Most details come from search-result summaries of official, DFI, EIB/EDFI/GCF and press pages; an official site was fetched only for Africa Re.

Unresolved (no row written): Kilimo Kwanza Fund (KKCF), Mwalimu Julius Nyerere Memorial Trust Fund (credit guarantee), SIDO SME Credit Guarantee Scheme, Selecta one, DI Frontier Fund 2, Klinchenberg / Klinchenberg B.V., NorFinance.

Caveats:
- Related-existing parents were not duplicated as new rows: Allianz units, AIG UK, Zurich Insurance Company Ltd (Group TARA-02622 exists), SBP CGS, PCGC (successor NCGCL TARA-00701), JFC SME unit, fund vehicles of AfricInvest, AIIM, Acumen, ECP, responsAbility, FMO/Novastar, Ireme Invest. Two new rows are parent holdings of GAIA subsidiaries: Co-operative Holdings (G224-00009) and Liberty Kenya Holdings (G224-00011).
- Business Development Fund Rwanda is being integrated into BRD from 31 Dec 2025; KUSCCO is in financial distress; REPP 2.0 countries exclude the pool geo (Kenya); several fund and facility rows (FEI, AWID, 57 Stars, Africa Power Platform) are confidence low or medium.
- The eight conglomerate rows (Bakhresa, IPP, Mara, Mehta, MeTL, Mukwano, Sarrai, Taifa) are operating groups whose capital-provider role was not verified (confidence low); founder and family names were left out, and two pool names containing personal names were shortened to "IPP Group" and "Taifa Group" in the CSVs.
- Pool geo_raw values are noisy (many "Rwanda (one of several)") and are carried as is. hq_country and website are blank where not seen in sources. TARA-02233 "Hellios" may be Helios Investment Partners (see G224-00020).
- Mandate text is blank where sources gave no product or limit detail; no ticket sizes or tenors were inferred. Reported figures come largely from news and search summaries and are approximate.

## Added during import (2026-11-12)

- **Review-flagged duplicates.** `review_categories.csv` notes named duplicate pairs that `merge_map.csv` lacked. Appended at medium confidence, not web-checked: `RV-ABSA`, `RV-BLUEEARTH`, `RV-CERBERUS`, `RV-GALVANIZE`, the `Norfand` row into `R-NORFUND`, and `RV-HELIOS` (a single row named "Hellios" given the alias "Helios Investment Partners"). "Engie" / "Engie New Ventures" and "NextEra Energy" / "NextEra Energy Resources" were left separate: they are parent and unit, not the same entity.
- **`extra_aliases.csv`.** Two owner-confirmed aliases (Tara Climate Foundation, Climate Policy Initiative) and 102 name variants from the orphan check below. Loaded by `scripts/load_gaia.py`.
- **Orphan check (`orphan_candidates.csv`, written by `archive/orphan_candidates.py`; `orphan_resolution.csv`).** 169 ids exist in GAIA's raw source rows but have no institution row. 54 matched a provider by normalised name. A subagent judged the other 115 from names and read-only lookups in the local database, with no web checks: 102 are name variants of an existing provider (90 high confidence, 12 medium; the medium ones are mostly product-line or branch rows mapped to the parent bank), 7 are different long-tail entities, and 6 may be institutions GAIA lost (MBK Guarantee, three Vietnam branches of foreign banks, and two unclear Japanese names). No provider was created from them.


## Partner genesis (2026-11-26)

`partner_genesis.json` is an allowlisted institution-only projection of the reviewed 158-row partner genesis manifest. It contains six same-entity merge pairs, existing public institution labels, rejected alias associations, canonical metadata and typed entity links. Prose basis fields, raw CSV notes, people, candidate descriptions and private Warm data are deliberately absent. Rebuilds use `scripts/genesis.py`; publication applies the same approved corrections. Source priority membership itself belongs to the shared registry, not a second compiler list.
