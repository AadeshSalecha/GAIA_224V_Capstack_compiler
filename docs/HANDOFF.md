# Handoff: state of the work and what is left (written 2026-11-16)

For whoever (person or agent) picks this up on another machine. Read `README.md`, `docs/08_as_built.md` and this file.

## Set up a machine

- Laptop with Docker: `./scripts/run.sh` (database in `pgdata/`, not in git).
- No Docker (cloud): `./scripts/cloud_setup.sh`. It installs Postgres, restores `data/db/gaia224v.sql.gz` on 127.0.0.1:5433, installs the Python packages and rebuilds the evaluation copy. Run and working on a Claude Code cloud machine on 2026-11-16. The cloud environment's setup script must enter the checkout first: `(cd GAIA_224V_Capstack_compiler && ./scripts/cloud_setup.sh)`.
- `ANTHROPIC_API_KEY` must be in the environment (or `.env`) for any LLM step. On 2026-11-16 the laptop's key was over its monthly limit and the cloud session had no key in its shell, so every LLM stage was run through the offline harness.
- This repository holds proprietary data (`data/snapshot/`, `data/db/`, `data/private/`). It must stay private.

## What is true now

- **Database** (`data/db/gaia224v.sql.gz`, rebuilt and dumped 2026-11-16): 4,667 capital providers, 31,735 current clauses, 3,918 deals (319 dossier deals with corrected direction; 3,599 DFI disclosures, now including East Africa and the rest of South, South-East and East Asia from the full DFI download), web research on 677 institutions with clauses kept for 448. The 140 institutions where a subagent had found nothing were researched again through the API (USD 34; 66 yielded clauses). Every research attempt, including the 586 that kept nothing, is a row in `kb.extraction_log`. 296 lower-priority institutions (focus group, 2-3 fields with evidence) are not researched: the tail of `data/private/coverage/enrich_ids.txt`; `scripts/enrich_web.py --ids-file` skips those already done.
- **Restriction audit** (an independent agent, 2026-11-16; sheet in `data/private/restriction_review_audit.xlsx`, decisions in `data/curation/restriction_decisions.csv`): of 60 checkable restrictions, 16 right, 21 wrong, 19 partly, 4 unsure. Applied with `scripts/review_restrictions.py apply --by audit-agent --sheet ... --no-validate`: the 21 wrong ones are quarantined; the 16 right ones are recorded but NOT validated, because that is a person's decision. The regenerated sheet (`data/private/restriction_review.xlsx`, 80 rows; some restrictions are new from the latest web research and were not audited) shows the agent's verdict and note next to each row.
- **Evaluation** (`docs/09_evaluation.md`, `docs/REPORT.md` section 8): all stages are run and consumed. Held-out set: 161 deals from 64 investors. LLM stages were answered by subagents through `eval/offline.py` (`status` shows every stage complete at the sample sizes used: judge 20 deals, RAG 30, web and agent 15, stress-test judge one answer per deal, case studies and consistency in full). Results are in `eval/results/`; earlier runs in `eval/results_archive/` are not comparable.
- Held-out test, systems that need no model: re-run on the current database. The LLM baselines and the stress test, consistency test and case studies ran on the database before the extra DFI deals, the audit and the research retry; `docs/09_evaluation.md` says so. The held-out set is frozen in `eval/results/heldout_deals.csv` (`eval/prepare_heldout.py --reselect` draws a new one).
- **Docs** (`REPORT.md`, `09_evaluation.md`, `10_data_coverage.md`, `08_as_built.md`, `README.md`, `ROADMAP.md`) describe this one state.

## What is left, in order

1. **GPT grading.** `data/private/grading/*_tasks.jsonl` are exported (360 relevance, 440 grounding, 824 held-out tasks). Have a GPT model grade them (`docs/CODEX_GRADING.md`), then run `.venv/bin/python eval/gpt_grading.py score`, `.venv/bin/python eval/charts.py` and `.venv/bin/python -m eval.coverage`. Fill in the pending parts: `docs/09_evaluation.md` Tests 4 and 5 and the graded held-out result, `docs/REPORT.md` sections 8.5 and 8.6 (and the last sentence of its summary), `docs/10_data_coverage.md` "Case studies".
2. **A person reviews the restrictions**: open `data/private/restriction_review.xlsx`, confirm or overrule the agent's verdicts (the audit agent flagged a few calls worth a second look: CANPA no equity, the OPEC Fund quote, four "right by inference", AGF's figures taken from a mirror site), then `scripts/review_restrictions.py apply --by <initials>`. The 19 partly-right restrictions need corrected values. 20 restrictions in the sheet were not in the audit.
3. **Paraphrase test of the intake**: in the offline run one worker read all wordings of two deals, so that part of the consistency test measured nothing. Re-run `eval/consistency.py` with an API key, or re-answer `consistency_intake` with one worker per task.
4. Optional, with `ANTHROPIC_API_KEY` set: re-run the LLM baselines, the stress test and the case studies on the current database with a pinned model (`eval/heldout.py --systems llm_web,rag,agent,llm_judge --split test --sample 30 --save-top 20`, `eval/restrictions.py`, `eval/casestudy.py`, `eval/consistency.py`; about USD 130), then re-export the grading tasks.
5. Load the Convergence deal database when it arrives ([ROADMAP.md](../ROADMAP.md)).

## Rules that still apply

- Supabase is read-only. Nothing in `docs/07_sync_back.md` runs without the owner's go-ahead.
- No personal contact data, warm-intro data or people's names in outputs. Web searches use institution names only.
- Geography and instrument are never hard gates. A restriction eliminates only after a person validates it.
