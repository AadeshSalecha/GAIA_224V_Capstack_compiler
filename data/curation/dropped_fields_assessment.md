# Dropped fields assessment (GAIA, Supabase mpraefffesshegofgfbr)

Read-only SELECTs, run 2026-11-11. Scope = status 'active' minus long tail (investor_type_resolved 'Rural / Community Bank' or 'Microfinance Institution (MFI)', or 'Non-Bank%' with investor_type_raw 'Specialized Lender' / 'Fintech / Digital Lending' / null). In scope: 4,445 of 12,265 institution rows (12,164 active). "Category" was read as `v_institutions.investor_type_resolved`.

## Verdict table

| Item | What it is | Coverage in scope | Verdict | Reason |
|---|---|---|---|---|
| institutions.tier | Priority tier from the TARA pilot sheets (ID, JP, BGD, PK, TH); not a global ranking | 205 of 4,445 (4.6%) | DROP (or keep as `pilot_tier` smallint, 1-3, only if cheap) | Only filled for 5 pilot layers, 0 rows in PH, VN, Africa, Spine, MarketIntel. 64 MFIs and 31 rural banks are tiered. Weak link to evidence. Dirty. |
| source_records | Raw original-sheet rows (14,145) | 785 in-scope ids have more than one row | DROP the table; optionally backfill ~51 descriptions and ~92 websites into institutions first | Extra rows rarely add anything (see Q2). Row_json has the same 38 columns as institutions. |
| family_control / family_controlled | Family-ownership tag from `family_control_tags.csv` | 71 rows (63 with text flag), all active | KEEP (flag + family name only) | Cheap, unique signal (owner family), clean keys. Evidence is weak ("known" or a URL), so keep confidence, drop evidence. |
| validation_status | Mixed bag: sheet "verification" status plus codes | 4 usable buckets | DROP, replace by a derived `verified` enum | 89% 'not required'; not a verification signal. |
| website_provenance_raw | JSON of how a website was found (url, serper source) | 2,291 (52%) | DROP | Provenance of a lookup; url duplicates `website`. |
| source_url_status | HTTP status of source_url | 2,198 (49%); 6,004 of all rows 'no-check' | DROP | Same signal family as website_status; low value. |
| internal_source_sheet | Name of the origin sheet or list | 2,676 (60%) | DROP (lineage only; keep `layer`/`source` if kept) | Free text, includes Thai-language and file names. |
| tech_stack | 'Hardware', 'Software' etc. | 224 (5%) | DROP | Sparse, vague. |
| stage_mapped | Investment stage (All, Growth, Corporate, Project Stage) | 654 (15%) | KEEP only if matching uses stage; else DROP. Inference: marginal | Matching-relevant dimension but sparse. |
| engagement_status | CRM status | 38 (0.9%) | DROP | Nearly empty. Inference: belongs in a CRM, not the knowledge layer. |
| cefr_dossiers.exclude_reason | CORE-originator pilot relevance verdict, free text | 133 total; 100 in scope (19 have no canonical_id) | KEEP as `cefr_excluded` flag + text | Not "not a capital provider"; see below. |
| cefr_dossiers.non_traditional | Flag for non-traditional capital provider (e.g. enabler_dfi / On-Lending) | 256 true; 125 in scope | KEEP (boolean) | Cheap, useful for matching. |
| cefr_dossiers.audit_note | Reviewer audit comment (research QA) | 121; 77 in scope | DROP (or fold into notes) | Process notes. |
| cefr_dossiers.role_note | Role rationale | 27 | DROP | Sparse. |
| cefr_dossiers.verification | JSON {result, checked_on, website_checked} | 13 | DROP | Sparse. |
| cefr_dossiers.source_lists | JSON list of source lists (gaia_deduped, gaia_unconfirmed) | 924 | DROP | Lineage only. |
| cefr_dossiers.tara_outbound | JSON list of outbound vehicles (market, vehicle, CORE relevance, cite) | 34 real of 140 non-null | KEEP only if track record text is thin; otherwise DROP | Rich but tiny. Inference: marginal. |
| cefr_dossiers.hq / website | HQ text, URL | 924 / 923 | DROP | Duplicates institutions.hq_location / website (inference; not compared row by row). |
| cefr_role_tags (null canonical_id) | LLM role tags run 2026-09-27 to 10-10, one model | 5,324 of 16,623 | KEEP as a staging pool, not imported | Mostly Africa (TZ, UG, KE) long tail; 110 non-originator rows have scale >= 0.5. |
| category_overrides / llm_classifications | Category provenance | 142 / 1,186 rows | KEEP one `category_confidence`; DROP note/method | See Q8. |
| url_checks / search_trends | Website probes and search volume | 5,180 / 8,841 | DROP | Reflected in website_status / search_volume (see Q9). |

## Supporting numbers

### 1. tier
- 310 rows carry a recognised value ('1' 124, '2' 125, '3' 46, 'Tier 2' 10, 'Tier 3' 5). Garbage: 'No investmen...' 10, URLs 2, 'Registry → B...' 1 (13 total). 205 of 310 tiered rows are in scope.
- Layers: all tiered rows are in TARA-pilot-ID (114), BGD (75), JP (78), PK (17), TH (16), BD (3) and 7 'not required'. Zero in DHAMANA-*, Spine, MarketIntel, PH, VN, Global-catalytic.
- 'Tier 2'/'Tier 3' spellings occur only in TH. Provenance is 'registry-sourced' for all of the top groups; source_type is mixed (apex, banks, raw, deals, dfi, candidates); internal_source_sheet is mostly sheets like C-Apex, A-Banks, E-Deals, D-DFI.
- Categories: MFI 64, Strategic Corporate 55, NBFI 44, Private Commercial Bank 42, Rural/Community Bank 31, State/Policy Bank 28, Asset Manager 14.
- Evidence correlation (all rows): untiered 11,942 rows have 480 web_research scores (4.0%), 451 dossiers (3.8%), 145 transactions (1.2%). Tier 1 (124): 64 (52%), 51 (41%), 17 (14%). Tier 2 (125): 27 (22%), 44 (35%), 26 (21%). Tier 3 (46): 10 (22%), 19 (41%), 4 (9%).
- Inference: tier is a per-pilot-sheet ranking by TARA team (Indonesia and Bangladesh sheets), not a Hyfin-wide priority. It correlates with evidence mainly because pilot rows got the research. Tier 1 and 3 do not separate cleanly on evidence. Integer 1-3 conversion is possible (strip 'Tier ', null the 13 garbage) but the meaning differs per country.

### 2. source_records
- row_json has the same 38 keys in every row: the original sheet columns (Description, Investment criteria/mandate, Preference Notes/Specialization, CORE-relevant portfolio/track record, Min/Max Check Size, AUM ($B), Website, Structure (raw/mapped), Sector/Vertical (raw/mapped), Target Geography (raw/mapped), HQ Location (raw/mapped), Tier, Validation status, Engagement ..., Registry Data (raw), plus _source_path, _source_type, _inferred_country). So no field exists there that institutions lacks, except Registry Data (raw) (not analysed).
- 1,306 multi-row ids: 785 in scope, 34 absent from institutions.
- Per field, in-scope multi-row ids, (source row non-empty while institution empty / source row more than 1.5x longer / differs at all). Empty = null, '', 'nan', 'None'.

| Field | Fills empty | >1.5x longer | Differs |
|---|---|---|---|
| description | 51 | 8 | 105 |
| mandate | 27 | 10 | 33 |
| preference notes | 54 | 15 | 71 |
| track record | 30 | 6 | 34 |
| min check | 2 | 0 | 2 |
| max check | 3 | 1 | 5 |
| AUM | 8 | 10 | 10 |
| website | 92 | 4 | 71 |
| structure raw | 44 | 17 | 57 |
| sector raw | 45 | 8 | 49 |
| geography raw | 18 | 8 | 36 |
| HQ raw | 14 | 26 | 151 |

  Counts are distinct institutions per field (not summed). Most differences are formatting (e.g. website with or without www, HQ text).
- Examples (truncated): TARA-00005 institution description empty, source row has "Non-bank financial institution with 36-year legacy; recognized pioneer in sustainable financing and customer-c..."; TARA-00007 same pattern ("Leading non-banking financial institution in Bangladesh offering diverse financing solutions including auto lo..."); website case (TARA-00007): source "https://www.phoenixfinance.com.bd/" vs institution "https://phoenixfinance.com.bd/" (www-only difference).
- Absent ids: 188 distinct canonical_ids in source_records are not in institutions (224 rows; 187 are TARA-*). 58 match an institution by exact name (duplicates/deal rows like bKash follow-on), 130 do not. Sample of unmatched names: Bangkok Bank PCL (BBL), Allied Bank Ltd., AIA Vietnam, ANZ Bank (Vietnam) Limited, Adira Finance, Amartha Mikro Fintek, Bangladesh Venture Capital Limited, ACB Leasing, Asia Sermkij Leasing PCL, Advans Pakistan Microfinance Bank. Some are real institutions that were dropped, mostly MarketIntel-sourced (78 ids) and TH layers. Inference: many are likely present in GAIA under a variant name (fuzzy match not done), so a name-matching pass is needed before concluding they are missing.

### 3. family_control
- 71 rows, all active, keys on all: family, source, evidence, control (all 'true'), confidence (HIGH 63, MED 8). family_controlled text is filled for 63 (all HIGH); the 8 MED rows have it null.
- Source: 'family_control_tags.csv' for all 71. Evidence: mostly the word 'known' (only 8 longer than 20 chars; one is a URL, e.g. THACO).
- Category: 69 Strategic Corporate / Captive Finance, 2 Family Office. Countries: PH 26, PK 12, BD 11, TH 10, ID 7, VN 5.
- Examples: Bakrie Group (Indonesia, Bakrie family), Central Pattana (Thailand, Chirathivat family).

### 4. validation_status
- 83 distinct values. 'not required' 10,845; 'pending primary-source verification' 801; 'pending' 350; 'web-verified' 111; 'registry-sourced' 25; 'web-confirmed' 7; 'needs check' 3; null 3; layer or sheet leaks ('TARA-pilot-BGD' 10, 'B-MFI' 8, 'TARA-pilot-TH' 4); about 50 variants of 'not required; EXCLUDED (merged into TARA-xxxx)'/'EXCLUDED (not an entity)'.
- Buckets: not required ~10,900 (89%); pending ~1,150 (9%); web-verified/confirmed ~118 (1%); registry-sourced 25; excluded variants ~50 (duplicates of `status`/`merged_into`); garbage ~25.
- Not a verification signal: 'not required' means no verification needed, not verified. Only ~143 rows have a positive verification mark.

### 5. Fill rates (in scope, n=4,445)
website_provenance_raw 2,291 (JSON string with url and source 'serper-...'); source_url_status 2,198 ('no-check' 6,004 across all rows, '200.0' 3,611, 'error' 174, '404.0' 34); internal_source_sheet 2,676; tech_stack 224; stage_mapped 654; engagement_status 38 ('not contacted', 'Not started', 'open', one named active conversation); website_status 2,698 (of 2,706 with a website).

### 6. cefr_dossiers (924 rows; 104 without canonical_id; 642 in scope)
- exclude_reason: free text on CORE-originator relevance, e.g. "No supplied or web-verified evidence of Pakistan CORE-originator capital deployment; retained for the research" (14), "General insurer/reinsurer; no credit-guarantee or CORE financing instrument is evidenced" (12), "wrong country" (2). So it is a relevance-to-the-CORE-pilot verdict, not a general "not a capital provider" flag. Of 133: 100 in scope, 109 active in institutions, 19 with no canonical_id. Inference: carry it as a soft penalty, do not hard-exclude.
- non_traditional 256 (125 in scope); audit_note 121 (77 in scope; "Task 2a: confirmed HBL has no Bangladesh-specific CORE..."); role_note 27 ("CORE evidence is C&I solar lending to an ESCO..."); verification 13 (`{"result":"active; current source ... verified","checked_on":"2026-09-27","website_checked":true}`); source_lists 924 (`["gaia_deduped","gaia_unconfirmed"]`); tara_outbound 140 non-null, 34 real (list of {market, vehicle, core_relevance, cite}); hq 924; website 923.

### 7. cefr_role_tags
- 16,623 rows, one model, runs 2026-09-27 to 10-10. 5,324 have null canonical_id; all sampled sources are `gaia_country_run`; geo mostly Tanzania (regions), Uganda, Kenya, Rwanda.
- Roles of the null-id rows: originator_nonbank 4,033 (avg scale 0.05, avg info 0.07), not_relevant 1,077, enabler_dfi 101, enabler_guarantor 42, originator_bank 36, asset_owner 18, enabler_conglomerate_fo 17.
- Pool worth resolving: 144 null-id rows with scale_expected >= 0.5 and not 'not_relevant'; 110 are not originator_nonbank; 75 of those have no fuzzy name hit in institutions. Examples (role, scale): Zurich Insurance Company Ltd (guarantor, 1.00), IFAD (enabler_dfi, 1.00), SCOR SE (guarantor, 1.00), MAPFRE S.A. (guarantor, 1.00), Swiss Reinsurance (guarantor, 1.00), Battery Smart (originator_nonbank, 0.99), Bboxx Rwanda (0.99), Sun King Financing Limited (0.98), Bakhresa Group (conglomerate_fo, 0.96), Africa Re (guarantor, 0.96), Equity Group Holdings (originator_bank, 0.95), Deutsche Bank AG MRPA (guarantor, 0.95), Japan Federation of Credit Guarantee Corporations (guarantor, 0.95), Allianz Global Corporate & Specialty SE (guarantor, 0.99), AIG UK (guarantor, 0.99). None of the 15 exact-name matches exist in GAIA. Low role_confidence on many insurers (0.32-0.56). Real Dhamana-relevant pool (guarantors and reinsurers), but resolving by name is needed.

### 8. category_overrides / llm_classifications
- v_institutions.category_source: crosswalk 10,914; llm_spine 546; unmapped 463; llm_convergence 204; override_entity_overrides 112; override_dfi_lookup 26. This already gives the method.
- category_overrides 142 rows (1 per id), confidence HIGH/MED, source entity_overrides or dfi_lookup, note often "LLM batch classification 2026-07-17" or a web-search rationale (53 distinct note prefixes).
- llm_classifications 1,186 rows (1 per id), confidence high/medium/low, method llm / llm+web / keyword:x / unknown; 429 spine rows are 'low' with method 'unknown'.
- Inference: category_source is enough for provenance; keeping `category_confidence` (high/med/low) is worth it to flag the 429 weak spine classifications. Notes are rationale text with little reuse.

### 9. url_checks / search_trends
- url_checks 5,180 rows (2026-07-20 to 10-10): status_code, final_url, name_matched (true 155), error. 4,764 join to institutions.website and 9,699 to source_url. website_status already carries the status code. Not reflected: name_matched and final_url. Inference: low value.
- search_trends 8,841 rows: priority_score all, trend_avg_12mo 3,080, error 5,761. 2,280 joined rows have institutions.search_volume; 2,277 equal trend_avg_12mo. 735 rows have a trend but no search_volume in institutions (likely out of scope or later runs). Mostly reflected; the 735 are the only gap.
