# Implementation plan

Goal: an analyst pastes a climate-asset deal brief and gets, per capital-stack slot, a ranked list of capital providers with a solver-backed reason for each. CS224V final project; also used at Hyfin.

This file is the index. Open a linked doc only when you reach its phase.

## Status (2026-11-13)

Phases 1 to 5 are done: the pipeline runs end to end, 162 priority institutions were enriched from the web (670 clauses), the ranking has a tuned deal-count bonus, and two evaluation runs are in [docs/09_evaluation.md](docs/09_evaluation.md). The project report is [docs/REPORT.md](docs/REPORT.md). No curation output and no restriction has had human review. **Start with [docs/08_as_built.md](docs/08_as_built.md)**: how to run it, what is in the database, where the build differs from the plan, and what is not verified.

## Decisions already made

- Local Postgres in Docker replaces Supabase for this project. Supabase stays the read-only source.
- Import about 4,700 of 12,265 institutions, favouring recall: everything except long-tail rows with no evidence and no signal. About 940 form the focus cohort that gets real mandates; the rest get category defaults.
- The local database is intended to replace GAIA on Supabase later, so no relevant name may be lost at import.
- Duplicate rows are merged, not dropped, and name variants become aliases.
- Geography and instrument never eliminate a provider unless a validated clause says so.
- Every mandate fact is one row with `as_of`, `captured_at`, `confidence` and `source_kind`.
- Evaluation and benchmarks are owned by another agent. Benchmarks use Asian deals.
- Enriching the global layer and East Africa, and the long tail, are deferred: [ROADMAP.md](ROADMAP.md).

## Phases

| # | Phase | Status | Read |
|---|---|---|---|
| 1 | Database up: Docker Postgres, apply schema | Done 2026-11-11 | [db/schema.sql](db/schema.sql) |
| 2 | Import GAIA snapshot, merge duplicates, load deal history | Done 2026-11-12; post-load checks pass | [docs/01_import.md](docs/01_import.md), [docs/02_merge_and_aliases.md](docs/02_merge_and_aliases.md), [docs/03_deal_history.md](docs/03_deal_history.md) |
| 3 | Mandate layer: vocabulary, priors, clauses from deals, GAIA fields, interviews, LLM extraction | Done 2026-11-12; 4 focus-cohort providers have no observed clause; no clause is human-validated | [docs/04_mandate_layer.md](docs/04_mandate_layer.md), [docs/05_interviews.md](docs/05_interviews.md) |
| 4 | Online pipeline and front end | Done 2026-11-12; a pasted brief returns a ranked, explained list per slot | [docs/06_pipeline.md](docs/06_pipeline.md) |
| 5 | Evaluation: held-out deals, restriction stress test, consistency, data-room case studies, rationale grounding | First run done 2026-11-12; second run, after web enrichment, done 2026-11-13; no human judgement yet | [docs/09_evaluation.md](docs/09_evaluation.md) |
| 5a | Web enrichment of DFIs, development banks and guarantors | Done 2026-11-12: 162 institutions, 670 clauses, about USD 46 | [docs/08_as_built.md](docs/08_as_built.md) |
| 5b | Deal-count bonus in the ranking, tuned on a dev half and tested once on a test half | Done 2026-11-13; default weight 1.6 | [docs/09_evaluation.md](docs/09_evaluation.md) |
| next | Human blinded preference test; validate the 60 checkable restrictions; enrich the rest of the cohort evenly | Not started | [docs/09_evaluation.md](docs/09_evaluation.md) |
| later | Write results back to Supabase, only on the owner's go-ahead | Not started | [docs/07_sync_back.md](docs/07_sync_back.md) |

## Inputs prepared in advance

- `data/curation/merge_map.csv`, `data/curation/id_lookup.csv`, `data/curation/README.md` — duplicate groups and name-to-id lookups.
- `data/curation/review_categories.csv` — a category for every `REVIEW` row.
- `data/curation/pool_resolution.csv`, `data/curation/new_providers.csv` — guarantors, reinsurers and DFIs GAIA lacked, resolved and written up as new rows.
- `data/curation/extra_aliases.csv`, `data/curation/orphan_resolution.csv` — owner-confirmed aliases, and source-sheet names with no surviving institution row matched to providers.
- `data/curation/dropped_fields_assessment.md` — which GAIA fields are kept or dropped, with reasons.
- `data/private/interviews/` — interview extraction brief, per-file clause CSVs and the PIDG / GuarantCo / Dhamana split (git-ignored).

## Hard rules

- Never write to Supabase. Never import warm-intro tables or personal contact data.
- Never commit `data/snapshot/` or `data/private/`.
- "No signal" in GAIA means no evidence was found, not that the activity is absent. Missing data is unresolved, never a conflict.
- Never invent a mandate value. Unknown is a valid state.

## Open items for the owner

- **Validate restrictions.** 60 `only` / `excludes` clauses at 39 providers could eliminate providers but none is validated, so no provider can come out ineligible yet. Some web-extracted ones are over-broad. The web page has a button for this; `scripts/list_restrictions.py` lists them with evidence.
- **Human blinded preference test.** Analysts compare the pipeline's and the LLM judge's top 10 for real briefs without knowing which is which. All grading so far is by a model.
- **Uneven enrichment.** Enriching only the largest institutions lowered held-out recall for everyone else; the remaining focus cohort needs the same treatment, or the ranking needs to stop rewarding documentation volume.
- **Ranking weights.** The deal-count bonus (1.6) was tuned; the six field weights in `capstack/verdict.py` are still a first guess.
- **Local Postgres crashes.** The container crashed several times under evaluation load (a backend exiting with code 2); JIT and parallel query are off and the scripts retry, but the cause is unknown.
- **Alterra.** Its 8 interview clauses are quarantined until someone confirms the name-only GAIA row is the right institution.
- **Dhamana junior capital.** [docs/05_interviews.md](docs/05_interviews.md) and the private record disagree on what the CEO said about principal at risk; the clause is loaded as a low-confidence exclusion with a note.
- **Low-confidence duplicate groups** (6) and suspected category mis-tags: `data/snapshot/<date>/import_log.md` and `data/curation/README.md`.
- **22 `REVIEW` rows** still uncategorised after a web check: `data/curation/review_categories.csv`.
- **13 low-confidence new providers** held back, and 7 pool names unresolved: `data/curation/new_providers.csv`, `data/curation/pool_resolution.csv`.
- **Interviewed institutions missing from GAIA** (MAS / FAST-P, Ecofy) or matched only to a subsidiary (Standard Chartered): [docs/05_interviews.md](docs/05_interviews.md).
- **A read-only Supabase role.** The current connection string can write; the scripts only read.
