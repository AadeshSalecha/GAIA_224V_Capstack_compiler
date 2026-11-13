# 09 — Evaluation (first pass, 2026-11-12)

Five tests, none of which needs an expert-curated shortlist. Every number here comes from the scripts in `eval/` and the files in `eval/results/`. Read "What these results do and do not show" before quoting any of it.

## Systems compared

| Name | What it is |
|---|---|
| `full` | The pipeline: SQL shortlist, Z3 MaxSMT verdict for the top 300, ranking by verdict then unproven fit. |
| `rules_only` | The SQL shortlist ranking only. No solver. |
| `llm_judge` | Claude Opus 5.5 judges the top 20 of the SQL shortlist from each provider's mandate record and re-orders them. |
| `abl_no_missing_policy` | `full`, but a deal field with no observed evidence makes the provider ineligible. |
| `abl_no_shortlist` | `full`, but the solver runs on every provider, not the top 300. |
| `abl_trust_unvalidated` | `full`, but restrictions no person has validated can eliminate. |
| `popularity_overall`, `popularity_country` | Two lookups with no mandate knowledge: most recorded deals overall; most recorded deals in the deal's country (ties broken by the deal's instrument). Added as a sanity floor. |

## Test 1 — held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did the deal?

**Method.** 329 disclosed deals from 184 investors were removed from a copy of the database (`gaia224v_eval`), at most 3 per investor so one prolific DFI cannot dominate. Every clause derived from deal history was rebuilt without them (deal-history clauses fell from about 600 to 222). Each deal was then run as a structured deal with one slot. Sector was left unstated because the deal records carry no usable sector. `llm_judge` ran on 24 of the deals.

**Results, all 329 deals** (share of deals whose true investor is in the top k):

| System | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| `popularity_overall` | 4.6% | 9.1% | 17.0% | 32.2% | 37.7% |
| `popularity_country` | **16.1%** | **22.2%** | 26.4% | 28.6% | 28.6% |
| `rules_only` | 9.7% | 18.2% | 29.2% | 47.7% | 55.6% |
| `full` | 8.2% | 14.9% | **30.7%** | **55.9%** | **71.1%** |
| `abl_no_missing_policy` | 8.5% | 12.8% | 28.3% | 55.3% | 70.5% |
| `abl_no_shortlist` | 8.2% | 14.9% | 30.7% | 55.9% | 70.8% |
| `abl_trust_unvalidated` | 8.2% | 14.9% | 30.7% | 55.9% | 71.1% |

**The 24-deal subset where `llm_judge` also ran:**

| System | top 5 | top 10 | top 20 | top 50 | Seconds per deal |
|---|---|---|---|---|---|
| `rules_only` | 4.2% | 12.5% | 29.2% | 41.7% | about 1 |
| `llm_judge` | **16.7%** | **20.8%** | 29.2% | 29.2% | about 75 |
| `full` | 4.2% | 8.3% | **33.3%** | **54.2%** | about 1 |

**By how often the investor appears in the deal data** (top 10 / top 50):

| Investor group | Deals | `popularity_country` | `rules_only` | `full` |
|---|---|---|---|---|
| Frequent (10 or more deals) | 30 | 86.7% / 90.0% | 73.3% / 100% | 86.7% / 100% |
| Occasional (4 to 9) | 81 | 51.9% / 67.9% | 38.3% / 77.8% | 19.8% / 77.8% |
| Rare (1 to 3) | 218 | 2.3% / 5.5% | 3.2% / 29.4% | 3.2% / 41.7% |

**What it shows.**

- **Recall of the SQL pass.** The true investor was never eliminated (329 of 329 kept); its median rank in the shortlist was 56 of 4,667.
- **The solver stage improves depth, not the very top.** `full` beats `rules_only` from the top 20 down (56% against 48% in the top 50, 71% against 56% in the top 100), and is slightly behind in the top 5 and 10.
- **A deal-count lookup wins the top 5** (16% against 8%) but stops at 29%: it cannot find an investor with no other deal in that country. For rare investors, which are two thirds of the test, `full` finds 42% in the top 50 against 6% for the lookup.
- **Why `full` is weak at the very top.** Its ranking treats "one recorded deal in this country" and "eight recorded deals" as the same strength of evidence, and breaks ties by id. The occasional-investor row shows the cost. Using deal count as a ranking input is the obvious next change; it has not been made, because tuning on this test set would invalidate it.
- **The missing-data policy matters.** With it switched off, 86 of the 266 true investors the solver judged came out `ineligible`. With it on, none did. This is the main result in favour of treating missing information as an assumption, not a failure.
- **The top-300 cut costs little.** Running the solver on all 4,667 providers changes nothing above rank 100.
- **`abl_trust_unvalidated` is identical to `full`** here, because the 19 checkable restrictions almost never touch these deals. Test 2 covers that case directly.
- **`llm_judge` is better in the top 5 on its subset** (4 of 24 deals against 1 of 24), cannot recover anything below rank 20, and takes about 75 seconds per deal against about 1. Twenty-four deals is too few to call the top-5 gap a result.

## Test 2 — restriction stress test

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each of the 18 distinct restrictions the solver can check, a control deal that respects all of that provider's restrictions (set in the provider's home market), plus violating deals that differ from the control in exactly one fact: 18 controls and 29 violating deals. Restrictions were treated as correct (`trust_unvalidated`), since none is human-validated yet. The LLM judge answered each deal three times.

| | Solver | SQL pass | LLM judge (3 answers per deal) |
|---|---|---|---|
| Violating deals rejected | 29 of 29 | 29 of 29 flagged | 79 of 87 `ineligible`, 5 `inconclusive`, 3 `eligible` |
| Control deals accepted | 18 of 18 | 0 of 18 flagged | 51 of 54 `eligible`, 3 `inconclusive` |
| Pivotal condition names the changed fact | 29 of 29 | n/a | n/a |
| Same answer all three times | deterministic | deterministic | 46 of 47 deals |

**What it shows.** The solver and the SQL pass agree with each other and are exact on this set, and the solver's "what would change the verdict" statement named the one fact that was changed in every case. That is the counterfactual faithfulness check: undo the named fact and the verdict flips. The LLM judge is good but not exact: it let through one violating deal on all three tries (a lender recorded as motorcycle-finance-only, offered a different sector) and hedged on a tenor cap. In the first version of this test the controls sat in a foreign country and the judge rejected 21 of 54 on geography alone; that is a legitimate reading of the record, and a reminder that the judge applies its own unstated rules.

## Test 3 — consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs (XSolar, BasiGo, Oyika), first two slots each. Rerun: the same parsed deal run twice. Paraphrase: the brief reworded twice by Claude Sonnet 5.5 with the same facts, then re-read by the intake.

| | `full` | `llm_judge` |
|---|---|---|
| Rerun: top-10 overlap | 1.00 | 0.85 |
| Rerun: same verdict per provider | 100% | 95.8% |
| Paraphrase: top-10 overlap | 0.86 | 0.79 |
| Paraphrase: same verdict per provider | 100% | 92.6% |

The intake extracted the same slots from all nine wordings, and 97% of the same facts. All of the pipeline's variation under paraphrase comes from that remaining 3% (one BasiGo fact), because everything after the intake is deterministic.

## Test 4 — data-room case studies with blind grading

**Question.** On real briefs, are the providers each system puts in its top 10 plausible?

**Method.** Seven data rooms were condensed into briefs by a subagent (AETP, BasiGo, C&I Solar Fund, Gridless, Oyika, SolShare, XSolar; an eighth held only an NDA). The intake read each brief once and all six systems got the same parsed deal: 11 slots in total. Every system's top 10 per slot was pooled (171 provider-slot pairs) and graded 0 to 3 by Claude Sonnet 5.5, which did not know which system proposed which provider.

| System | Mean grade (0 to 3) | Graded 2 or 3 in top 10 | nDCG@10 | Graded 3 (of 110) |
|---|---|---|---|---|
| `llm_judge` | **2.06** | **82%** | **0.86** | 27 |
| `full` | 1.94 | 75% | 0.73 | 20 |
| `abl_no_missing_policy` | 1.95 | 75% | 0.74 | 21 |
| `rules_only` | 1.86 | 71% | 0.70 | 21 |

**Funders named in the data rooms.** 57 names were collected from the data rooms and the AssetCo workbook; only 16 of those rows, covering 14 distinct provider-and-data-room pairs, resolve to a provider in the database (most of the rest are venture investors and foreign funders outside GAIA's scope). Of those 14, `full` ranked 8 in its top 20 and 10 in its top 50. This is a coverage finding more than a ranking one.

**What it shows.** The LLM judge produces the most plausible top 10 by a model grader's standard. `full` is ahead of `rules_only` by a small margin. Eleven slots is a small sample and the grader shares a model family with the judge.

## Test 5 — grounding of written rationales

**Question.** Is every claim in a rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot from Test 4 (88 per system). Claude Sonnet 5.5 split each rationale into claims and checked each against the evidence: the solver trace for `full`, the provider's whole mandate record for `llm_judge`.

| | `full` | `llm_judge` |
|---|---|---|
| Claims supported | 584 of 611 (95.6%) | 588 of 637 (92.3%) |
| Rationales with every claim supported | 65 of 88 | 45 of 88 |
| Claims the evidence contradicts | 1 | 0 |

A first run truncated the evidence shown to the grader, which unfairly lowered the judge's score to 79%; the table is the corrected run. Many of `full`'s "unsupported" claims are summary phrases such as "eligible, with strong evidence", not invented facts.

## What these results do and do not show

**Supported by the evidence here:**

- The SQL pass keeps recall: no true investor was eliminated in 329 held-out deals.
- Treating missing information as an assumption is necessary: without it a third of true investors are rejected.
- The solver is exact and stable on restrictions, and its pivotal conditions are faithful (29 of 29).
- The pipeline is deterministic after the intake, and about 75 times faster per deal than judging 20 providers with an LLM.
- Its written rationales are somewhat better grounded than the LLM judge's.

**Not supported, or against the pipeline:**

- The pipeline does not rank the top 5 or 10 better than the simpler alternatives. `rules_only` and a deal-count lookup beat it at the top on held-out deals, and the LLM judge beats it on blind-graded plausibility.
- The LLM judge handles restrictions well (91% of violating answers rejected), so the solver's margin there is exactness and repeatability, not a large accuracy gap.
- No restriction is human-validated, so no real deal has produced an `ineligible` verdict.

**A fair reading.** The formal parts earn their place on guarantees (recall, exact restriction handling, faithful and repeatable verdicts, speed), not on ranking quality. The ranking function is the weak part, and the natural design is a hybrid: the SQL pass and solver decide who is in and why, and an LLM or a tuned ranker orders the top.

## Limits of this evaluation

- **Held-out deals are silver labels.** One known investor per deal; other good candidates count as misses. 296 of the 329 come from GAIA dossiers and 33 from DFI disclosures.
- **Possible leakage.** Clauses the LLM extracted from dossier and research text were not rebuilt, and that text may mention held-out deals.
- **Model graders.** Tests 4 and 5 rely on Claude Sonnet 5.5's judgement, with no human check yet. The grader saw the first 7,000 characters of each mandate record in Test 4 (the same for every system).
- **Small samples.** 24 deals for `llm_judge` in Test 1, 11 slots in Test 4, 3 briefs in Test 3.
- **Restrictions assumed correct** in Test 2.
- **No human preference test** has been run.

## Reproducing

```bash
docker exec gaia224v-db psql -U gaia -d postgres -c "create database gaia224v_eval template template0"
docker exec gaia224v-db sh -c "pg_dump -U gaia -d gaia224v | psql -q -U gaia -d gaia224v_eval"
.venv/bin/python eval/prepare_heldout.py
.venv/bin/python eval/heldout.py
.venv/bin/python eval/heldout.py --llm-judge 24
.venv/bin/python eval/report_heldout.py
.venv/bin/python eval/restrictions.py
.venv/bin/python eval/casestudy.py
.venv/bin/python eval/consistency.py
```

The last three and the `--llm-judge` run call the Anthropic API. This pass used about 7 million input tokens on Claude Opus 5.5 (the judge baseline, about 1,900 calls including two runs that had to be repeated) and about 2.5 million on Claude Sonnet 5.5 (graders). `casestudy.py` and `consistency.py` need the briefs in `data/private/eval_datarooms/`, which are not in the repository.

| File in `eval/results/` | Contents |
|---|---|
| `heldout_deals.csv`, `heldout_ranks.csv`, `heldout_summary.csv` | Test 1: the deals, the rank of the true investor per system, the summary table |
| `restriction_results.csv` | Test 2: every control and violating deal with each system's answer and the judge's rationales |
| `consistency.csv` | Test 3 |
| `casestudy_metrics.csv`, `casestudy_grades.csv` | Test 4: per-slot metrics and every graded provider with the grader's reason |
| `grounding.csv` | Test 5: every rationale with its claim counts |

## Engineering problems found while running this

- Z3 crashed the process when called from several threads; `capstack/verdict.py` now takes a lock around each solve.
- The local Postgres container crashed three times under load (a backend exiting with code 2, cause not found). Turning off JIT and parallel query for both databases and adding retries got the runs through.
- Two missing indexes made clause deletion and verdict writes very slow; both are now in `db/schema.sql`.
