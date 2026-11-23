# Unifying the warm-intro app with the knowledge layer

Read this before reworking the warm-introductions app in Supabase. That work is folded into the mapping pass ([07_sync_back.md](07_sync_back.md#warm-introductions-the-mapping-pass-next)). The page records how the app is wired into the shared objects today, as measured on 2026-11-18 right after the cut-over, and proposes a target layout. It names schema objects only; no warm-intro data belongs in this repository.

## Where things stand

The cut-over left one knowledge layer (`gaia`, `kb`) and kept the warm app running unchanged. To do that it kept several shared objects in `public`:

| Object | What it is now | Who depends on it |
|---|---|---|
| `public.institutions` | Read-only view over `gaia.provider`, plus merged-away ids from `gaia.provider_id_map` (`status = 'merged'`, `merged_into` set) | 8 warm functions, 2 warm views |
| `public.institution_aliases` | Read-only view over `gaia.provider_alias` | `classification_providers`, `resolve_company`, the 2 warm views |
| `public.institution_facts` | Read-only view: dossier text (`dossier.`, `product.`, `partner.` keys) and current mandate clauses (`mandate.<field>`) | `search_empty`, `search_indexed` |
| `public.runs` | Table, 571 rows. Mostly warm run kinds (`warm_evidence_ingest` 463, `warm_import` 61, and others), plus about 25 old GAIA rows | FKs from 7 warm tables; written by 9 warm functions; `warm_private.start_run` calls `public.begin_run` |
| `public.audit_log` | Table, about 1,170 rows: audits of `runs` and of `warm_intro_institutions` | Trigger function `public.audit_row_change` on `runs`, `warm_intro_institutions`, `warm_intro_people` |
| `public.warm_intro_institutions`, `public.warm_intro_people` | Warm tables kept in `public` (RLS on, no policy) | `resolve_company`, `sync_research_evidence`, `sync_research_legacy`, the 2 warm views; trigger `warm_refresh` → `warm_private.research_changed` |
| `public.app_*` (17), `public.warm_billy_review`, `warm_billy_review_decide` | The app's RPC surface through the Data API. `app_*` are `SECURITY INVOKER` wrappers over `warm_private` functions, executable by `authenticated` | The front end |
| `public.begin_run`, `public.rollback_run`, `public.audit_row_change` | Old GAIA bookkeeping functions | `begin_run` from `start_run`; `audit_row_change` from the triggers above; `rollback_run` by nothing in the database |

Inside `warm_private`:
- Views `institutions` and `institutions_legacy` read the compatibility views. They were recreated at the cut-over with their old definitions and grants.
- Functions:
  - read `public.institutions`: `classification_providers`, `institution_paths_bulk`, `network`, `network_page`, `resolve_company`, `search_empty`, `search_indexed`, `sync_research_legacy`;
  - write `public.runs`: `import_contacts`, `ingest_evidence`, `link_member_email`, `me`, `preserve_profile_affiliation`, `rollback_import`, `save_import_decisions`, `sync_research_legacy`, `update_person`.
- `sync_research` and `person_before_profile_editing` still call the `*_legacy` functions (`institution_legacy`, `person_legacy`, `sync_research_legacy`).
- FKs to `auth.users`: from `identities`, `curation_paths` and `curation_decision_history`.
- Cron job `hyfin_warm_rank_refresh` runs `warm_private.refresh_rank_cache(25)` every 5 seconds.
- `warm_private.audit_log` (about 85,000 rows, 72 MB) is the app's own audit trail, separate from `public.audit_log`. It is the largest table in the project.

The old foreign keys from `warm_intro_institutions.canonical_id` and `warm_private.institution_registry.canonical_id` to the old `institutions` table were dropped with that table. Nothing enforces those ids now.

Columns the warm code reads through the compatibility views:
- `institutions`: `canonical_id`, `name`, `status`, `merged_into`, `inferred_country`, `investor_type_mapped`, `website`, `description`, `min_check_size`, `max_check_size`, `target_geography_raw`, `search_tsv`;
- `institution_aliases`: `canonical_id`, `alias`;
- `institution_facts`: `canonical_id`, `fact_key`, `confidence`, `search_tsv`.

Everything else in those views is NULL or filler.

## Proposed target

1. **`public` holds only the API surface.** Keep the `app_*` (and `warm_billy_*`) wrappers there. Move `warm_intro_institutions` and `warm_intro_people` into `warm_private`; they are not meant to be read through the Data API anyway (RLS with no policy).
2. **Fold bookkeeping into the app.** Create `warm_private.runs` with the warm rows of `public.runs`, keeping ids so the 7 FKs can be repointed. Point `start_run` at it and inline `begin_run`. Audit the two moved tables with the app's own `warm_private.audit_change`, the trigger the rest of `warm_private` uses. Then drop `public.runs`, `public.audit_log`, `begin_run`, `rollback_run` and `audit_row_change`. The old GAIA rows in them are history already kept in the backup.
3. **Read the knowledge layer directly.**
   - Replace reads of the compatibility views with `gaia.provider` (`home_market` for `inferred_country`, `category` for `investor_type_mapped`, `min_check_raw`/`max_check_raw` for the check sizes) and `gaia.provider_alias`.
   - Resolve old ids through `gaia.provider_id_map`.
   - For full-text search, add a warm-owned materialized view (for example `warm_private.institution_search`) over `gaia.provider`, `gaia.dossier` and `kb.mandate_clause_current`, with a GIN index. Refresh it after every re-sync of `gaia`/`kb`.
   - Keep search columns out of `gaia` and `kb`; they stay engine-neutral.

   Then drop the three compatibility views.
4. **Ids.** The mapping pass writes `canonical_id` into `warm_private.institution_registry`, which already has `key`, `name`, `country`, `type` and `canonical_id`. Leave out a hard foreign key to `gaia.provider`. The re-sync replaces `gaia` contents, and a foreign key would block that or, with `TRUNCATE ... CASCADE`, delete warm rows. Check the ids instead: a query, run after each re-sync, that lists warm ids found in neither `gaia.provider` nor `gaia.provider_id_map`. Today it lists 4 contact institution keys (7 active contacts) and 3 `warm_intro_institutions` ids.
5. **Retire the legacy path** (`*_legacy` functions, `institutions_legacy`) if `sync_research` no longer needs it.
6. **Trim `warm_private.audit_log`.** It is 72 MB of a 193 MB database. A retention rule, such as dropping rows older than 90 days for high-churn tables like `paths`, keeps the project well inside the free plan's 500 MB.

## How to do it safely

The cut-over used this method; reuse it.

1. **Back up.** `pg_dump -Fc` the whole project (Postgres 17+ client). Store it off Supabase and off this repository; it holds personal data.
2. **Rehearse on a copy.** Restore `public` and `warm_private` into a scratch `postgres:17` container. Pre-create the schemas `warm_private`, `extensions` (with `pg_trgm`, `pgcrypto`, `uuid-ossp`, `unaccent`) and `cron`, the roles `anon`, `authenticated`, `service_role` and `supabase_admin`, and a stub `auth` schema:
   - `auth.users(id, email, email_confirmed_at, raw_user_meta_data)`;
   - `auth.identities(user_id, provider, identity_data)`;
   - `auth.uid()`, `auth.jwt()` and `auth.role()` returning NULL.

   Then:
   - insert a synthetic confirmed `@hyfin.earth` user for each `warm_private.identities` row;
   - make `auth.uid()` return an active member's user id.

   `warm_private.member_id()` then lets every member-only function run.
3. **Probe before and after.** [`scripts/warm_probe.py`](../scripts/warm_probe.py) calls the read-only warm functions in rolled-back transactions and saves a fingerprint of each result. Compare the two runs. Run it once against production too: the member-only calls refuse there, which is expected, and the rest must succeed.
4. **Apply the change as one transaction**, with `lock_timeout` set and assertions at the end that abort on any lost warm object or changed row count (the pattern in [archive/supabase_cutover.sql](../archive/supabase_cutover.sql)). Then check that `cron.job_run_details` keeps succeeding.
