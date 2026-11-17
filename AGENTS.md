# Agent instructions

Capital-stack compiler for climate-finance matching: a deal brief goes in, a ranked, explained list of capital providers per slot comes out. CS224V project, also used at Hyfin. This is a **private** repository and its data is committed on purpose, including `data/private/`, `data/snapshot/` and the database dump `data/db/`. Do not make it public or copy those folders elsewhere.

## Start here

1. [docs/HANDOFF.md](docs/HANDOFF.md): what is done and what is left, in order.
2. [docs/08_as_built.md](docs/08_as_built.md): how it is built and run, what is in the database, where the build differs from the plan.
3. Only when the task needs them: [docs/09_evaluation.md](docs/09_evaluation.md) (evaluation), [docs/REPORT.md](docs/REPORT.md) (full write-up), [docs/01](docs/01_import.md)–[06](docs/06_pipeline.md) (one phase each).

## Commands

Run everything from the repository root with `.venv/bin/python`.

| Task | Command |
|---|---|
| Start database and web app (Docker) | `./scripts/run.sh` |
| Set up without Docker (cloud session) | `./scripts/cloud_setup.sh`, run from the checkout |
| Web app only | `.venv/bin/python -m uvicorn capstack.app:app --port 8000` |
| Tests (13 solver tests) | `.venv/bin/python -m pytest -q tests` |
| Rebuild evaluation copy | `./scripts/make_eval_db.sh` |
| Redraw figures (no database, no API) | `.venv/bin/python eval/charts.py` |

## Rules

- **Supabase is read-only.** Never write to it. Nothing in [docs/07_sync_back.md](docs/07_sync_back.md) runs without the owner's go-ahead.
- **Never invent a mandate value.** Unknown is a valid state (`unresolved`, or a category default marked `imputed`), never `observed`.
- **Restrictions eliminate only after a person validates them.** An agent's review may record a verdict but must not validate: use `scripts/review_restrictions.py apply --no-validate`.
- **Quotes are verbatim.** A clause without a quote found in its source text is dropped, not repaired.
- **Geography and instrument are never hard gates** unless a validated clause says so.
- **No personal data in outputs.** No contact columns, decision-maker names or warm-intro tables. Web searches use institution names only, never the project or company name or a person's name.
- **Grading stays blind.** When a model grades, it does not open `data/private/grading/_key.json`, `eval/results/*grades*.csv` or `eval/results/grounding.csv`, and does no web search ([docs/CODEX_GRADING.md](docs/CODEX_GRADING.md)).
- **Evaluation copy is separate.** Held-out deals exist only in `gaia224v_eval`. Never leave them in the main database.

## Conventions

- Generated outputs are regenerated, not hand-edited: charts (`eval/charts.py`), coverage (`eval/coverage.py`), held-out summaries (`eval/report_heldout.py`).
- Documentation describes one current state. Do not add "first run / second run" history; update the affected doc in the same change.
- The CS224V report (`docs/REPORT_224V.md` for the course, `docs/REPORT.md` comprehensive, `09_evaluation.md`, `10_data_coverage.md`, `eval/results/`) is closed: it describes the evaluation on the database at commit `1f0c669`. Do not refresh its numbers from the extended GAIA database; put new results in `eval/results_archive/` and the GAIA docs.
- LLM steps run through the API when `ANTHROPIC_API_KEY` is set, or through the offline harness otherwise. The harness rules are in `data/private/llm_tasks/WORKER.md`; see [docs/09_evaluation.md](docs/09_evaluation.md#reproducing).
- Human-curated inputs live in `data/curation/`. Anything produced by a run lives in `data/private/` or `eval/results/`.
- Before researching a provider (web or text), check `kb.extraction_log`: it records every earlier attempt, including those that found nothing. `scripts/enrich_web.py --retry` re-researches on purpose.

## Where things are

- `capstack/`: the pipeline. Intake (`intake.py`), SQL pass (`shortlist.py`), Z3 verdict (`verdict.py`), explanations (`explain.py`), web app (`app.py`, `web/`).
- `scripts/`: export, load and build the database; restriction review; environment setup.
- `eval/`: evaluation scripts, baselines, the offline harness (`offline.py`, `batch.py`, `sql_ro.py`), grading hand-off (`gpt_grading.py`), results.
- `db/schema.sql`: the schema. `data/db/gaia224v.sql.gz`: the database dump.
- `PLAN.md` is the older plan; `ROADMAP.md` lists what is out of scope on purpose.
