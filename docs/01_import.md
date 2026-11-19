# 01 — Import from Supabase

Read this when building the export and load scripts. Table shapes are in [db/schema.sql](../db/schema.sql).

## Source

- Supabase project `mpraefffesshegofgfbr` ("GAIA"), schema `public`, as it was before the 2026-11-18 cut-over. Supabase now serves the output of this build ([07_sync_back.md](07_sync_back.md)), so this export describes the original import and no longer runs against it; the snapshot in `data/snapshot/` stays the input to rebuilds.
- Read-only. Never run DDL or writes against it, and never replay the migrations in `GAIA_TARA` (`db/` on branch `retain-gaia-db`); migration 008 clears the audit log.
- Connect with a read-only connection string in `.env` as `SUPABASE_DB_URL`. Export to CSV under `data/snapshot/<YYYY-MM-DD>/` (git-ignored), then load from the CSVs so a build is repeatable without the network.
- Record one `gaia.snapshot` row per export. Every `captured_at` in `gaia.*` is that snapshot time.

## Rules the source imposes

- Join only on `canonical_id`.
- Filter `status = 'active'`. Nothing is ever deleted upstream; merged and excluded rows stay in the table.
- Read from `v_institutions`, not `v_focused`. `v_focused` drops every global-layer row.
- Category is `v_institutions.investor_type_resolved`. Do not use `investor_type_mapped`.
- Global-layer rows have `inferred_country` of `Spine` or `Global`. Store `home_market = null`, `is_global = true`.

## Scope: which institutions are imported

The local database is meant to replace GAIA on Supabase as Hyfin's knowledge layer later ([07_sync_back.md](07_sync_back.md)), so the scope favours recall: a name left out here is a name lost.

Start from active rows of `v_institutions` (12,164). Define:

- **long tail**: category is `Rural / Community Bank` or `Microfinance Institution (MFI)`; or category starts with `Non-Bank` and `investor_type_raw` is `Specialized Lender`, `Fintech / Digital Lending` or null.
- **has evidence**: a `sector_scores` row with `basis = 'web_research'`, or a `cefr_dossiers` row, or the id appears in `transactions` as investor or counterparty.
- **long-tail signal**: `energy_climate = 'yes'`, or `tier` is 1 or 2, or a check size or AUM is filled, or `source_type = 'dfi_dashboard'`.

Import a row if: not long tail, or has evidence, or has a long-tail signal. Global-layer rows are included.

Then remove rows that `data/curation/review_categories.csv` marks `keep = 'no'` (not a capital provider), and apply that file's `proposed_category` to every row whose category is `REVIEW`. Rows it marks `keep = 'review'` are imported with category `REVIEW` and listed in the import log.

Measured on 2026-11-11, before the `REVIEW` removals and before merging duplicates:

| Group | Rows | `scope_reason` |
|---|---|---|
| Not long tail, in the 11 markets | about 3,350 | `core` |
| Not long tail, global layer (includes 452 `REVIEW` rows, most of them global) | about 1,094 | `global` |
| Long tail with evidence | 163 | `evidence` |
| Long tail with a signal only | 180 | `tail_signal` |
| **Imported** | **4,788** | |
| Left out: long tail with no evidence and no signal | 7,376 | |

Do not hard-code these counts; compute them from the scope query, the review file and the merge map.

`in_focus_cohort = true` when the row has evidence, or is listed in `data/curation/id_lookup.csv` with `match_type = 'entity'` (the DFIs in the deal file and the interviewed institutions). That is about 960 rows. Only the focus cohort gets extracted and validated mandates; every other row gets category-default clauses only ([04_mandate_layer.md](04_mandate_layer.md)). The owner plans an enrichment pass before final evaluation to even out information across institutions; it is not part of this build.

After selecting rows, apply the merge map before loading: [02_merge_and_aliases.md](02_merge_and_aliases.md).

## Table mapping

| Local table | Source | Notes |
|---|---|---|
| `gaia.provider` | `v_institutions` | Column mapping below. Backfill empty text fields from `source_records` (see "Backfill and orphan check"). Add `research_summary` from `sector_research.summary`. Add `cefr_role`, `cefr_role_confidence` and the seven `relevant_<market>_p` values from the `cefr_role_tags` row with the highest `role_confidence` per `canonical_id`. |
| `gaia.provider_alias` | `institution_aliases` | `kind = 'gaia'`. Merge and interview aliases are added later. |
| `gaia.label` | `labels` | All 25. |
| `gaia.label_score` | `sector_scores` | Imported providers only. One run exists (`2026-10`). |
| `gaia.evidence` | `evidence` | Parse `as_of` to a date when it is `YYYY`, `YYYY-MM` or `YYYY-MM-DD`; keep the original in `as_of_raw`. |
| `gaia.dossier` | `cefr_dossiers` | Keep `exclude_reason`, `non_traditional`, `tara_outbound`. Drop `contacts`, `warm_intro`, `raw`, `audit_note`, `role_note`, `verification`, `source_lists`, `hq`, `website`. Keep rows with no `canonical_id`. |
| `gaia.deal_history` | `transactions` plus the DFI file | See [03_deal_history.md](03_deal_history.md). |

## Column mapping for `gaia.provider`

| Local | Source column |
|---|---|
| `category`, `category_source` | `investor_type_resolved`, `category_source` |
| `home_market`, `is_global` | from `inferred_country` |
| `source_layer` | `layer` |
| `mandate_text` | `investment_criteria_mandate` |
| `track_record` | `core_relevant_track_record` |
| `structure_raw`, `stage_raw`, `sector_vertical_raw`, `target_geography_raw` | the `*_mapped` columns |
| `min_check_raw`, `max_check_raw`, `aum_raw` | `min_check_size`, `max_check_size`, `aum_usd_b` |
| `is_verified` | true when `validation_status` is a web-verified, web-confirmed or registry-sourced value (about 140 rows); the raw column is not imported |
| `category_confidence` | `confidence` from the `category_overrides` or `llm_classifications` row that set the category; for former `REVIEW` rows, from `review_categories.csv` |
| `pilot_tier` | `tier` parsed to 1–3 (`'Tier 2'` → 2); anything else → null |
| `family_control` | `family_control`, without its `evidence` key |
| `registry_extras` | same, verbatim |
| everything else | same name |

## Backfill and orphan check (uses `source_records`, which is otherwise not imported)

`source_records` holds the raw per-source rows behind each institution, with the same fields in `row_json`.

1. **Backfill.** For an imported institution with more than one source row, if a text field (`description`, `mandate_text`, `preference_notes`, `track_record`, `website`) is empty on the institution and filled on a source row, take the source value. Measured: this fills about 51 descriptions, 92 websites, 54 preference notes, 27 mandates and 30 track records. Do not replace a filled field.
2. **Orphan check.** 169 `canonical_id`s exist in `source_records` but not in `institutions`. Trigram matching finds a near-identical name for 74 and a likely variant for 43; 52 have no match. Most are leftovers of upstream de-duplication, but some may be real institutions that were lost (the unmatched names include large banks). Have a subagent judge the 95 non-exact names against `gaia.provider`: add the name as an alias where it is a variant; list genuine misses in the import log for the owner. Do not create providers from them without the owner's approval.

## `REVIEW` rows

`data/curation/review_categories.csv` covers all 452: 382 `keep = 'yes'` with a category, 22 `keep = 'review'` (still unknown after a web check; import as `REVIEW`), 48 `keep = 'no'` (individuals, operating companies, ministries, regulators, think tanks, a placeholder row; do not import). Rows with `proposed_category = 'ECOSYSTEM_ORG'` are organisations the owner wants kept although they are not capital providers (currently Climate Policy Initiative): import them with `category = 'Ecosystem Organisation'` and `is_capital_provider = false`, give them no mandate clauses, and exclude them from every shortlist. `TARA-02541` is the Tara Climate Foundation, a major Hyfin partner, confirmed by the owner. Only the rows that were unknown got a web lookup; the rest were judged from GAIA's text and model knowledge, and many are low confidence, so carry `confidence` into `category_confidence`. The file's `note` column flags about ten duplicate pairs inside this set and a few misspellings of institutions that have other rows; add any that `merge_map.csv` lacks to the merge map at `medium` confidence before merging.

## Providers GAIA lacks (`data/curation/new_providers.csv`)

Guarantors, reinsurers and DFIs that sat unlinked in `cefr_role_tags` were resolved against GAIA in `data/curation/pool_resolution.csv`:

- `existing` — already in GAIA. Make sure that provider is in scope; add the pool name as an alias if it differs.
- `related_existing` — GAIA has only a subsidiary or parent. Record a `gaia.provider_relation` row once both sides exist.
- `new` — not in GAIA. Load the matching row of `new_providers.csv` as a provider.

Loading a new provider:

- `canonical_id` is the file's `new_id` (`G224-nnnnn`). This id space is this project's own; GAIA never issued these ids. Add a `gaia.provider_id_map` row with `relation = 'self'`.
- `scope_reason = 'curated_new'`, `in_focus_cohort = false`, `source_layer = 'curated-2026-11'`, `provenance = 'web research, 2026-11-11'`.
- `description`, `mandate_text`, `website`, `source_url` come from the file. `captured_at` is the file's `captured_on`.
- `aliases` become `gaia.provider_alias` rows with `kind = 'gaia'`.
- As built on 2026-11-11: 87 distinct pool institutions resolved to 41 `new`, 16 `related_existing`, 8 `existing`, 11 not capital providers, 4 junk and 7 unresolved. Of the 41 new rows, 3 are high confidence, 25 medium and 13 low; 29 have `mandate_text` and 12 have a website.
- Each row was written by a subagent, mostly from search-result summaries, not the institution's own site, and was not reviewed by a human. Skip rows with `confidence = 'low'` (13, including eight East African conglomerates whose role as capital providers is unverified) and list them in the import log. Load the rest with `is_verified = false`.
- `mandate_text` is prose. Turning it into clauses is phase 3 work and follows the quote rule in [04_mandate_layer.md](04_mandate_layer.md).

## Never import

- Schema `warm_private` and tables `warm_intro_institutions`, `warm_intro_people`.
- Personal data: `contact_name`, `contact_email`, `contact_phone`, `contact_role`, `decision_makers`, `engagement_notes`, `engagement_status`, dossier `contacts`.
- Pipeline bookkeeping: `source_records`, `crosswalk`, `category_overrides`, `llm_classifications`, `url_checks`, `search_trends`, `fuzzy_pair_verdicts`, `review_items`, `runs`, `audit_log`.
- `institution_facts`: its `tag.*` rows copy the web-research rows of `sector_scores`, and the rest mirrors dossiers and transactions.
- Columns listed as DROP in `data/curation/dropped_fields_assessment.md`.

`registry_extras` is kept as-is in `gaia.provider.registry_extras`: it comes from regulators' registers and holds licence numbers, the most reliable key for entity resolution.

## Checks after load

- Row count of `gaia.provider` matches the scope query minus merged rows.
- Every `canonical_id` in the scope has a `gaia.provider_id_map` row.
- No orphan foreign keys; `gaia.label_score` has 25 rows per scored provider.
- No column named `contact*` or `warm*` exists in the local database.
