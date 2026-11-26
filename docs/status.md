# Status and next steps (2026-11-26)

## Shared institution genesis

The `feature/partner-genesis-compiler` branch prepares the compiler side of the reviewed shared identity cutover. Production deployment is coordinated with the Warm registry migration; this branch does not change the committed snapshot or database dump.

- `gaia.institution` owns stable institution IDs, names and entity types. Shared alias, source identifier, relationship and priority membership tables belong to that registry. `gaia.provider` is a capital-provider profile referencing it.
- `provider_alias`, `provider_id_map` and `provider_relation` are logical views over the shared stores. Rebuilds retain the master and upsert identity; they replace only compiler facts and profiles.
- The institution-only `data/curation/partner_genesis.json` contains the six approved same-entity pairs, existing institution spellings, rejected associations, metadata corrections and typed relationships. Composite, ambiguous and related labels do not cause identity merges. The source's notes and people are excluded.
- The rehearsed snapshot build has 4,665 profiles, 3,918 deals, 924 dossiers, 31,724 total clauses and 31,695 current clauses. The committed dump remains the previous build; its files are unchanged.
- Clauses retain `source_scope_key`; only an explicit branch/programme/fund/facility classification narrows scope. A duplicate ID remap does not narrow institution-wide knowledge. Branch evidence applies only to its stated country. Programme/fund/facility evidence needs a selected scope and does not become a global eligibility rule.
- The initial `db/genesis_current_data.sql` migration redirects current fact references while retaining their row IDs. `scripts/publish_knowledge.py` stages future planned publishes, upserts shared identities, reloads explicit fact tables without `CASCADE`, then invokes `warm_private.after_knowledge_sync(true)` in a separate transaction. See [07_sync_back.md](07_sync_back.md).
- Import logs go to ignored `data/private/build/`, never raw snapshot files. No Warm tables or personal data enter the compiler.

## Validation

The full snapshot rebuild and publication are rehearsed on isolated PostgreSQL 17 databases. Unit tests cover existing solver behavior, explicit scope isolation, Unicode identity handling, reviewed merges and the publisher's table allowlist. A second rebuild compares stable identity and derived facts; publisher checks retain an unrelated shared institution and call Warm after commit.

CI installs the lightweight database client and environment loader needed to collect identity tests; PostgreSQL integration checks remain opt-in. Registry creation and publication share one transaction-wide writer lock so concurrent imports can encounter institutions in different orders without taking opposite per-name locks.

## Next

1. Complete the coordinated registry/Warm deployment and publish after the full project backup and rehearsal checks. Validate the provider-to-institution FK after publication.
2. Keep future identity curation in the shared registry. New compiler facts enter through the local build; production is downstream.
3. A person reviews restrictions before any becomes an eligibility gate. Agents may quarantine an erroneous clause but never validate restrictions.
4. Re-evaluate hosting and evaluation work with the owner. `run.*` and the frozen evaluation set remain local.

`main` is the living line. `archive/cs224v` remains the submitted course project. Run normal checks with `.venv/bin/python -m pytest -q tests`; the import build is `./scripts/build_all.sh` and makes no API calls.
