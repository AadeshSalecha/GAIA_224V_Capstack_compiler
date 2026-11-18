# Handoff: state of the work and what is left (written 2026-11-16)

For whoever (person or agent) picks this up on another machine. Read `README.md`, `docs/08_as_built.md` and this file.

## Set up a machine

- Laptop with Docker: `./scripts/run.sh` (database in `pgdata/`, not in git).
- No Docker (cloud): `./scripts/cloud_setup.sh`. It installs Postgres, restores `data/db/gaia224v.sql.gz` on 127.0.0.1:5433, installs the Python packages and rebuilds the evaluation copy. Run and working on a Claude Code cloud machine on 2026-11-16. The cloud environment's setup script must enter the checkout first: `(cd GAIA_224V_Capstack_compiler && ./scripts/cloud_setup.sh)`.
- `ANTHROPIC_API_KEY` must be in the environment (or `.env`) for any LLM step. On 2026-11-16 the laptop's key was over its monthly limit and the cloud session had no key in its shell, so every LLM stage was run through the offline harness.
- This repository holds proprietary data (`data/snapshot/`, `data/db/`, `data/private/`). It must stay private.

## What is true now

- **Database** (`data/db/gaia224v.sql.gz`, the state of commit `1f0c669`): 4,667 capital providers, about 31,400 current clauses, 1,252 deals with corrected direction, web research on 677 institutions. This is the database the CS224V evaluation ran on; rerun any evaluation for the report against it.
- **Extended GAIA database: branch `gaia/dfi-deals-and-research-log`.** It holds the 2026-11-16 work for Hyfin's longer-term use: 3,918 deals (East Africa and the rest of Asia from the full DFI download), the 140 web-research retries through the API, the per-attempt research log in `kb.extraction_log`, and a held-out re-run on that database. `docs/GAIA_EXTENSION.md` on that branch says what changed, how to switch a machine between the two databases (drop both databases, check out the branch, run `./scripts/cloud_setup.sh`), and how to merge it once the report is final.
- **Restriction audit** (an independent agent, 2026-11-16; sheet in `data/private/restriction_review_audit.xlsx`, decisions in `data/curation/restriction_decisions.csv`): of 60 checkable restrictions, 16 right, 21 wrong, 19 partly, 4 unsure. Applied with `scripts/review_restrictions.py apply --by audit-agent --sheet ... --no-validate`: the 21 wrong ones are quarantined; the 16 right ones are recorded but NOT validated, because that is a person's decision. The regenerated sheet (`data/private/restriction_review.xlsx`, 78 rows) shows the agent's verdict and note next to each row.
- **Evaluation** (`docs/09_evaluation.md`, `docs/REPORT.md` section 8): all stages are run and consumed. Held-out set: 161 deals from 64 investors. LLM stages were answered by subagents through `eval/offline.py` (`status` shows every stage complete at the sample sizes used: judge 20 deals, RAG 30, web and agent 15, stress-test judge one answer per deal, case studies and consistency in full). Results are in `eval/results/`; earlier runs in `eval/results_archive/` are not comparable.
- **The CS224V evaluation is closed.** It ran on the database committed at `1f0c669` (1,252 deals); its results are in `eval/results/` and `data/private/grading/`, and `docs/REPORT.md`, `docs/09_evaluation.md` and `docs/10_data_coverage.md` describe it. The GPT grading (GPT-6 Luna through Codex, branch `codex-grading`, 1,635 tasks) is merged in. The extended GAIA database is on its own branch (above).
- **Docs** describe this state; the course report is `docs/REPORT_224V.md`, the comprehensive one `docs/REPORT.md`.

## What is left, in order

1. **A person reviews the restrictions**: open `data/private/restriction_review.xlsx`, confirm or overrule the agent's verdicts (the audit agent flagged a few calls worth a second look: CANPA no equity, the OPEC Fund quote, four "right by inference", AGF's figures taken from a mirror site), then `scripts/review_restrictions.py apply --by <initials>`. The 19 partly-right restrictions need corrected values. 18 restrictions in the sheet were not in the audit.
2. **The LLM re-ranking stage** the evaluation points to (`docs/REPORT.md` section 9.3): an LLM, given the solver's trace, orders the eligible top per slot.
3. After the report is final: merge branch `gaia/dfi-deals-and-research-log` (see its `docs/GAIA_EXTENSION.md`), then load the Convergence deal database when it arrives (its roadmap entry is on that branch).

## Rules that still apply

- Supabase is read-only. Nothing in `docs/07_sync_back.md` runs without the owner's go-ahead.
- No personal contact data, warm-intro data or people's names in outputs. Web searches use institution names only.
- Geography and instrument are never hard gates. A restriction eliminates only after a person validates it.
