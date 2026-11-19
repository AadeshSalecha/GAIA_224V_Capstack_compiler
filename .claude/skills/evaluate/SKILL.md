---
name: evaluate
description: Run the held-out benchmark and the other evaluation tests to compare matching engines (SatIR/VERDICT, rules only, LLM judge or rerank, RAG, agent). Use when changing ranking, the solver, intake or adding an engine, or when asked how well matching works.
---

# Evaluate a matching engine

Read `docs/evaluation.md` first; it has the tests, the commands and the result files. The short version:

1. `./scripts/make_eval_db.sh` rebuilds `gaia224v_eval` and holds out the frozen test deals (`eval/results/heldout_deals.csv`). The dump holds only the main database, so run it first on a machine that has just restored `gaia224v` (a laptop's first `./scripts/run.sh`).
2. `.venv/bin/python eval/heldout.py --systems <names>` ranks every held-out deal; `.venv/bin/python eval/report_heldout.py` writes `eval/results/heldout_summary.csv`.
3. Compare against the committed `eval/results/heldout_summary.csv` and report recall@5/10/20 for the systems you changed.

## Rules

- **No leakage.** Engines run only against `gaia224v_eval`. Never tune on the test split: choose weights on `--split dev`, then run `--split test` once. Never read `heldout_deals.csv` or `heldout_ranks.csv` from inside an engine or prompt.
- **Same deals for every system.** Do not reselect the held-out set (`prepare_heldout.py --reselect`) without the owner's go-ahead; it breaks comparison with every earlier result.
- **Grading stays blind.** A grading model must not see which system proposed an item (`_key.json`), the graded CSVs or the systems' run files, and does no web search.
- LLM systems cost API money; state the expected cost before a full run. Without `ANTHROPIC_API_KEY`, use the offline harness (`eval/offline.py`).
- Results files are regenerated, never hand-edited. Commit the new `eval/results/` files together with the code change that produced them.
