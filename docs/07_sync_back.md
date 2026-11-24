# 07 — Supabase as Hyfin's knowledge layer

Read this before anything that touches Supabase (project `mpraefffesshegofgfbr`, "GAIA").

- `SUPABASE_DB_URL` (in `.env`) logs in as `postgres` and can write. `scripts/sb.py` opens read-only sessions; every write is a deliberate SQL file run by a script, never a side effect of an export.
- The guard hook asks before writes to Supabase that it recognises (through `psql` or the Supabase connector). Prefer `psql "$SUPABASE_DB_URL"` for bulk work; it costs far fewer tokens than the connector. `pg_dump`/`psql` must be version 17 or newer (macOS: `brew install libpq`, then `PATH=/opt/homebrew/opt/libpq/bin:$PATH`).
- Keep the knowledge layer engine-neutral: `gaia.*` and `kb.*` hold facts, evidence and provenance that any engine reads. Engine output belongs in `run.*` under a `system` name. Do not add engine-specific columns to `gaia` or `kb`.

## What Supabase holds

The internal analyst application's access-only provisioning step, `analyst/bootstrap_reader.sql`, was applied on 2026-11-24. Before applying it, the operator captured the affected schema/relation ACLs, policies, role configuration and memberships outside Git (`/workspace/private-backups/gaia-analyst/privileges-before-reader-2026-11-24.json`, SHA-256 `d13429ac4124bc2f1dadc1d078cf80de6f278fbc629d308fb229199e58ef41c7`). This is a backup of access configuration, not a database data dump. The change created `gaia_analyst_ro`, granted only the nine fixed runtime knowledge relations and their existing invoker-view base, and added nine SELECT policies scoped solely to that role. No investor facts, existing policies or warm-intro objects changed; counts remained 4,668 providers and 31,735 current mandate clauses. The role has no superuser, BYPASSRLS, create, table-write or inherited-role privileges. Login and a random credential were configured privately and transferred to the encrypted Worker secret `SUPABASE_READONLY_DB_URL`; the administrator-only one-time credential helper was then dropped. No literal password is recorded in migration SQL or Git. Live runtime connectivity is tracked in `analyst/VERIFICATION.md`; configuration and privilege checks alone do not prove a successful matching run. The SQL includes explicit policy/grant rollback instructions.

The cut-over ran on 2026-11-18 (`archive/supabase_cutover.sh`, which runs [archive/supabase_cutover.sql](../archive/supabase_cutover.sql)).

| Schema | Contents | Owner |
|---|---|---|
| `gaia`, `kb` | The local schemas, loaded as they are: 4,668 providers, 3,918 deals, 31,735 current mandate clauses, vocabulary, research log. RLS on, `read_all` for `anon` and `authenticated` (parity with the old GAIA tables). Not exposed through the Data API. | This repository |
| `public.institutions`, `institution_aliases`, `institution_facts` | Read-only `security_invoker` views with the old column names over `gaia.provider` (+ merged-away ids from `gaia.provider_id_map`, `status = 'merged'`), `gaia.provider_alias`, and `gaia.dossier` + `kb.mandate_clause_current`. Contact and decision-maker columns are always NULL. They exist only so the warm-intro app runs unchanged. | This repository |
| `public.warm_intro_institutions`, `warm_intro_people`, `warm_private.*` | The warm-introductions app: tables, views, functions and a `pg_cron` job (`hyfin_warm_rank_refresh`, every 5 s). Untouched by the cut-over. | Warm-intro app |
| `public.runs`, `public.audit_log`, `public.app_*`, `begin_run`, `rollback_run`, `audit_row_change`, `warm_billy_*` | Shared bookkeeping and the warm app's RPC wrappers. Kept; the old GAIA rows in `runs` and `audit_log` are history. | Shared |

`run.*` (match runs, about 390 MB) stays local.

Dropped: the old GAIA tables (`institutions` as a table, `institution_facts`, `evidence`, `source_records`, `transactions`, `sector_scores`, `cefr_*`, `crosswalk`, `labels`, `markets` and the rest), the `v_*` views (`v_focused`, `v_institutions`, …) and the GAIA curation functions (`shortlist_capital_providers`, `match_institution`, `merge_institutions`, …). Readers of those read `gaia.*` and `kb.*` now. The foreign keys from `warm_intro_institutions` and `warm_private.institution_registry` to the old `institutions` table were dropped with it.

**Backup of the state before the cut-over:** `~/Documents/supabase_backups/hyfin_supabase_full_2026-11-18.dump` on the owner's laptop (`pg_dump -Fc`, all schemas, 19 MB), which the owner copies to Drive. A test restore of `public` and `warm_private` matched Supabase on all 53 tables (555,736 rows). It contains warm-intro personal data: never commit it or copy it into this repository.

## How the cut-over was checked

Rehearsed first on a Postgres 17 container restored from the backup, with a stub `auth` schema and a synthetic signed-in member:

- 23 calls to warm functions (search, lookup, coverage, graph, network, institution pages, summaries, evidence, company resolution) succeeded before and after; the 5-second cron function and `start_run` ran inside rolled-back transactions.
- `warm_private.institutions` keeps all 1,984 rows; website coverage there rose from 104 to 119 and descriptions from 150 to 152. The warm classifier's institution list shrinks from about 12,000 to 4,851, as intended.
- The SQL checks at the end abort the transaction if any warm table, view, function or row count changes.

On production: all 17 `gaia`/`kb` tables match the local row counts, the cron job kept succeeding, and the database went from 502 MB to 193 MB.

## Known gaps after the cut-over

- **Ids outside the focused set.** Of the GAIA ids the warm data points at, 4 (7 active contacts) and 3 `warm_intro_institutions` ids are no longer in `gaia.provider` or `gaia.provider_id_map`; those rows show no institution details. The mapping pass below resolves them.
- **Re-sync.** `supabase_cutover.sh` assumes the old tables and runs once. Pushing a newer local database needs a re-sync script that replaces `gaia`/`kb` contents in place (truncate and reload inside one transaction) without dropping the schemas, because the compatibility views and the warm views depend on them.
- **Import.** `archive/export_snapshot.py` reads the old `v_institutions` view and no longer works against Supabase. Supabase is now downstream of the local database; new data enters through the local build.

## Warm introductions: the mapping pass (next)

The warm-intro data was not imported and stays in Supabase. Most warm institution rows have no `canonical_id`, because the data was seeded from team members' professional networks, which reach well beyond capital providers. So most unmatched rows are expected to be out of scope, not missed matches.

Run a subagent pass that maps every warm institution row onto `gaia.provider`:

1. **Inputs.** Institution-level fields only: the warm key, institution name, country, type and aliases (`warm_private.institutions` exposes them). Never read or copy people, relationship owners, relationship notes or contact details.
2. **Candidates.** Resolve each name through `gaia.provider_alias` and `gaia.provider.name` (normalised), then trigram similarity within the same country, then against global rows. Pass every hit through `gaia.provider_id_map`.
3. **Judgement.** A subagent assigns one of:
   - `match` — same institution; give the `canonical_id`.
   - `related` — a subsidiary, parent or managed fund of a provider; give the id and the relation.
   - `capital_provider_not_in_gaia` — looks like a capital provider that GAIA lacks; a candidate for adding.
   - `not_a_capital_provider` — an employer, corporate, university and so on. Expected to be the majority.
   - `ambiguous` — needs a human.
4. **Existing ids.** For rows that already carry a `canonical_id`, check it is still a surviving id; repoint through `gaia.provider_id_map` if it was merged away, and flag any outside the focused set (see the gaps above).
5. **Output.** `data/private/warm_mapping.csv`: warm table, warm key, institution name, verdict, `canonical_id`, relation, confidence, note. Git-ignored. Institution names only.
6. **Apply.** After the owner reviews the `ambiguous` and `capital_provider_not_in_gaia` rows, write the `canonical_id` values into the warm tables as one audited change, and add new name variants to the alias table.
7. **Repoint the warm app.** Once its functions read `gaia.*` directly, drop the three compatibility views.

After that, the shortlist joins to warm-intro data inside Supabase by `canonical_id`, at query time. Relationship details never enter this repository or the local database.
