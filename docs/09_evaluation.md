# 09 — Evaluation (two runs, 2026-11-12 and 2026-11-13)

Five tests, none of which needs an expert-curated shortlist, run twice: once on the database as first built (**first run**, files in `eval/results_v1_before_enrichment/`) and once after web enrichment added 670 clauses for 127 institutions (**second run**, files in `eval/results/`). The second run is the main result. Every number here is recomputed from those CSV files; `eval/charts.py` draws the figures from the same files. Read "What these results do and do not show" before quoting any of it.

## What changed between the runs

- **Web enrichment** (`scripts/enrich_web.py`): 162 institutions researched, development finance institutions, development banks and guarantors first; 1,110 findings, 1,040 with the quote found mechanically in the page text (985 in the text the search tools returned, 55 in a page the script fetched itself), 70 dropped; 670 clauses kept for 127 institutions. Current clauses went from 30,383 to 30,864. Restrictions (`only` / `excludes`, observed) went from 48 to 154, and those on fields the solver can check from 19 to 60. None is human-validated. Cost: about USD 46 at list prices (Claude Sonnet 5.5 with web search).
- **Ranking**: an optional bonus for past deals, tuned on half of the held-out deals and tested once on the other half (Test 1b). It is the default since the second run.
- **Fixes** found by the richer data: the SQL pass treated several range limits on one field as all binding while the solver read them as alternatives; they now agree, and the verdict lists "several limits recorded" as an assumption. Z3 calls take a lock. Validations persist across rebuilds.
- **Not re-run**: the LLM-judge baseline on held-out deals (cost). Its only numbers are from the first run, on 24 deals.

![Held-out recall before and after enrichment](img/chart_enrichment.png)

## Systems compared

| Name | What it is |
|---|---|
| `full` | The pipeline: SQL shortlist, Z3 MaxSMT verdict for the top 300, ranking by verdict then unproven fit (then the deal-count bonus, where stated). |
| `rules_only` | The SQL shortlist ranking only. No solver. |
| `llm_judge` | Claude Opus 5.5 judges the top 20 of the SQL shortlist from each provider's mandate record and re-orders them. |
| `abl_no_missing_policy` | `full`, but a deal field with no observed evidence makes the provider ineligible. |
| `abl_no_shortlist` | `full`, but the solver runs on every provider, not the top 300. |
| `abl_trust_unvalidated` | `full`, but restrictions no person has validated can eliminate. |
| `popularity_overall`, `popularity_country` | Two lookups with no mandate knowledge: most recorded deals overall; most recorded deals in the deal's country (ties broken by the deal's instrument). A sanity floor. |

**Which ranking each test used.** In Test 1 the rows `full` and `abl_*` were run before the deal-count bonus existed (bonus 0); the bonus variants are the rows `full_dealcount_<weight>`. Tests 3, 4 and 5 of the second run used the bonus at 1.6. Test 2 is about verdicts, which the bonus does not affect.

## Test 1 — held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did the deal?

**Method.** 329 disclosed deals from 184 investors were removed from a copy of the database (`gaia224v_eval`), at most 3 per investor so one prolific DFI cannot dominate. Every clause derived from deal history was rebuilt without them (deal-history clauses: 598 in the main database, 222 in the evaluation copy). Each deal was run as a structured deal with one slot; sector was left unstated because the deal records carry no usable sector. The same 329 deals were used in both runs.

**Results, second run, all 329 deals** (share of deals whose true investor is in the top k; no deal-count bonus):

| System | top 5 | top 10 | top 20 | top 50 | top 100 | MRR |
|---|---|---|---|---|---|---|
| `popularity_overall` | 4.6% | 9.1% | 17.0% | 32.2% | 37.7% | 0.038 |
| `popularity_country` | **16.1%** | **22.2%** | **26.4%** | 28.6% | 28.6% | **0.088** |
| `rules_only` | 8.5% | 15.8% | 26.7% | 45.6% | 54.7% | 0.068 |
| `full` | 7.9% | 13.1% | 26.1% | **52.0%** | **70.8%** | 0.063 |
| `abl_no_missing_policy` | 7.9% | 12.2% | 23.4% | 51.7% | 69.9% | 0.064 |
| `abl_no_shortlist` | 7.9% | 13.1% | 25.8% | 51.7% | 69.3% | 0.063 |
| `abl_trust_unvalidated` | 7.9% | 13.1% | 26.1% | 52.0% | 70.8% | 0.063 |

![Recall at k on held-out deals](img/chart_recall_heldout.png)

**The 24-deal subset where `llm_judge` ran (first run only):**

| System | top 5 | top 10 | top 20 | top 50 | Mean seconds per deal (as logged) |
|---|---|---|---|---|---|
| `rules_only` | 4.2% | 12.5% | 29.2% | 41.7% | 1.6 |
| `llm_judge` | **16.7%** | **20.8%** | 29.2% | 29.2% | 75.3 |
| `full` | 4.2% | 8.3% | **33.3%** | **54.2%** | 9.6 |

The first run's logged times for `full` include waits after database crashes (each retry sleeps 45 s), so they overstate it; in the second run `full` averaged 0.7 s per deal and `rules_only` 1.2 s (`mean_seconds` in `heldout_summary.csv`), excluding the intake.

**By how often the investor appears in the deal data** (second run, top 10 / top 50):

| Investor group | Deals | `popularity_country` | `rules_only` | `full` |
|---|---|---|---|---|
| Frequent (10 or more deals) | 30 | 86.7% / 90.0% | 70.0% / 100% | 86.7% / 96.7% |
| Occasional (4 to 9) | 81 | 51.9% / 67.9% | 28.4% / 77.8% | 9.9% / 76.5% |
| Rare (1 to 3) | 218 | 2.3% / 5.5% | 3.7% / 26.1% | 4.1% / 36.7% |

Investors with 1 to 3 deals have no deal left in the evaluation copy once their deals are held out, so for them the system works from mandate text, tags and category defaults alone.

**What it shows.**

- **Recall of the SQL pass.** The true investor was never eliminated (329 of 329 kept, both runs); its median rank in the 4,667-provider shortlist was 64 (56 in the first run).
- **The solver stage improves depth, not the very top.** `full` beats `rules_only` from the top 50 down (52% against 46% in the top 50, 71% against 55% in the top 100) and is slightly behind in the top 5 to 20.
- **A deal-count lookup wins the top 5 and 10** but stops at 29%: it cannot find an investor with no other deal in that country. For rare investors, two thirds of the test, `full` finds 37% in the top 50 against 6% for the lookup.
- **The missing-data policy matters.** With it switched off, 82 of the 265 true investors the solver judged came out `ineligible` (86 of 266 in the first run). With it on, none did. See Test 1c.
- **The top-300 cut costs little.** Running the solver on all providers changes recall at 100 by under 2 points; it raises recall at 300 from 80.5% to 83.3% because more providers get a verdict.
- **`abl_trust_unvalidated` is identical to `full`**: the 60 checkable restrictions almost never touch these deals. Test 2 covers that case directly.
- **`llm_judge` is better in the top 5 on its subset** (4 of 24 deals against 1 of 24), cannot recover anything below rank 20, and is much slower. Twenty-four deals is too few to call the top-5 gap a result.

### Test 1a — before and after enrichment: held-out recall got worse

Comparing the two `heldout_summary.csv` files (same 329 deals, no deal-count bonus in either):

| | top 5 | top 10 | top 20 | top 50 | top 100 | top 300 |
|---|---|---|---|---|---|---|
| `full`, first run | 8.2% | 14.9% | 30.7% | 55.9% | 71.1% | 80.9% |
| `full`, second run | 7.9% | 13.1% | 26.1% | 52.0% | 70.8% | 80.5% |
| `rules_only`, first run | 9.7% | 18.2% | 29.2% | 47.7% | 55.6% | 80.9% |
| `rules_only`, second run | 8.5% | 15.8% | 26.7% | 45.6% | 54.7% | 80.5% |

Every cut-off got worse for both systems. The cause is visible when the deals are split by whether the true investor was one of the 127 enriched institutions:

| `full`, true investor | Deals | Median rank, first run | Median rank, second run | Rank improved | Rank worsened |
|---|---|---|---|---|---|
| enriched | 73 | 14 | 11 | 25 | 24 |
| not enriched | 256 | 54 | 67 | 2 | 198 |

(Ranks beyond the solver's top 300 counted as 999 for the median.) Enrichment gave the large DFIs, development banks and guarantors more and stronger evidence, so they now outrank the local banks and funds that make up most of the dossier deals. This is the "uneven evidence" problem in the design, made worse by enriching only the head of the list. It is a property of the ranking (fewer unproven fields ranks higher), not of the verdict. The fix is to enrich evenly, or to rank by something that does not reward documentation volume as such.

### Test 1b — the deal-count bonus

**Question.** The first run found that `full` treats one recorded deal in the country and eight as the same evidence, which hurts the occasional investors. Does a bonus for past deals help, and does it survive a held-out test?

**Method.** Rank score = unproven-fit burden − w × log2(1 + the provider's recorded deals in the deal's country with a compatible instrument). The 329 deals were split into fixed halves by a hash of the row id (161 dev, 168 test). Weights 0.05 to 3.2 were tried on the dev half only. Recall on dev rises to w = 1.6 and stays flat at 3.2 for top 10, 20, 50 and 100 (3.2 is one deal better at top 5); 1.6 was then run once on the untouched test half and made the default (`DEAL_COUNT_W` in `capstack/verdict.py`). `eval/results/heldout_dealcount.csv` holds the summary rows; the per-weight dev numbers below are recomputed from `heldout_ranks.csv`.

| Dev half (n = 161) | w = 0 | 0.05 | 0.1 | 0.2 | 0.4 | 0.8 | 1.6 | 3.2 |
|---|---|---|---|---|---|---|---|---|
| top 5 | 6.2% | 6.2% | 6.2% | 8.7% | 8.1% | 9.3% | 11.2% | 11.8% |
| top 10 | 12.4% | 13.7% | 13.7% | 14.9% | 19.3% | 19.9% | 23.6% | 23.6% |
| top 20 | 27.3% | 29.8% | 29.8% | 31.1% | 32.3% | 33.5% | 32.3% | 32.3% |
| top 50 | 53.4% | 54.7% | 54.7% | 54.7% | 54.7% | 55.9% | 56.5% | 56.5% |

| Test half (n = 168) | top 5 | top 10 | top 20 | top 50 | top 100 | MRR |
|---|---|---|---|---|---|---|
| `popularity_country` | **14.9%** | 21.4% | 25.6% | 27.4% | 27.4% | **0.091** |
| `rules_only` | 9.5% | 16.7% | 25.6% | 43.5% | 53.6% | 0.069 |
| `full`, no bonus | 9.5% | 13.7% | 25.0% | **50.6%** | **72.0%** | 0.074 |
| `full`, bonus 1.6 | 13.7% | **22.0%** | **26.8%** | 48.8% | **72.0%** | 0.081 |

![Deal-count bonus on dev and test](img/chart_dealcount.png)

**What it shows.** On the test half the bonus raises top-10 recall from 13.7% to 22.0%, level with the country lookup (21.4%), and top-5 from 9.5% to 13.7%, still a point behind the lookup. It costs 1.8 points at top 50 (3 deals) and nothing at top 100. Over all 329 deals the gain comes from the occasional investors (top 10: 9.9% → 44.4%); for rare investors top 5 fell from 1.8% to 0.9% (4 deals to 2), because they have no deals left to earn the bonus.

**Caveat.** The bonus is a prior toward incumbents: it ranks providers that have already done deals in the country above ones that might but have not. That is what the held-out test rewards, since its labels are past deals, but it works against finding new money. An analyst can set "Past deals (bonus)" to 0 in the web page's ranking-weights panel, which re-ranks without re-running the search.

### Test 1c — missing data as an assumption

![Missing-data ablation](img/chart_missing_policy.png)

Among true investors that reached the solver (the top 300), the share judged `ineligible`: `full` 0 of 265; `abl_no_missing_policy` 82 of 265 (31%). The first run gave 0 of 266 and 86 of 266. Treating "no evidence" as "does not fit" would have thrown out nearly a third of the investors who actually did these deals.

## Test 2 — restriction stress test

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each restriction the solver can check: a control deal that respects all of that provider's restrictions (in the provider's home market where it has one), plus violating deals that differ from the control in exactly one fact. Restrictions were treated as correct (`trust_unvalidated`), since none is human-validated. The LLM judge answered each deal three times. Second run: 60 checkable restrictions at 39 providers; 42 tested (at 34 providers) with 42 control and 65 violating deals; 17 at 5 providers left out because a provider with several different limits on one field has them read as alternatives (for example different products), so no single one can be violated in isolation; one was an exact duplicate. First run: 18 restrictions, 18 controls, 29 violating deals.

| Second run | Solver | SQL pass | LLM judge (3 answers per deal) |
|---|---|---|---|
| Violating deals rejected | 65 of 65 | 65 of 65 flagged | 177 of 195 `ineligible`, 8 `inconclusive`, 10 `eligible` |
| Control deals accepted | 42 of 42 | 0 of 42 flagged | 123 of 126 `eligible`, 3 `inconclusive` |
| Pivotal condition names the changed fact | 65 of 65 | n/a | n/a |
| Same answer all three times | deterministic | deterministic | 103 of 107 deals |

| First run | Solver | SQL pass | LLM judge |
|---|---|---|---|
| Violating deals rejected | 29 of 29 | 29 of 29 | 79 of 87 `ineligible`, 5 `inconclusive`, 3 `eligible` |
| Control deals accepted | 18 of 18 | 0 of 18 flagged | 51 of 54 `eligible`, 3 `inconclusive` |
| Pivotal condition names the changed fact | 29 of 29 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

**What it shows.** The solver and the SQL pass agree with each other and are exact, and the solver's "what would change the verdict" statement named the one changed fact every time. That is the counterfactual faithfulness check: undo the named fact and the verdict flips. The judge rejected 90.8% of violating answers (first run 90.8% too). Its misses are instructive rather than random:

- **Permata Finance Indonesia**, recorded as "only motorcycle finance (any drivetrain)", offered an electric two-wheeler deal: the judge said `eligible` all three times, arguing electric two-wheelers fall within motorcycle finance. On the words of the clause the judge is arguably right and the vocabulary mapping wrong. Both runs.
- **LandBank of the Philippines**, "US$50,000 up to a maximum of US$2 million per eligible borrower", offered USD 2.5M: `eligible` three times, arguing the cap governs one on-lending programme. Again a defensible reading.
- **MIGA**, "up to $250 million per project, and if necessary more can be arranged through syndication": the judge split between answers, citing the syndication clause.
- The one control the judge did not accept was **CGIF** (ASEAN+3 only) on a Thai senior-debt deal: `inconclusive` three times, because CGIF's limits are recorded for its guarantee product.

So the solver's margin is exactness and repeatability, and the judge's misses are mostly cases where it reads context that a typed clause has lost. These restrictions are unvalidated web and document extractions; the test assumes they are right.

## Test 3 — consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs (XSolar, BasiGo, Oyika), first two slots each. Rerun: the same parsed deal run twice. Paraphrase: the brief reworded twice by Claude Sonnet 5.5 with the same facts, then re-read by the intake (three pairwise comparisons per brief).

| Second run (first run in brackets) | `full` | `llm_judge` |
|---|---|---|
| Rerun: top-10 overlap (Jaccard) | 1.00 (1.00) | 0.80 (0.85) |
| Rerun: same verdict per provider | 100% (100%) | 95.0% (95.8%) |
| Paraphrase: top-10 overlap | 0.82 (0.86) | 0.77 (0.79) |
| Paraphrase: same verdict per provider | 99.96% (100%) | 93.1% (92.6%) |
| Paraphrase: deal facts the same (Jaccard) | 0.89 (0.97) | same intake |

![Consistency](img/chart_consistency.png)

Everything after the intake is deterministic, so all of the pipeline's variation under paraphrase comes from the intake. In the second run the intake was less stable on BasiGo: one of its three wordings yielded two slots and the other two yielded one, and the fact overlap fell to 0.55 to 0.75. This is LLM variance in reading the brief, not an effect of enrichment.

## Test 4 — data-room case studies with blind grading

**Question.** On real briefs, are the providers each system puts in its top 10 plausible?

**Method.** Seven data rooms condensed into briefs (AETP, BasiGo, C&I Solar Fund, Gridless, Oyika, SolShare, XSolar; 11 slots in total). The intake read each brief once and all six systems got the same parsed deal. Every system's top 10 per slot was pooled (192 provider-slot pairs in the second run, 171 in the first) and graded 0 to 3 by Claude Sonnet 5.5, which did not know which system proposed which provider. Each run graded its own pool, so the two runs are not on an identical item set.

| System, second run | Mean grade (0 to 3) | Graded 2 or 3 in top 10 | nDCG@10 | Graded 3 (of 110) |
|---|---|---|---|---|
| `llm_judge` | **2.05** | **81%** | **0.79** | **27** |
| `abl_no_missing_policy` | 1.91 | 75% | 0.69 | 22 |
| `full` | 1.87 | 75% | 0.67 | 19 |
| `rules_only` | 1.83 | 70% | 0.66 | 17 |

First run, same columns: `llm_judge` 2.06 / 82% / 0.86 / 27; `abl_no_missing_policy` 1.95 / 75% / 0.74 / 21; `full` 1.94 / 75% / 0.73 / 20; `rules_only` 1.86 / 71% / 0.70 / 21.

![Case-study grades](img/chart_casestudy.png)

**Grader stability.** 95 provider-slot pairs were graded in both runs; the grader gave the same grade to 77 (81%) and was within one point on 93 (98%).

**Funders named in the data rooms.** 57 names were collected from the data rooms and the AssetCo workbook; 16 of those rows, 14 distinct provider-and-data-room pairs, resolve to a provider in the database (most of the rest are venture investors and foreign funders outside GAIA's scope). Of the 14, `full` ranked 4 in its top 10, 6 in its top 20 and 9 in its top 50 (best rank over the data room's slots); `rules_only` 3 / 4 / 8; `llm_judge`, which only orders 20, 4 in its top 10. The file `data/private/eval_datarooms/casestudy_known.csv` holds only the second run, so there is no before/after comparison. This is a coverage finding more than a ranking one.

**What it shows.** The LLM judge produces the most plausible top 10 by a model grader's standard, in both runs. `full` is slightly ahead of `rules_only`. nDCG fell for every system between runs (for `full` 0.73 to 0.67); with a different pooled set, 11 slots and a grader that agrees with itself 81% of the time, that drop is within noise but is not an improvement. The grader shares a model family with the judge.

## Test 5 — grounding of written rationales

**Question.** Is every claim in a rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot from Test 4 (88 per system). Claude Sonnet 5.5 split each rationale into claims and checked each against the evidence: the solver trace for `full`, the provider's whole mandate record for `llm_judge`.

| | `full`, second run | `llm_judge`, second run | `full`, first run | `llm_judge`, first run |
|---|---|---|---|---|
| Claims supported | 600 of 622 (96.5%) | 598 of 643 (93.0%) | 584 of 611 (95.6%) | 588 of 637 (92.3%) |
| Rationales with every claim supported | 66 of 88 | 51 of 88 | 65 of 88 | 45 of 88 |
| Claims the evidence contradicts | 0 | 2 | 1 | 0 |

![Grounding](img/chart_grounding.png)

The first run's first grading truncated the evidence shown to the grader, which unfairly lowered the judge; `eval/results_v1_before_enrichment/grounding.csv` is the corrected re-grade. Many of `full`'s "unsupported" claims are summary phrases such as "eligible, with strong evidence", not invented facts.

## What these results do and do not show

**Supported by the evidence here:**

- The SQL pass keeps recall: no true investor was eliminated in 329 held-out deals, in either run.
- Treating missing information as an assumption is necessary: without it about 31% of the true investors the solver judged are rejected.
- The solver is exact and stable on restrictions (65 of 65 rejected, 42 of 42 controls accepted), and its pivotal conditions are faithful (65 of 65).
- The pipeline is deterministic after the intake and runs in under a second per slot without LLM calls, against about 75 seconds for judging 20 providers with an LLM.
- Its written rationales are somewhat better grounded than the LLM judge's (96.5% against 93.0% of claims).
- A deal-count bonus, chosen on dev and tested once, raises top-10 recall from 13.7% to 22.0% on the test half.

**Not supported, or against the pipeline:**

- The pipeline does not rank the top 5 better than a country deal-count lookup, even with the bonus, and the LLM judge beats it on blind-graded plausibility in both runs.
- Web enrichment made held-out recall worse at every cut-off, because it deepened the evidence gap between enriched and non-enriched providers.
- The LLM judge handles restrictions well (91% of violating answers rejected), and several of its "misses" are defensible readings of the source. The solver's margin is exactness and repeatability, not a large accuracy gap.
- No restriction is human-validated, so no real deal has produced an `ineligible` verdict.

**A fair reading.** The formal parts earn their place on guarantees (recall, exact restriction handling, faithful and repeatable verdicts, missing data, speed), not on ranking quality. Ranking is the weak part, and it is sensitive to how evenly the database is documented. The natural design is a hybrid: the SQL pass and solver decide who is in and why, and an LLM or a learned ranker orders the top.

## Limits of this evaluation

- **Held-out deals are silver labels.** One known investor per deal; other good candidates count as misses. 296 of the 329 come from GAIA dossiers and 33 from DFI disclosures, and the systems do far better on the DFI deals (`full` top 10: 81.8% against 5.4%).
- **Possible leakage.** Clauses the LLM extracted from dossier and research text, and the web clauses, were not rebuilt; that text may mention held-out deals.
- **The bonus was tuned on half of this set.** Only the test-half numbers in Test 1b are clean; the `full_dealcount_1.6` row over all 329 deals mixes in the dev half.
- **Model graders.** Tests 4 and 5 rely on Claude Sonnet 5.5's judgement, with no human check. The grader saw the first 7,000 characters of each mandate record in Test 4 (the same for every system).
- **Small samples.** 24 deals for `llm_judge` in Test 1 (first run only), 11 slots in Test 4, 3 briefs in Test 3.
- **Restrictions assumed correct** in Test 2; several are visibly over-broad (a one-year tenor from a trade-finance product, a minimum ticket from a single country office's page).
- **No human preference test** has been run.

## Reproducing

```bash
docker exec gaia224v-db psql -U gaia -d postgres -c "create database gaia224v_eval template template0"
docker exec gaia224v-db sh -c "pg_dump -U gaia -d gaia224v | psql -q -U gaia -d gaia224v_eval"
.venv/bin/python eval/prepare_heldout.py
.venv/bin/python eval/heldout.py
.venv/bin/python eval/heldout.py --split dev --systems full_dealcount_0.05,full_dealcount_0.1,full_dealcount_0.2,full_dealcount_0.4,full_dealcount_0.8,full_dealcount_1.6,full_dealcount_3.2
.venv/bin/python eval/heldout.py --split test --systems full_dealcount_1.6
.venv/bin/python eval/heldout.py --llm-judge 24
.venv/bin/python eval/report_heldout.py
.venv/bin/python eval/restrictions.py
.venv/bin/python eval/casestudy.py
.venv/bin/python eval/consistency.py
.venv/bin/python eval/charts.py
```

The `--llm-judge` run and the last three test scripts call the Anthropic API; `heldout.py` without `--llm-judge`, `report_heldout.py` and `charts.py` do not. `casestudy.py` and `consistency.py` need the briefs in `data/private/eval_datarooms/`, which are not in the repository.

**Token use** (from the `*_usage.json` files; judge, intake and explanation on Claude Opus 5.5, graders and paraphrases on Claude Sonnet 5.5):

| | Opus 5.5 input / output | Sonnet 5.5 input / output | Calls |
|---|---|---|---|
| Second run (Tests 2 to 5) | 4.31M / 0.26M | 1.45M / 0.11M | 1,351 |
| First run (Tests 1 to 5, incl. the grounding re-grade) | 5.35M / 0.32M | 1.76M / 0.18M | 1,786 |

The first run's logged usage leaves out runs that were repeated after crashes; the earlier version of this file estimated about 7 million Opus and 2.5 million Sonnet input tokens including those. The web enrichment cost about USD 46 at list prices; the bulk LLM mandate extraction about USD 12.

| File in `eval/results/` | Contents |
|---|---|
| `heldout_deals.csv`, `heldout_ranks.csv`, `heldout_summary.csv` | Test 1: the deals, the rank of the true investor per system, the summary table |
| `heldout_dealcount.csv` | Test 1b: dev and test summary for the bonus at 1.6 against its baselines |
| `restriction_results.csv` | Test 2: every control and violating deal with each system's answer and the judge's rationales |
| `consistency.csv` | Test 3 |
| `casestudy_metrics.csv`, `casestudy_grades.csv` | Test 4: per-slot metrics and every graded provider with the grader's reason |
| `grounding.csv` | Test 5: every rationale with its claim counts |
| `*_usage.json` | Tokens per test |

`eval/results_v1_before_enrichment/` has the same files for the first run (plus `heldout_llm_judge_usage.txt` and `grounding_usage.json`).

## Engineering problems found while running this

- Z3 crashed the process when called from several threads; `capstack/verdict.py` now takes a lock around each solve.
- The local Postgres container crashed several times under load (a backend exiting with code 2, cause not found). Turning off JIT and parallel query for both databases and adding retries got the runs through. Still unexplained.
- Two missing indexes made clause deletion and verdict writes very slow; both are now in `db/schema.sql`.
- With several range limits on one field, the SQL pass and the solver disagreed (all binding against alternatives); they now both read them as alternatives.
