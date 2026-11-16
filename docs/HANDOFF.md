# Handoff: state of the work and what is left (written 2026-11-16)

For whoever (person or agent) picks this up on another machine. Read `README.md`, `docs/08_as_built.md` and this file.

## Set up a machine

- Laptop with Docker: `./scripts/run.sh` (database in `pgdata/`, not in git).
- No Docker (cloud): `./scripts/cloud_setup.sh`. It installs Postgres, restores `data/db/gaia224v.sql.gz` on 127.0.0.1:5433, installs the Python packages and rebuilds the evaluation copy. It was written on the laptop and has not been run on a cloud machine yet: expect to fix small things.
- `ANTHROPIC_API_KEY` must be in the environment (or `.env`) for any LLM step. The owner's key works as of 2026-11-16 and has about USD 200 for this whole run: enrichment plus every LLM evaluation stage. Track spend and leave a margin.
- No Supabase access is needed: everything runs on the restored local database.
- This repository holds proprietary data (`data/snapshot/`, `data/db/`, `data/private/`). It must stay private.

## What is true now

- **Database** (`data/db/gaia224v.sql.gz`, dumped 2026-11-16): 4,667 capital providers, about 31,400 current clauses.
  - Dossier deal direction is corrected (`data/curation/deal_direction.csv`, applied by `scripts/load_deals.py`): 1,252 deals.
  - Web research covers 677 institutions (`data/snapshot/2026-11-12/web_enrichment.jsonl`). 296 lower-priority ones (focus group, 2-3 fields with evidence) are not researched: the ids are the tail of `data/private/coverage/enrich_ids.txt`; `scripts/enrich_web.py --ids-file` skips those already done.
- **Held-out set**: 161 deals from 64 investors, at most 5 per investor (`eval/results/heldout_deals.csv`). The evaluation copy (`gaia224v_eval`, `scripts/make_eval_db.sh`) has them removed, plus 49 clauses whose quote names a held-out counterparty.
- **Results in `eval/results/heldout_ranks.csv`**: all systems that need no model, on all 161 deals. `full` uses the default weights, which include the deal-count bonus 1.6; `full_dealcount_0.05` is close to no bonus. Earlier runs are in `eval/results_archive/` and are not comparable (wrong deal direction).
- **LLM-based systems** (LLM judge, RAG re-rank, web, agent, case studies, stress-test judge, consistency): being produced through the offline harness, because the API key had no credit. `eval/offline.py status` shows how far each stage is. Tasks and answers are in `data/private/llm_tasks/<stage>/`. Answered so far (2026-11-16, nothing consumed yet): heldout_judge 400/600, heldout_rag 30/30, heldout_web 15/30, heldout_agent 15/30, casestudy 236/264, restrictions_judge 0/465, consistency_reword 6/6, consistency_intake 3/9 (consistency_judge is emitted only after intake is consumed).

## What is left, in order

1. **Finish enrichment** (about USD 65). Research the 296 remaining providers: `.venv/bin/python scripts/enrich_web.py --ids-file data/private/coverage/enrich_ids.txt --budget 65` (it skips ids already in the log). It writes clauses straight into `gaia224v`. Then `.venv/bin/python scripts/llm_clauses_io.py export`, re-dump the database (`pg_dump -h 127.0.0.1 -p 5433 -U gaia -d gaia224v | gzip > data/db/gaia224v.sql.gz`), rebuild the evaluation copy (`scripts/make_eval_db.sh`, which also re-removes clauses that name a held-out counterparty), and re-run the systems that need no model (`eval/heldout.py`, as in `09_evaluation.md`). The held-out deals stay the same.
2. **LLM-based stages, through the API** (about USD 130). Offline answers already in `data/private/llm_tasks/` were made on the database before step 1. Do not mix them with API runs. Use them only if the money runs out, and say so in the report. Commands: `eval/heldout.py --systems llm_web,rag,agent,llm_judge --split test --sample 30 --save-top 20 --workers 3`, `eval/casestudy.py` (see its flags), `eval/restrictions.py`, `eval/consistency.py`. If the budget is short, cut the stress-test judge to one answer per deal first.
   - Fallback without credit: worker subagents answer the task files (`eval/batch.py make/put`, then `eval/offline.py consume <stage>`). Consistency is a chain: `consume consistency_intake`, `emit consistency_judge`, answer, `consume consistency_judge`.
3. **GPT grading.** Run `eval/gpt_grading.py export`, commit and push the task files. Then **STOP and tell the owner to run Codex**: the owner does this by hand in the Codex app, following `docs/CODEX_GRADING.md`. Continue with steps 4 and 5 while waiting. Once Codex has pushed its answers, pull and run `eval/gpt_grading.py score`.
4. `.venv/bin/python -m eval.coverage` and refresh `docs/10_data_coverage.md` (quick wins only).
5. Regenerate the restriction review sheet (`scripts/review_restrictions.py make`). Verdicts already applied are kept.
6. **Rewrite the reports** (after the GPT scores are in), following "Report framing" below. Update `docs/09_evaluation.md`, `docs/08_as_built.md`, `README.md` and `ROADMAP.md` to the same final state.
7. Commit and push.

## Report framing (the owner's instructions)

- **One final state.** The database is simply what the system runs on: enriched, deal direction corrected. Leave out enrichment passes, dossier fixes, first versus second runs, and "before/after enrichment". Graders and Hyfin users care about the systems built on the data, not how the data was obtained. This is not to hide anything, so describe the data sources plainly where a reader needs them.
- **Two reports.** `docs/REPORT.md` is comprehensive: build on what is there. `docs/REPORT_224V.md` (new) is written for the CS224V teaching team: the pipeline, why its complexity is justified, and the evaluation results.
- **SatIR and VERDICT by name.** The SQL shortlist pass is the SatIR-style constraint-satisfaction retrieval: call it that, at least in the 224V report. The Z3 MaxSMT step is VERDICT-style.
- **"Improved upon", not "departs from".** Sections such as "Where this project departs from SatIR/VERDICT" become how we adapted and improved them for this domain, for example validation-gated elimination, ranking inside the pass, and missing data as the normal case. This shows the novelty.
- **Diagram.** Remove data provenance and enrichment from it. Show the flow from brief intake to typed facts, then the SatIR shortlist (SQL over clauses, with vocabulary closure), then VERDICT (Z3 MaxSMT over the top N per slot), then ranking and explanation. Label SatIR and VERDICT where they act.
- **AI declaration.** A section of at most 7 bullets on where AI (Claude, and GPT as the second grader) helped: code, data research, evaluation, writing.
- **LLM-as-judge results** come from the run after all enrichment, graded by both Claude and GPT. Report agreement between the two graders.
- **ROADMAP.md, add these** (Hyfin-facing, not needed in the 224V report):
  - An LLM chat in the frontend, to help ingest briefs and to evaluate results.
  - Better ranking: the score today is mostly a proxy for how much evidence a provider has.
  - A large de-duplication pass for cases where one institution appears under several names: entity linking (for example Wikipedia/Wikidata ids) plus a quick human review UI that shows two or more candidate names with their evidence, with merge / don't merge buttons.
  - Capturing human feedback: thumbs up/down, and A/B tests that show two outputs and ask which is better.
  - Connecting to the warm-intro database.
  - Graph structure: edges between institutions that have done deals together.
  - More historical-deal databases. Check whether the scraped Convergence data is already loaded.
  - The derived "deduction" layer of facts, and how to grow it over time.

## Rules that still apply

- Supabase is read-only. Nothing in `docs/07_sync_back.md` runs without the owner's go-ahead.
- No personal contact data, warm-intro data or people's names in outputs. Web searches use institution names only.
- Geography and instrument are never hard gates. A restriction eliminates only after a person validates it.
