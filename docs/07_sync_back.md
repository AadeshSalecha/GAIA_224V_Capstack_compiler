# 07 — Making the local database Hyfin's knowledge layer on Supabase

Read this only after the local pipeline has been tested and the owner asks for the cut-over. It is not part of the CS224V build. Nothing here may be run without the owner's explicit go-ahead, step by step.

## Goal

Supabase becomes a focused knowledge layer that Hyfin's backend servers and MCP tools read: the roughly 4,800 scoped providers, their mandates and evidence, joined to the warm-introductions data. The long tail leaves the serving tables.

## How to replace without losing anything

The owner's intent is that this work overrides the current tables. Do that as a swap, not a delete:

1. **Back up first.** Take a full `pg_dump` of the project and store it outside Supabase. Confirm it restores. The `GAIA_TARA` repository holds the original CSVs, but Supabase has changed since that export, so the repository alone is not a complete backup.
2. **Load the new tables beside the old ones**, in new schemas with the local names (`gaia`, `kb`), on a Supabase branch first.
3. **Move the old tables to an archive schema** (for example `gaia_archive`) instead of dropping them. This keeps the long tail, the audit log and the bookkeeping tables queryable, and makes the swap reversible.
4. **Repoint readers.** Backend servers and MCP tools read the new schemas. Recreate any view they depend on (for example `v_focused`) over the new tables.
5. **Drop the archive only on a separate, later instruction from the owner.**

Same ids throughout: local `canonical_id` values are GAIA's own, and a merged group keeps its primary's id. The exception is providers this project added, which carry `G224-nnnnn` ids; at cut-over, either keep that prefix or issue GAIA-style ids and record the mapping in `gaia.provider_id_map`. `gaia.provider_id_map` resolves every id that was merged away.

## Drift between snapshot and cut-over

Supabase keeps changing after the snapshot. Before the swap:

1. List institutions whose `updated_at` is later than `gaia.snapshot.taken_at`, any whose `status` changed, and any new rows.
2. For each, decide with the owner whether to re-import it or carry the change across.
3. Stop and report if a row we merged away has gained data since the snapshot.

## Warm introductions: a mapping pass

The warm-intro data was not imported and stays in Supabase. Measured on 2026-11-11:

| Table | Rows | With a `canonical_id` |
|---|---|---|
| `warm_private.institutions` | 1,640 | 183 |
| `public.warm_intro_institutions` | 238 | 91 |

Most warm rows have no id because the data was seeded from team members' professional networks, which reach well beyond capital providers. So most unmatched rows are expected to be out of scope, not missed matches.

Run a subagent pass, once the local database is loaded and merged, that maps every warm institution row onto `gaia.provider`:

1. **Inputs.** Institution-level fields only: the warm table's key, institution name, country, type and aliases. Never read or copy people, relationship owners, relationship notes or contact details.
2. **Candidates.** For each warm row, resolve the name through `gaia.provider_alias` and `gaia.provider.name` (normalised), then trigram similarity within the same country, then against global rows. Pass every hit through `gaia.provider_id_map`.
3. **Judgement.** A subagent reads each candidate set and assigns one of:
   - `match` — same institution; give the `canonical_id`.
   - `related` — a subsidiary, parent or managed fund of a provider; give the id and the relation.
   - `capital_provider_not_in_gaia` — looks like a capital provider that GAIA lacks. These are candidates for adding to GAIA.
   - `not_a_capital_provider` — an employer, corporate, university and so on. Expected to be the majority.
   - `ambiguous` — needs a human.
4. **Existing ids.** For the rows that already carry a `canonical_id`, check it is still a surviving id; repoint through `gaia.provider_id_map` if it was merged away, and flag any that point at a row outside the import scope.
5. **Output.** `data/private/warm_mapping.csv`: warm table, warm key, institution name, verdict, `canonical_id`, relation, confidence, note. Git-ignored. Institution names only.
6. **Apply.** After the owner reviews the `ambiguous` and `capital_provider_not_in_gaia` rows, write the `canonical_id` values into the warm tables in Supabase as one audited change, and add any new name variants to the alias table.

After that, the shortlist joins to warm-intro data inside Supabase by `canonical_id`, at query time. Relationship details never enter this repository or the local database.

## What stays local

`run.*` (match runs and results) stays local unless the owner wants match history in Supabase.
