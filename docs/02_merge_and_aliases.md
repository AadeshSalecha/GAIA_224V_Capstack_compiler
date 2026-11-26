# 02 — Merging duplicate rows and recording aliases

Read this when applying `data/curation/merge_map.csv` during import.

## Why duplicates exist

The same institution can have several active rows in GAIA, usually one from the global layer (`Spine` / `Global`) and one from a country run, or an acronym row beside a full-name row. Example found on 2026-11-11: British International Investment has three rows; DEG, US DFC and Proparco have two each.

The owner's rule: **merge, do not pick one.** Keep the most information, and record why the rows were separate.

## Inputs

- `data/curation/merge_map.csv` — one row per member of each group: `group_id, canonical_id, is_primary, relation, cause, unique_fields_contributed, category_conflict, proposed_alias, confidence, note`.
- `data/curation/README.md` — how the map was built, and the low-confidence groups a human should review.

As built on 2026-11-11: 141 groups. 89 are `same_entity` (97 rows fold into another row; 78 groups high confidence, 10 medium, 1 low). 52 are `related` clusters that must stay separate. Causes of the 89: acronym beside full name 41, spelling variant 27, global-layer row beside country-run row 16, former name 2, other 3. The largest clusters are 22 Indonesian regional development banks (brand row plus regulator legal-name row) and about 10 Vietnamese banks (short row plus a DFI-client row).

The map was built from names, websites and short description snippets inside the 4,608-row scope, with no web checks. Treat it as a strong proposal, not ground truth.

If any member of a `same_entity` group is in the import scope, import all members and merge them, even members the scope rule alone would leave out.

Only groups with `relation = 'same_entity'` are merged. Groups with `relation = 'related'` (subsidiary and parent, fund and manager) stay as separate providers and get a `gaia.provider_relation` row.

Apply `high` and `medium` confidence groups. Leave `low` confidence groups unmerged and list them in the import log.

## Merge procedure, per group

1. The primary row keeps its `canonical_id`.
2. **Scalar text fields** (`description`, `mandate_text`, `preference_notes`, `track_record`, `research_summary`): if the primary is empty, take the member's value. If both are filled and differ, concatenate with a ` | [from <canonical_id>] ` separator. Do not summarise or rewrite.
3. **Raw mandate fields** (`structure_raw`, `sector_vertical_raw`, `target_geography_raw`, check sizes, `aum_raw`): same rule as step 2.
4. **Category**: use the value named in `category_conflict` when given; otherwise prefer any category over `REVIEW`, then the primary's. The map also flags likely mis-tags on single rows (US DFC, KfW Development Bank and OeEB tagged as MDB; BRAC Bank and City Bank tagged Strategic Corporate; BIO tagged Asset Manager). These are inferences. Do not change a category locally unless the merge map names the correct value; list the rest in the import log for the owner.
5. **`home_market` / `is_global`**: a country beats global. If members name different countries, keep the primary's and record the others in the note.
6. **Flags** (`consumer_facing`, `energy_climate`): prefer the value with higher confidence; `yes` beats `no-signal` and `no-text`.
7. **Child rows** (`label_score`, `evidence`, `dossier`, `deal_history`): repoint to the primary. For `label_score`, where two members have the same label keep the `web_research` row, else the higher `p`.
8. **Aliases**: add every non-primary name, every `proposed_alias`, and any acronym as `gaia.provider_alias` rows. Set `kind` from the cause: `acronym`, `former_name`, or `merged_row_name`.
9. **Audit**: append merged ids to `gaia.provider.merged_from`, and write `gaia.provider_id_map` rows with `relation = 'merged'` and `merge_cause`.

## Resolving names later

Any process that turns a name into a `canonical_id` (interview files, DFI deal investors and clients, expert lists) must:

1. Normalise the name the same way `alias_norm` is built.
2. Look in `gaia.provider_alias`, then `gaia.provider.name`.
3. Pass the result through `gaia.provider_id_map`, so an id that was merged away still resolves.
4. Log names with zero or multiple matches; do not guess.


## Shared registry genesis

`partner_genesis.json` adds six reviewed same-entity decisions and explicit invalid-alias corrections. Only existing institution labels from that reviewed manifest are admitted; no raw CSV notes, parenthesis extraction, country/legal fragments or new web-discovered aliases are generated. SQL owns alias normalization and generic-label rejection. `provider_alias`, `provider_id_map` and `provider_relation` are logical views over the shared institution stores.

Source IDs remain in `provider_source_scope` and dossier/clause provenance. Only explicit branch/programme `scope_type` and `country_scope` curation narrows evidence; ordinary duplicate-ID consolidation preserves institution-wide evidence. Typed related-entity links never merge provider identities or pool capital.
