# Shared institution identity and the Warm application

The coordinated genesis cutover uses one durable institution registry for Warm and the compiler. This page records the dependency contract; no private Warm data belongs in this repository.

`gaia.institution(canonical_id, canonical_name, entity_type, country)` owns identity. It includes employers, programmes, funds and facilities that have no capital-provider profile. `gaia.provider.canonical_id` references that identity. A compiler rebuild or publication upserts the master and reloads its own derived facts; it never truncates the shared registry or cascades into another application's tables.

Spellings live in `gaia.institution_alias`, source IDs in `institution_source_identifier`, typed edges in `institution_relation`, and list membership in `institution_priority_membership`. The old provider alias/mapping/relation names remain read-only logical views over those stores. They are not independent registries. Existing GAIA IDs survive unless an explicit reviewed merge chooses the survivor; Warm-only keys stay unchanged.

Warm's private contacts, paths, relationship owners, notes, audits and operational tables stay owned by Warm. Its public app RPCs remain its API. Warm resolves institution names through `gaia.resolve_institution_alias(name, context)` or `gaia.ensure_institution(name, preferred_id)` and reads provider facts only as an optional profile. Scoped aliases require matching public identity hints. Ambiguous aliases return NULL.

The reviewed 158-row partner priority input is institution curation. Only a narrow institution-only projection enters `data/curation/partner_genesis.json`: IDs, approved existing institution labels, invalid associations, metadata and typed relationships. Raw source notes and candidate prose never enter the compiler. Composite priority labels do not merge their components.

A branch, programme or managed fund stays separate unless a reviewed same-entity decision explicitly consolidates it. Mandate source IDs are retained. An explicitly scoped branch restriction applies only in its stated country; programme/fund/facility evidence requires the corresponding selected scope before it can act as an eligibility condition. Country filing metadata and a duplicate ID remap alone never invent such a restriction.

The compiler publishes through `scripts/publish_knowledge.py`; see [07_sync_back.md](07_sync_back.md) for backup, rehearsal and migration order. Publication commits its knowledge transaction before a separate transaction calls `warm_private.after_knowledge_sync(true)`. Warm owns the refresh, search indexes and cache fingerprints.

`scripts/warm_probe.py` calls the read-only Warm surface in rolled-back transactions and emits only result fingerprints. The coordinated deployment probes a restored full backup before production and checks the final search, institution resolution, coverage, network and cron behavior afterward. Full backups remain outside this repository.
