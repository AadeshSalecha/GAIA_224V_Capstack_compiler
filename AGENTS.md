# Agent instructions

Capstack compiler: match a climate-finance deal brief to capital providers, per capital-stack slot, with evidence for every answer. Private repository; its data is committed on purpose (`data/snapshot/`, `data/db/`, `data/private/`). Never make it public or copy that data elsewhere.

Supabase (project `mpraefffesshegofgfbr`) serves the `gaia` and `kb` schemas as Hyfin's knowledge layer. It is downstream of the local build, which imports from the committed snapshot `data/snapshot/2026-11-12/`.

## Read only what the task needs

| Task | Read |
|---|---|
| Any task: what is true now, what is next | [docs/status.md](docs/status.md) |
| Changing code or the database | [docs/08_as_built.md](docs/08_as_built.md), [db/schema.sql](db/schema.sql) |
| Ranking, solver, intake, or a new engine | [docs/evaluation.md](docs/evaluation.md), [docs/06_pipeline.md](docs/06_pipeline.md) |
| Anything that touches Supabase | [docs/07_sync_back.md](docs/07_sync_back.md) |
| The warm-intro app in Supabase | [docs/07_sync_back.md](docs/07_sync_back.md), then [docs/warm_unification.md](docs/warm_unification.md) |
| Import, merges, deals, mandate clauses, interviews | [docs/01](docs/01_import.md)–[05](docs/05_interviews.md), one stage each |
| Curated inputs | [data/curation/README.md](data/curation/README.md) |
| Old one-off scripts (snapshot export, cut-over) | [archive/README.md](archive/README.md) |
| Human rationale audit or poster | [human_review/README.md](human_review/README.md), [human_review/VERIFICATION.md](human_review/VERIFICATION.md) |
| Internal analyst application, deployment or recording | [analyst/AGENTS.md](analyst/AGENTS.md), [analyst/README.md](analyst/README.md), [analyst/VERIFICATION.md](analyst/VERIFICATION.md) |

## Commands

Run from the repository root.

| Task | Command |
|---|---|
| Set up a machine without Docker | `./scripts/cloud_setup.sh` |
| Start Postgres (127.0.0.1:5433) | `./scripts/pg_up.sh` (laptop: `./scripts/run.sh`, which restores the database on first start, then starts the web app) |
| Tests | `.venv/bin/python -m pytest -q tests` |
| Run one deal | `.venv/bin/python -m capstack.pipeline --deal-json examples/deal_pakistan_solar.json --no-llm-explain` |
| Web app | `.venv/bin/python -m uvicorn capstack.app:app --port 8000` |
| Rebuild database from snapshot (no API calls) | `./scripts/build_all.sh` |
| Rebuild evaluation copy (needs the main database) | `./scripts/make_eval_db.sh` |
| Analyst and compiler checks | `.venv/bin/python -m pytest -q tests analyst/tests` |
| Analyst edge checks and build | `node --test analyst/edge/tests/*.test.mjs` then `node analyst/build.mjs` |

## Rules

- **Human rationale review:** only the person supplies human ratings. Preserve the frozen sample and original wording; keep item-to-method/rank/repeat mappings and existing machine grades out of the reviewer UI until complete ratings are locked. Do not create human-result figures from fixtures, incomplete ratings or browser drafts. The poster uses the supplied report’s archived benchmark, with human panels pending until completed analysis; do not substitute live database counts.

- **Internal analyst application:** read [analyst/AGENTS.md](analyst/AGENTS.md) before changing `analyst/`. Its upload/model/compute APIs are private, document instructions are untrusted, and Supabase is a SELECT-only runtime source. Model synthesis and live matching must fail visibly when their credentials are missing. Do not substitute fixtures or an archived snapshot for a live run or walkthrough. Keep sample data rooms and video media outside Git.
- **Release evidence:** distinguish deployed code, configuration checks, fixture tests and successful live workflows in [analyst/VERIFICATION.md](analyst/VERIFICATION.md). Hosted extraction, genuine Claude intake, analyst confirmation, live Supabase/SQL/Z3 matching and the published walkthrough are verified. The final normal deployment restores the original human-only authentication and revokes temporary recording access. Distinguish local rollback integration tests from any independent inspection of hosted scratch state. Update the immutable image and deployment record after any subsequent rollout.
- **Internal credentials and recording:** Anthropic accepts `CLAUDE_API_KEY` as a secret alias, with `ANTHROPIC_API_KEY` preferred. Supabase uses a dedicated reader secret, with no production fact writes. Never put credential values or recording identity identifiers in docs or artifacts. Any temporary app-scoped recording identity needs bounded expiry and explicit policy/token/binding cleanup; normal user login and unsigned access must be checked after cleanup.

- **Supabase is production.** Write to it only as a planned change described in `docs/07_sync_back.md` or `docs/warm_unification.md`, after a backup, and say what you are about to change.
- **Backup scope:** a capture of role memberships, ACLs and RLS policies is an access-configuration backup. Do not describe it as a full database backup or a data restore test. The analyst reader adds SELECT access and nine role-scoped SELECT policies; it does not authorize changes to investor facts or warm-intro data.
- **Never invent a mandate value.** Unknown is a valid state (`unresolved`, or a category default marked `imputed`), never `observed`.
- **Restrictions eliminate only after a person validates them.** An agent records a verdict with `scripts/review_restrictions.py apply --no-validate`; it never validates.
- **Quotes are verbatim.** A clause whose quote is not found in its source text is dropped, not repaired.
- **Geography and instrument are never hard gates** unless a validated clause says so.
- **No personal data.** No contact columns, decision-maker names or warm-intro tables in this repository or its outputs. Web searches use institution names only, never the company's, the project's or a person's name.
- **Do not hand-edit** `data/snapshot/` (raw exports), `data/db/` (written by `pg_dump`) or `eval/results/heldout_deals.csv` (frozen test set).
- **Keep the knowledge layer engine-neutral.** `gaia.*` and `kb.*` hold facts and evidence any engine can read; engine output goes to `run.*` under a `system` name.

## Conventions

- Before researching a provider (web or text), check `kb.extraction_log`; it records every earlier attempt, including those that found nothing. `scripts/enrich_web.py --retry` re-researches on purpose.
- LLM steps use the API when `ANTHROPIC_API_KEY` is set; otherwise the offline harness (`eval/offline.py`, rules in `data/private/llm_tasks/WORKER.md`).
- Generated files are regenerated, never hand-edited: `eval/results/`, charts, coverage, the dump.
- Human-curated inputs live in `data/curation/`. Run outputs live in `data/private/` or `eval/results/`.
- Docs describe one current state. Update the affected doc, and `docs/status.md`, in the same change; no "first run / second run" history.
- Branches: one topic per branch with a descriptive name. Push to `main` only when the owner has said so for the task.
