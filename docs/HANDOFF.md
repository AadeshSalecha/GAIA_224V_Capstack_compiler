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
- **The CS224V evaluation is closed.** It ran on the database committed at `1f0c669` (1,252 deals); its results are in `eval/results/` and `data/private/grading/`, and `docs/REPORT.md`, `docs/09_evaluation.md` and `docs/10_data_coverage.md` describe it. The GPT grading (GPT-6 Luna through Codex, branch `codex-grading`, 1,635 tasks) is merged in. The extended GAIA database (3,918 deals, retried web research) is the one in `data/db/` now; a held-out re-run on it, systems without a model only, is in `eval/results_archive/gaia_dfi_deals_2026-11-16/`. To reproduce the class evaluation, restore the dump from `1f0c669`.
- **Docs** (`REPORT.md`, `09_evaluation.md`, `10_data_coverage.md`, `08_as_built.md`, `README.md`, `ROADMAP.md`) describe this one state.

## What is left, in order

1. **A person reviews the restrictions**: open `data/private/restriction_review.xlsx`, confirm or overrule the agent's verdicts (the audit agent flagged a few calls worth a second look: CANPA no equity, the OPEC Fund quote, four "right by inference", AGF's figures taken from a mirror site), then `scripts/review_restrictions.py apply --by <initials>`. The 19 partly-right restrictions need corrected values. 20 restrictions in the sheet were not in the audit.
2. **The LLM re-ranking stage** the evaluation points to (`docs/REPORT.md` section 9.3): an LLM, given the solver's trace, orders the eligible top per slot.
3. Load the Convergence deal database when it arrives ([ROADMAP.md](../ROADMAP.md)).
4. Optional, with `ANTHROPIC_API_KEY` set: re-run the LLM baselines, the stress test, the consistency test and the case studies on the extended database with a pinned model (about USD 130), and grade them again.

## Rules that still apply

- Supabase is read-only. Nothing in `docs/07_sync_back.md` runs without the owner's go-ahead.
- No personal contact data, warm-intro data or people's names in outputs. Web searches use institution names only.
- Geography and instrument are never hard gates. A restriction eliminates only after a person validates it.
