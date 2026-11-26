# Status and next steps (2026-11-26)

## Shared institution genesis

The shared identity cutover is deployed in Supabase migrations `20261126120540` and `20261126121428`. The live provider-to-institution FK is validated. The deployment redirected existing facts in place; it did not republish a rebuilt snapshot or change the committed snapshot/database dump.

- `gaia.institution` owns stable institution IDs, names and entity types. Shared alias, source identifier, relationship and priority membership tables belong to that registry. `gaia.provider` is a capital-provider profile referencing it.
- `provider_alias`, `provider_id_map` and `provider_relation` are logical views over the shared stores. Rebuilds retain the master and upsert identity; they replace only compiler facts and profiles.
- The institution-only `data/curation/partner_genesis.json` contains the six approved same-entity pairs, existing institution spellings, rejected associations, metadata corrections and typed relationships. Composite, ambiguous and related labels do not cause identity merges. The source's notes and people are excluded.
- The rehearsed snapshot build has 4,665 profiles, 3,918 deals, 924 dossiers, 31,724 total clauses and 31,695 current clauses. The committed dump remains the previous build; its files are unchanged.
- Clauses retain `source_scope_key`; only an explicit branch/programme/fund/facility classification narrows scope. A duplicate ID remap does not narrow institution-wide knowledge. Branch evidence applies only to its stated country. Programme/fund/facility evidence needs a selected scope and does not become a global eligibility rule.
- The initial `db/genesis_current_data.sql` migration redirects current fact references while retaining their row IDs. `scripts/publish_knowledge.py` stages future planned publishes, upserts shared identities, reloads explicit fact tables without `CASCADE`, then invokes `warm_private.after_knowledge_sync(true)` in a separate transaction. See [07_sync_back.md](07_sync_back.md).
- Import logs go to ignored `data/private/build/`, never raw snapshot files. No Warm tables or personal data enter the compiler.
- The existing `gaia_analyst_ro` account retains provider-alias reads through the logical view. Backing-table RLS excludes institutions without a provider profile; no Warm, master, writer or helper privileges were added.
- Local startup upgrades the older committed dump in place before using the new schema. `run.sh`, cloud setup, the session hook, direct app/pipeline connections and build tools share this compatibility path. An empty local database is bootstrapped before its first build. The automatic path rejects remote hosts, database `postgres`, and `auth`/`warm_private` schemas.

## Validation

The full snapshot rebuild and publication are rehearsed on isolated PostgreSQL 17 databases. Unit tests cover existing solver behavior, explicit scope isolation, Unicode identity handling, reviewed merges and the publisher's table allowlist. A second rebuild compares stable identity and derived facts; publisher checks retain an unrelated shared institution and call Warm after commit.

CI installs the lightweight database client and environment loader needed to collect identity tests; PostgreSQL integration checks remain opt-in. Registry creation and publication share one transaction-wide writer lock so concurrent imports can encounter institutions in different orders without taking opposite per-name locks.

The local compatibility upgrade is tested against the actual committed dump on the default PostgreSQL 16 image. It preserves all 1,274,091 historical result rows and the original fact IDs. Historical results keep the institution ID recorded at the time; if they reference an approved merged-away provider, only their provider FK is detached so their existing primary keys and values remain intact. Old IDs still resolve through `gaia.provider_id_map`. Fresh schemas retain that FK. An explicitly requested `build_all.sh` rebuild continues to clear generated run outputs as documented.

Startup smoke checks exercise `run.sh` through restore, upgrade and server execution with no existing listener. A broken gzip or failed upgrade stops startup before the server runs.

## Next

1. For a future reviewed fact refresh, rehearse and use the repeatable publisher after a fresh backup. Do not replay the one-time genesis SQL against the deployed database.
2. Keep future identity curation in the shared registry. New compiler facts enter through the local build; production is downstream.
3. A person reviews restrictions before any becomes an eligibility gate. Agents may quarantine an erroneous clause but never validate restrictions.
4. Re-evaluate hosting and evaluation work with the owner. `run.*` and the frozen evaluation set remain local.

`main` is the living line. `archive/cs224v` remains the submitted course project. Run normal checks with `.venv/bin/python -m pytest -q tests`; the import build is `./scripts/build_all.sh` and makes no API calls.
