# 07 — Publishing the shared knowledge layer

Supabase project `mpraefffesshegofgfbr` is production. The compiler builds locally from the committed snapshot; it never imports Warm data or reads production back into the source corpus. The current shared-registry deployment is coordinated with the Warm application. Rehearse the complete migration on a restored full project backup before applying it.

## Ownership and dependency contract

| Objects | Contract |
|---|---|
| `gaia.institution` | Durable shared institution identity, including institutions with no capital-provider profile. Never truncated by the compiler. |
| `gaia.institution_alias`, `institution_source_identifier`, `institution_relation`, `institution_priority_membership` | The only physical stores for shared spellings, external identifiers, typed relationships and priority lists. The compiler publishes institution-only facts. |
| `gaia.provider` | Compiler-owned provider profile, FK to the durable institution. A missing profile does not remove an institution or its Warm references. |
| `gaia.provider_alias`, `provider_id_map`, `provider_relation` | `security_invoker` logical provider views over the shared stores. No duplicated alias or mapping tables. |
| Other `gaia.*` and `kb.*` fact tables | Compiler-owned facts and provenance; reloaded in place. Existing table/view identities and grants remain. |
| `warm_private.*`, public app RPCs | Owned by Warm. No Warm table is staged, read or copied by the publisher. |
| `run.*` | Local engine output; never published. |

`gaia.institution_name_norm(text)` is the authoritative Unicode-preserving key. `resolve_institution_alias(name, context)` returns a unique exact match or NULL; `ensure_institution(name, preferred_id)` creates or reuses a durable institution. Ambiguous aliases remain ambiguous. The SQL registry rejects country-only, region-only and legal-fragment aliases. Python text comparison preserves non-Latin letters and marks but is not a second registry authority.

The existing `gaia_canonical_id` source namespace resolves snapshot IDs to surviving institutions. Warm-only institution IDs retain their existing keys. Parent, subsidiary, branch, fund and programme relationships do not imply a same-entity merge.

## Initial shared-registry upgrade

The initial cutover is complete in Supabase migrations `20261126120540` and
`20261126121428`. The following sequence documents that one-time deployment;
future refreshes use the repeatable publisher. Existing facts and evidence IDs
were retained, and the provider-to-institution FK is validated.

1. Take a complete PostgreSQL 17+ `pg_dump -Fc` backup outside this repository. It contains private Warm data and must stay outside compiler files.
2. Restore and probe a scratch project. Deploy the shared registry module and reviewed institution genesis seed with the Warm migration.
3. Repoint Warm functions/search to the shared registry. Remove the old public compatibility-view dependencies before [upgrade_shared_identity.sql](../db/upgrade_shared_identity.sql) checks reviewed source-ID coverage and replaces the old physical provider alias/mapping/relation tables with views. It never recopies legacy alias/relationship rows after the reviewed seed. The SQL uses no `CASCADE`; an unexpected dependency aborts.
4. Apply the compiler upgrade, then [genesis_current_data.sql](../db/genesis_current_data.sql) in the coordinated transaction. The temporary reviewed redirect map has columns `source_key` and `canonical_id`. This initial change rewrites only canonical references, preserves every existing evidence/clause/deal ID, and collapses affected label-score collisions by the maximum recorded probability (web research breaks a tie). It retains source profile JSON and the original clause/dossier source IDs. The provider FK starts `NOT VALID` and is validated after merged-away profiles are removed. Future fact refreshes use the repeatable publisher below.
5. Check Warm read probes, refresh fingerprints, coverage and cron on the completed state.

[db/schema.sql](../db/schema.sql) creates an empty local database; it includes [institution_registry.sql](../db/institution_registry.sql). Use `psql -f db/schema.sql` so the include resolves relative to that file. Standard Supabase roles `anon`, `authenticated` and `service_role` must exist; a scratch bootstrap can create them. The shared module uses `extensions.unaccent`.

## Repeatable publication

Set `LOCAL_DB_URL` to the rebuilt source and `SUPABASE_DB_URL` to the target without printing either connection string. Inspect the plan first:

```bash
.venv/bin/python scripts/publish_knowledge.py
```

After the full backup and restored-copy rehearsal, execute the reviewed change:

```bash
.venv/bin/python scripts/publish_knowledge.py --apply --backup-file /outside/repository/full-project.dump
```

Use `--target-url-env REHEARSAL_DB_URL` for a scratch target. The command prints object counts, never credentials. Apply requires a nonempty backup outside the repository.

The publisher stages only its explicit `gaia`/`kb` allowlist. It rejects unreviewed source identifier reassignment, adds missing stable identities, applies explicit reviewed metadata/alias corrections, upserts profiles/vocabulary, then reloads derived facts inside one locked transaction. It never truncates shared registry tables and never uses `TRUNCATE ... CASCADE`. An unrelated target institution, alias or priority membership survives. Unexpected dependencies abort rather than being deleted.

The existing analyst account reads `gaia.provider_alias` through a provider-only
RLS policy on the backing shared alias table. The upgrade preserves that scope
without granting access to Warm-only aliases, other shared tables or writers.

After that transaction commits, a new connection runs `select warm_private.after_knowledge_sync(true)`. Warm therefore refreshes against committed facts. If this step fails, the command reports that knowledge committed and instructs the operator to retry the refresh in a new transaction; it does not claim that publication rolled back.

Institution identity and source scope are separate. `kb.mandate_clause.source_scope_key` preserves provenance. `scope_type` and `country_scope` constrain only explicitly curated branch/programme evidence; an ordinary same-entity ID remap does not change eligibility semantics. No relationship edge pools the related entities' mandates or capital.

`scripts/sb.py` remains the read-only query helper. The archived one-time `supabase_cutover.sh` is historical and is not the repeat publisher.

## Local dump compatibility

The committed local dump predates this deployment. Normal startup and `build_all.sh` automatically run the separate [local upgrader](../capstack/local_upgrade.py), also available as `.venv/bin/python scripts/upgrade_local.py`. It seeds only compiler institution fields and existing reviewed spellings, preserves facts and historical engine rows, and initializes an empty local schema when needed. It never invokes a Warm migration or refresh.

This automatic path rejects non-loopback hosts/hostaddr values, multi-host connection strings, database `postgres`, and projects containing `auth` or `warm_private`. These checks also reject a Supabase connection passed through localhost. Production changes continue to use the reviewed publisher/deployment workflow above.

Historical `run.match_result` rows retain their original institution IDs and primary keys. When an approved merge affects stored historical results, the upgrader detaches only their canonical-provider FK; the source-ID bridge still resolves those IDs. Rewriting those rows would collide with results already recorded for the surviving institution. Fresh schemas retain the FK, and the other historical result FKs remain enforced.
