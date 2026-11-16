# Handoff: state of the work and what is left (written 2026-11-16)

For whoever (person or agent) picks this up on another machine. Read `README.md`, `docs/08_as_built.md` and this file.

## Set up a machine

- Laptop with Docker: `./scripts/run.sh` (database in `pgdata/`, not in git).
- No Docker (cloud): `./scripts/cloud_setup.sh`. It installs Postgres, restores `data/db/gaia224v.sql.gz` on 127.0.0.1:5433, installs the Python packages and rebuilds the evaluation copy. It was written on the laptop and has not been run on a cloud machine yet: expect to fix small things.
- `ANTHROPIC_API_KEY` must be in the environment (or `.env`) for any LLM step. The key that was in the laptop's `.env` on 2026-11-16 was refused for hitting its monthly limit.
- This repository holds proprietary data (`data/snapshot/`, `data/db/`, `data/private/`). It must stay private.

## What is true now

- **Database** (`data/db/gaia224v.sql.gz`, dumped 2026-11-16): 4,667 capital providers, about 31,400 current clauses.
  - Dossier deal direction is corrected (`data/curation/deal_direction.csv`, applied by `scripts/load_deals.py`): 1,252 deals.
  - Web research covers 677 institutions (`data/snapshot/2026-11-12/web_enrichment.jsonl`). 296 lower-priority ones (focus group, 2-3 fields with evidence) are not researched: the ids are the tail of `data/private/coverage/enrich_ids.txt`; `scripts/enrich_web.py --ids-file` skips those already done.
- **Held-out set**: 161 deals from 64 investors, at most 5 per investor (`eval/results/heldout_deals.csv`). The evaluation copy (`gaia224v_eval`, `scripts/make_eval_db.sh`) has them removed, plus 49 clauses whose quote names a held-out counterparty.
- **Results in `eval/results/heldout_ranks.csv`**: all systems that need no model, on all 161 deals. `full` uses the default weights, which include the deal-count bonus 1.6; `full_dealcount_0.05` is close to no bonus. Earlier runs are in `eval/results_archive/` and are not comparable (wrong deal direction).
- **LLM-based systems** (LLM judge, RAG re-rank, web, agent, case studies, stress-test judge, consistency): being produced through the offline harness, because the API key had no credit. `eval/offline.py status` shows how far each stage is. Tasks and answers are in `data/private/llm_tasks/<stage>/`. Answered so far (2026-11-16, nothing consumed yet): heldout_judge 400/600, heldout_rag 30/30, heldout_web 15/30, heldout_agent 15/30, casestudy 236/264, restrictions_judge 0/465, consistency_reword 6/6, consistency_intake 3/9 (consistency_judge is emitted only after intake is consumed).

## What is left, in order

1. Finish the LLM-based stages. Two ways, do not mix them within one stage:
   - With a working API key (preferred, about USD 130): `eval/heldout.py --systems llm_web,rag,agent,llm_judge --split test --sample 30 --save-top 20 --workers 3`, `eval/casestudy.py` (see its flags), `eval/restrictions.py`, `eval/consistency.py`.
   - Without one: worker subagents answer the task files. `eval/batch.py make/put` packs tasks into one file per worker; `data/private/llm_tasks/jobs.json` lists the batches already made. Then `eval/offline.py consume <stage>` for each stage (`--partial` if some items are missing). Consistency is a chain: `consume consistency_intake`, `emit consistency_judge`, answer, `consume consistency_judge`.
   - Sample sizes used in the offline run: LLM judge on the first 20 held-out test deals, RAG on 30, web and agent on the first 15, stress-test judge one answer per deal (155) instead of three.
2. `eval/gpt_grading.py export`, then have a GPT model grade (`docs/CODEX_GRADING.md`), then `eval/gpt_grading.py score`.
3. `.venv/bin/python -m eval.coverage` and refresh `docs/10_data_coverage.md` with the new numbers (quick wins only).
4. Rewrite `docs/REPORT.md` and `docs/09_evaluation.md` as ONE final state: the database as it is now (enriched, deal direction corrected), no "first run / second run / before enrichment" history. Add the three new baselines, the corrected held-out numbers, the GPT-graded results, and a short note on how each LLM baseline was run. Update `docs/08_as_built.md`, `README.md`, `ROADMAP.md`.
5. Regenerate the restriction review sheet (`scripts/review_restrictions.py make`); verdicts already applied are kept.
6. Commit and push.

## Rules that still apply

- Supabase is read-only. Nothing in `docs/07_sync_back.md` runs without the owner's go-ahead.
- No personal contact data, warm-intro data or people's names in outputs. Web searches use institution names only.
- Geography and instrument are never hard gates. A restriction eliminates only after a person validates it.
