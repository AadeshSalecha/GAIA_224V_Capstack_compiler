# Evaluation: the benchmark for matching engines

Read this before changing ranking, the solver, the intake, or adding an engine (an LLM reranker, a hybrid). Every engine is compared on the same tests and the same frozen deals, so a change can be judged by its numbers rather than by a few examples.

The CS224V course evaluation (all five tests, blind GPT grading, method and limits) is on branch `archive/cs224v`: `docs/09_evaluation.md` and `docs/REPORT.md` there. Its numbers describe the database as of commit `1f0c669` (1,252 deals) and are not comparable with runs on the current database.

## Engines and baselines

A system is named by its two stages, *candidates → ordering*. The code name is what `eval/` and `run.match_run.system` use.

| Code name | Candidates | Ordering |
|---|---|---|
| `full` (`satir_verdict`) | SQL shortlist (SatIR), top 300 | Z3 verdict, then evidence ranking with the deal-count bonus |
| `rules_only` | SQL shortlist | Its own evidence ordering |
| `llm_judge` | SQL shortlist, top 20 | An LLM reads each mandate record and re-orders |
| `rag` | Embedding retrieval, top 100 | An LLM re-orders the top 50 |
| `agent` | The agent's own read-only SQL and web search | The agent |
| `llm_web` | The model's knowledge and web search | The LLM |
| `popularity_country`, `popularity_overall` | Recorded deals (in the country / overall) | Deal count |

Variants of `full`: `full_dealcount_<w>` (bonus weight w), `abl_no_shortlist`, `abl_no_missing_policy`, `abl_trust_unvalidated` ([08_as_built.md](08_as_built.md), "For the evaluator"). A new engine gets a code name in `eval/heldout.py: SYSTEMS` (or `eval/baselines.py` for LLM systems) and writes its runs to `run.match_run` with that name.

## The tests

| Test | Question | Script | Needs a model |
|---|---|---|---|
| 1. Held-out deals | Given a past deal's country, instrument and amount, where does the investor that did it rank? | `eval/heldout.py`, `eval/report_heldout.py` | Only the LLM systems |
| 2. Restriction stress test | Does a deal that breaks a recorded restriction get rejected, and a compliant one left alone? | `eval/restrictions.py` | Only `llm_judge` |
| 3. Consistency | Does the answer change on a rerun or a reworded brief? | `eval/consistency.py` | Yes (intake) |
| 4. Data-room case studies | Are the top 10 per slot plausible on real briefs? Graded blind. | `eval/casestudy.py`, `eval/gpt_grading.py` | Yes, plus a grader |
| 5. Grounding | Is every claim in a written rationale supported by the evidence its writer had? Graded blind. | `eval/casestudy.py`, `eval/gpt_grading.py` | Yes, plus a grader |

Test 1 is the main benchmark: 161 deals from 64 investors (at most 5 per investor), removed from a copy of the database (`gaia224v_eval`) together with every clause derived from them or quoting their counterparty. The set is frozen in `eval/results/heldout_deals.csv`; adding deals to the database does not change it. Deals are split into `dev` and `test` halves by md5 order: tune on `dev`, report on `test` once.

## Running it

```bash
./scripts/make_eval_db.sh
.venv/bin/python eval/heldout.py
.venv/bin/python eval/heldout.py --systems llm_judge,rag,agent,llm_web --split test --sample 30 --save-top 20 --workers 3
.venv/bin/python eval/report_heldout.py
.venv/bin/python eval/restrictions.py
.venv/bin/python eval/casestudy.py
.venv/bin/python eval/consistency.py
```

- `gaia224v_eval` is not in the dump. On a machine that has just restored the main database (a laptop's first `./scripts/run.sh`), rebuild it with `./scripts/make_eval_db.sh` before running anything else here.
- The first two lines and `report_heldout.py` need no model.
- The LLM lines call the Anthropic API (the full set cost about USD 130 on the course run).
- Without an API key, the same stages run through the offline harness: `eval/offline.py emit <stage>`, workers answer the task files (rules in `data/private/llm_tasks/WORKER.md`, `eval/batch.py`), then `eval/offline.py consume <stage>`. `eval/offline.py status` shows progress.
- `casestudy.py` and `consistency.py` read the briefs in `data/private/eval_datarooms/`.
- `eval/charts.py` and `eval/coverage.py` redraw charts and coverage from the result files, with no model; they write to `eval/results/img/`.

## Blind grading

Every system under test uses Claude, so Tests 4 and 5 (and graded top-10 lists for Test 1) are graded by a model from another family.

1. `eval/gpt_grading.py export` writes task files to `data/private/grading/` and a `_key.json` that records which system proposed each item.
2. The grader answers each task following the task's own `instructions` field, and writes `<type>_answers.jsonl` there.
3. `eval/gpt_grading.py score` joins the answers to the key and writes `eval/results/gpt_*.csv`.

The grader must not open `_key.json`, `eval/results/*grades*.csv`, `eval/results/*grounding*.csv` or `data/private/eval_datarooms/casestudy_run_*.json`, and does no web search. The course run's grading guide (`docs/CODEX_GRADING.md` on `archive/cs224v`) has the full procedure for a Codex grader.

## Leakage

- Engines run against `gaia224v_eval` only; the held-out deals never exist in `gaia224v`.
- An engine, prompt or agent must not read `eval/results/` or `data/private/heldout_top*/`. The agent baseline reaches the database only through `eval/sql_ro.py`, which blocks dossier text and earlier results.
- Choose weights on the `dev` half; `full_dealcount_1.6` was chosen this way.
- Do not reselect the held-out set (`eval/prepare_heldout.py --reselect`) without the owner's go-ahead.

## Current results

`eval/results/` holds Test 1 on the current database (3,918 deals, run 2026-11-16). Share of deals whose true investor is in the top k:

| System | top 5 | top 10 | top 20 | MRR |
|---|---|---|---|---|
| `full` | 26.7% | 39.8% | 58.4% | 0.151 |
| `rules_only` | 23.0% | 32.9% | 50.3% | 0.136 |
| `popularity_country` | 26.7% | 36.0% | 40.4% | 0.153 |
| `popularity_overall` | 15.5% | 31.1% | 54.0% | 0.108 |

The LLM systems' rows in `heldout_ranks.csv` (`llm_judge` 20 deals, `rag` 30, `agent` and `llm_web` 15) are from the course run on the earlier database and were not re-run. Compare them with care, and re-run them before drawing conclusions about an LLM engine. Tests 2 to 5 have not been run on the current database.
