# 09 — Evaluation

Five tests, none of which needs an expert-curated shortlist. Every number here is recomputed from the files in `eval/results/`; `eval/charts.py` draws the figures from the same files. Read "What these results do and do not show" before quoting any of it.

**State of the database.** 4,667 capital providers; 3,918 recorded deals from 68 investors (319 dossier deals with corrected direction, and 3,599 DFI disclosures in the Hyfin markets and the rest of South, South-East and East Asia); 31,735 current clauses, of which 1,804 come from web research (677 institutions researched, clauses kept for 448). No clause is validated by a person; 21 restrictions are quarantined after an audit (Test 2).

**Which tests ran on it.** Test 1 for every system that needs no model was re-run on this database. The LLM baselines in Test 1 and Tests 2 to 5 ran on the database before the East African and other Asian DFI deals, the restriction audit and the last web-research pass (1,252 deals, 31,402 clauses). Re-running them costs model calls; the Test 1 rows show how much the pipeline itself moved.

**Two results are still open.** The blind grading of the case studies (Test 4), of the written rationales (Test 5) and of the held-out top-10 lists is done by a GPT model so that Claude does not grade Claude. The tasks are exported (`data/private/grading/`, 1,635 tasks) but not yet graded; see `docs/CODEX_GRADING.md`. Those sections say what was run and leave the grades out.

## Systems compared

| Name | What it is |
|---|---|
| `full` | The pipeline: SQL shortlist, Z3 MaxSMT verdict for the top 300, ranking by verdict, then unproven fit, with the deal-count bonus at its default weight 1.6. |
| `full_dealcount_<w>` | `full` with the deal-count bonus at weight w. 0.05 is close to no bonus. |
| `rules_only` | The SQL shortlist ranking only. No solver. |
| `abl_no_missing_policy` | `full`, but a deal field with no observed evidence makes the provider ineligible. |
| `abl_no_shortlist` | `full`, but the solver runs on every provider, not the top 300. |
| `abl_trust_unvalidated` | `full`, but restrictions no person has validated can eliminate. |
| `popularity_overall`, `popularity_country` | Two lookups with no mandate knowledge: most recorded deals overall; most recorded deals in the deal's country (ties broken by the deal's instrument). A sanity floor. |
| `llm_judge` | An LLM judges the top 20 of the SQL shortlist from each provider's mandate record, one call per provider, and re-orders them. |
| `rag` | Retrieval-augmented generation: provider descriptions and mandate text are embedded (sentence-transformers), the 50 nearest to the deal description are retrieved, and an LLM re-ranks them and returns 20. |
| `llm_web` | An LLM with web search and no database: it names up to 25 institutions, which are then matched to provider records by name. |
| `agent` | An LLM agent with read-only SQL on the database (at most 12 queries) and web search (at most 5): it returns up to 25 providers. |

### How the LLM baselines were run

The API key had no credit, so every LLM call of the evaluation was run through an offline harness (`eval/offline.py`): each model call is written to a file as a task with its exact system prompt, input and answer schema; a Claude Code subagent answers it under written rules (`data/private/llm_tasks/WORKER.md`); the harness validates the answer against the schema and finishes the stage exactly as it would with an API answer. What this changes:

- **The model** is the Claude model behind Claude Code subagents, not a pinned API model, and there are no token counts or dollar costs.
- **Batches.** Tasks without tools were answered in batches of 3 to 26 per worker, with an instruction to answer each on its own. A worker therefore saw other tasks of the same batch. For the consistency test each run of a deal went to a different worker, so repeats were judged independently; the six reworded briefs of two deals were read by one worker, which makes the intake part of that test uninformative (Test 3).
- **Tools.** Web tasks allowed 5 searches and 3 page fetches; agent tasks reached the database only through `eval/sql_ro.py`, which logs each query, enforces the 12-query budget and blocks the tables that hold dossier text and earlier results. Most web evidence is search-result summaries, not page text.
- **Sample sizes**, set by worker cost: `rag` on the first 30 held-out test deals, `llm_judge` on the first 20, `llm_web` and `agent` on the first 15; the stress-test judge gave one answer per deal instead of three; the case studies and the consistency test ran in full.

## Test 1 — held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did the deal?

**Method.** 161 disclosed deals from 64 investors were removed from a copy of the database (`gaia224v_eval`), at most 5 per investor so one prolific DFI cannot dominate; 111 come from GAIA dossiers and 50 from DFI disclosures. The test set is frozen in `eval/results/heldout_deals.csv`, so adding deals to the database does not change it. Every clause derived from deal history was rebuilt without the held-out deals (deal-history clauses: 439 in the main database, 309 in the copy), and 49 clauses whose quote names a held-out counterparty were removed. 44 of the 64 investors have no deal left in the copy. Each deal was run as a structured deal with one slot; sector was left unstated because the deal records carry no usable sector.

**Results, all 161 deals** (share of deals whose true investor is in the top k):

| System | top 5 | top 10 | top 20 | top 50 | top 100 | MRR |
|---|---|---|---|---|---|---|
| `popularity_overall` | 15.5% | 31.1% | 54.0% | 55.9% | 55.9% | 0.108 |
| `popularity_country` | **26.7%** | 36.0% | 40.4% | 40.4% | 40.4% | **0.153** |
| `rules_only` | 23.0% | 32.9% | 50.3% | 65.8% | 74.5% | 0.136 |
| `full`, bonus 0.05 | 23.0% | 38.5% | 56.5% | **70.2%** | 84.5% | 0.147 |
| `full` (bonus 1.6) | **26.7%** | **39.8%** | **58.4%** | **70.2%** | 84.5% | 0.151 |
| `abl_no_missing_policy` | **26.7%** | 36.0% | 50.3% | 68.3% | **85.1%** | 0.144 |
| `abl_no_shortlist` | **26.7%** | **39.8%** | **58.4%** | **70.2%** | **85.1%** | 0.151 |
| `abl_trust_unvalidated` | **26.7%** | **39.8%** | **58.4%** | **70.2%** | 84.5% | 0.151 |

![Recall at k on held-out deals](img/chart_recall_heldout.png)

**The LLM baselines, on the 15 deals all of them answered** (9 DFI disclosures, 6 dossier deals, 10 investors; an easy subset, as the lookup row shows). The LLM rows ran on the earlier database; the others on the current one:

| System | top 5 | top 10 | top 20 | top 50 | Notes |
|---|---|---|---|---|---|
| `popularity_country` | 73.3% | 73.3% | 73.3% | 73.3% | |
| `rules_only` | 46.7% | 60.0% | 80.0% | 86.7% | |
| `full` | 60.0% | **73.3%** | **86.7%** | **93.3%** | |
| `llm_judge` | 53.3% | 66.7% | **86.7%** | 86.7% | re-orders the SQL top 20, so it cannot exceed `rules_only` at 20 |
| `agent` | 53.3% | **73.3%** | 73.3% | 73.3% | 11 of 15 found; in 9 of those the text the agent saw named the true investor together with the deal's counterparty or amount (leak flag) |
| `llm_web` | 13.3% | 26.7% | 33.3% | 33.3% | 52 of the institutions it named have no provider record |
| `rag` | 6.7% | 6.7% | 6.7% | 6.7% | |

On their own larger samples: `llm_judge` on 20 deals 55.0% / 65.0% / 80.0% at top 5 / 10 / 20 (`full` on the same 20: 55.0% / 70.0% / 80.0%); `rag` on 30 deals 6.7% at every cut-off up to 50 (`full`: 53.3% / 70.0% / 80.0% / 86.7%).

**By how often the investor appears in the deal data** (top 10 / top 50):

| Investor group | Deals | `popularity_country` | `rules_only` | `full` |
|---|---|---|---|---|
| Frequent (10 or more deals) | 65 | 81.5% / 87.7% | 56.9% / 98.5% | 76.9% / 95.4% |
| Occasional (4 to 9) | 37 | 8.1% / 16.2% | 27.0% / 54.1% | 29.7% / 62.2% |
| Rare (1 to 3) | 59 | 3.4% / 3.4% | 10.2% / 37.3% | 5.1% / 47.5% |

The groups use each investor's deal count when the test set was drawn. By source, `full` finds 76.0% of the DFI-disclosure deals in the top 10 and 23.4% of the dossier deals (`popularity_country`: 70.0% and 20.7%).

**What it shows.**

- **Recall of the SQL pass.** The true investor was never eliminated (161 of 161 kept); its median rank in the 4,667-provider shortlist was 19, and 150 of 161 were inside the top 300 the solver judges.
- **The solver stage helps at every depth.** `full` beats `rules_only` by 4 to 10 points at every cut-off from 5 to 100.
- **`full` ties the country lookup at the very top and passes it below.** 26.7% each in the top 5, 39.8% against 36.0% in the top 10, and the lookup stops at 40%: it cannot find an investor with no other deal in that country. For the 96 deals of occasional and rare investors, `full` finds 53% in the top 50 against 8% for the lookup.
- **The deal-count bonus is a small effect.** It adds 4 points at top 5, 1 at top 10 and 2 at top 20, and nothing from top 50 down (Test 1b).
- **The missing-data policy matters.** With it switched off, 36 of the 150 true investors the solver judged came out `ineligible`. With it on, none did (Test 1c).
- **The top-300 cut costs almost nothing:** `abl_no_shortlist` is identical up to top 50 and 0.6 points better at top 100.
- **`abl_trust_unvalidated` is identical to `full`**: the checkable restrictions never touch these deals. Test 2 covers that case directly.
- **Of the LLM baselines, only the judge and the agent are competitive, and neither beats `full` on these deals.** The judge is bounded by the shortlist it is given. The agent's hits mostly coincide with the leak flag, so its number is an upper bound. Web search alone finds the well-known DFIs and little else; plain RAG over descriptions fails, because a deal description of three facts is not close in embedding space to the right provider's description.

### Test 1b — the deal-count bonus

Rank score = unproven-fit burden − w × log2(1 + the provider's recorded deals in the deal's country with a compatible instrument). The default weight 1.6 (`DEAL_COUNT_W` in `capstack/verdict.py`) was chosen earlier, on a different held-out sample; it was not re-tuned here, so this is a sensitivity check on all 161 deals.

| Weight | 0.05 | 0.1 | 0.2 | 0.4 | 0.8 | 1.6 | 3.2 |
|---|---|---|---|---|---|---|---|
| top 5 | 23.0% | 23.0% | 23.6% | 23.6% | 23.6% | 26.7% | 26.1% |
| top 10 | 38.5% | 38.5% | 41.0% | 41.6% | 40.4% | 39.8% | 39.8% |
| top 20 | 56.5% | 56.5% | 56.5% | 58.4% | 58.4% | 58.4% | 58.4% |
| top 50 | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% |

![Deal-count bonus](img/chart_dealcount.png)

The bonus re-orders the top 10 and does not change who is in the top 50. On the fixed test half of the deals (96 deals, by a hash of the row id) `full` at 1.6 has 22.9% / 35.4% / 56.2% at top 5 / 10 / 20 against 20.8% / 35.4% / 53.1% at 0.05 and 24.0% / 35.4% / 39.6% for the country lookup.

**Caveat.** The bonus is a prior toward incumbents: it ranks providers that have already done deals in the country above ones that might but have not. That is what a held-out test rewards, since its labels are past deals, but it works against finding new money. An analyst can set "Past deals (bonus)" to 0 in the web page's ranking-weights panel, which re-ranks without re-running the search.

### Test 1c — missing data as an assumption

![Missing-data ablation](img/chart_missing_policy.png)

Among true investors that reached the solver (the top 300), the share judged `ineligible`: `full` 0 of 150; `abl_no_missing_policy` 36 of 150 (24%). Treating "no evidence" as "does not fit" would have thrown out a quarter of the investors who actually did these deals. The share fell from a third when the extra DFI deals gave the DFIs observed evidence on more fields; it is the less documented investors that the policy protects.

## Test 2 — restriction stress test

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each restriction the solver can check: a control deal that respects all of that provider's restrictions (in the provider's home market where it has one), plus violating deals that differ from the control in exactly one fact. Restrictions were treated as correct (`trust_unvalidated`), since none is validated by a person. 58 restrictions at 47 providers were tested, with 58 control and 97 violating deals; 19 restrictions at 6 providers were left out because a provider with several different limits on one field has them read as alternatives (for example different products), so no single one can be violated in isolation. The LLM judge answered each deal once.

| | Solver | SQL pass | LLM judge |
|---|---|---|---|
| Violating deals rejected | 97 of 97 | 97 of 97 flagged | 84 `ineligible`, 13 `inconclusive`, 0 `eligible` |
| Control deals accepted | 58 of 58 | 0 of 58 flagged | 57 `eligible`, 1 `inconclusive` |
| Pivotal condition names the changed fact | 97 of 97 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

**What it shows.** The solver and the SQL pass agree with each other and are exact, and the solver's "what would change the verdict" statement named the one changed fact every time. That is the counterfactual faithfulness check: undo the named fact and the verdict flips. The judge rejected 86.6% of violating deals and never accepted one; it answered `inconclusive` where it read the limit as narrower than the typed clause.

**The audit of the restrictions.** After the test, an independent agent checked 60 checkable restrictions against the institutions' own current documents (`data/curation/restriction_decisions.csv`): 16 right, 21 wrong, 19 partly right, 4 undecided. Most wrong and partly-right ones are one product's or one programme's terms recorded as an institution-wide rule (a tenor cap from a single loan product; a ticket range from one lending window; a "never India" from an interview remark, when the fund approved a USD 200 million India facility in 2025). 42 of the 58 tested restrictions were in the audit:

| Audit verdict on the restriction | Tested | Violating deals | Judge `ineligible` | Judge `inconclusive` |
|---|---|---|---|---|
| right | 13 | 15 | 14 | 1 |
| partly right | 11 | 19 | 17 | 2 |
| wrong | 14 | 25 | 19 | 6 |
| undecided | 4 | 6 | 6 | 0 |
| not audited | 16 | 32 | 28 | 4 |

Two things follow. First, the solver's 97 of 97 measures faithfulness to the clauses, not correctness about the world: on the 14 restrictions the audit found wrong, exactness means being exactly wrong, which is why an unvalidated restriction is never allowed to eliminate. Second, the judge's hedging is informative but not a safeguard: 6 of its 13 `inconclusive` answers were on restrictions the audit found wrong (LandBank's ticket range three times, Bangkok Bank, the Agricultural Cooperative Federation of Thailand, the Green Climate Fund), yet it still rejected 19 of the 25 deals that broke a wrong restriction. The one control it did not accept was CGIF (ASEAN+3 only, audited right) on a Thai senior-debt deal, because CGIF's limits are recorded for its guarantee product.

The 21 wrong restrictions are now quarantined and no longer count. The 16 right ones are recorded but not marked validated: that needs a person (`scripts/review_restrictions.py`).

## Test 3 — consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs (XSolar, BasiGo, Oyika), first two slots each (BasiGo has one). Rerun: the same parsed deal run twice. Paraphrase: the brief reworded twice with the same facts, then re-read by the intake (three pairwise comparisons per brief). For the judge, each run of a slot (20 providers) was answered by a different worker.

| | `full` | `llm_judge` |
|---|---|---|
| Rerun: top-10 overlap (Jaccard) | 1.00 | 0.80 |
| Rerun: same verdict per provider | 100% | 89.2% |
| Paraphrase: top-10 overlap | 1.00 | 0.87 |
| Paraphrase: same verdict per provider | 100% | 90.0% |

![Consistency](img/chart_consistency.png)

Everything after the intake is deterministic, so the pipeline's rerun figures are exact by construction. Its paraphrase figures are **not informative in this run**: the three wordings of BasiGo and of Oyika were read by one worker in one batch, which extracted identical facts from all of them (fact overlap 1.00), so the intake's own variance was not measured. The judge's figures are informative: with the same input, one provider in ten gets a different verdict from one run to the next.

## Test 4 — data-room case studies with blind grading

**Question.** On real briefs, are the providers each system puts in its top 10 plausible?

**Method.** Seven data rooms condensed into briefs (AETP, BasiGo, C&I Solar Fund, Gridless, Oyika, SolShare, XSolar; 11 slots in total). The intake read each brief once and all nine systems got the same parsed deal. Every system's top 10 per slot is pooled into 360 provider-slot pairs, to be graded 0 to 3 by a GPT model that does not know which system proposed which provider.

**Grades: pending** (`eval/gpt_grading.py score` writes `eval/results/gpt_casestudy_metrics.csv` and prints the table; `eval/charts.py` then draws `chart_casestudy.png`).

**Funders named in the data rooms** (no grader needed). 57 names were collected from the data rooms and the AssetCo workbook; 14 distinct provider-and-data-room pairs resolve to a provider in the database (most of the rest are venture investors and foreign funders outside GAIA's scope). How many of the 14 each system ranked, best rank over the data room's slots:

| System | in top 10 | in top 20 | in top 50 |
|---|---|---|---|
| `full` | 5 | 6 | 9 |
| `rules_only` | 3 | 4 | 7 |
| `agent` (returns 25) | 5 | 9 | 10 |
| `llm_web` (returns 25) | 8 | 8 | 8 |
| `llm_judge` (orders 20) | 4 | 4 | 4 |
| `rag` (returns 20) | 2 | 3 | 3 |

The web baseline does best here for a reason that is not ranking skill: a company's existing funders are in its press coverage, and the search results returned them even though no query named the company (one agent query did name it). This is a coverage finding more than a ranking one.

## Test 5 — grounding of written rationales

**Question.** Is every claim in a rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot from Test 4 for each system that writes one (440 rationales). A GPT model splits each into claims and checks each against the evidence the writer had: the solver trace for `full`, the provider's mandate record for `llm_judge`, the retrieved documents for `rag`, the reported search excerpts for `llm_web`, and the logged SQL rows and excerpts for `agent`.

**Grades: pending** (`eval/results/gpt_grounding.csv`, `chart_grounding.png`).

## What these results do and do not show

**Supported by the evidence here:**

- The SQL pass keeps recall: no true investor was eliminated in 161 held-out deals.
- Treating missing information as an assumption is necessary: without it 24% of the true investors the solver judged are rejected.
- The pipeline ranks better than the SQL pass alone at every depth, level with a country deal-count lookup at the top 5 and better from the top 10 down, and far better for investors with few recorded deals.
- The solver is exact and stable on restrictions (97 of 97 rejected, 58 of 58 controls accepted), and its pivotal conditions are faithful (97 of 97).
- The pipeline is deterministic after the intake; an LLM judge changes its verdict on about one provider in ten between identical runs.
- On held-out deals none of four LLM baselines beat the pipeline; plain RAG and web search alone were far behind.

**Not supported, or against the pipeline:**

- The restrictions themselves are poor: an audit found 21 of 60 wrong and 19 only partly right. The solver applied all of them exactly. Exactness is only worth having on validated clauses, and no clause is validated by a person yet, so no real deal has produced an `ineligible` verdict.
- The top of the ranking still leans on deal history: for investors with one to three recorded deals, `full` finds 5% in the top 10. Adding DFI deal history moved the DFIs further up and these investors further down (10% before).
- The LLM comparisons are small (15 to 30 deals), on an easy subset, run by subagents rather than a pinned model, and on the earlier database.
- Whether the pipeline's top 10 is more plausible than an LLM's, and whether its rationales are better grounded, is not known until the GPT grading is done. The earlier Claude-graded runs, on a database with wrong deal directions, had the LLM judge ahead on plausibility.

**A fair reading.** The formal parts earn their place on guarantees (recall, exact and explainable verdicts, missing data, repeatability, speed), and with corrected deal data the ranking is also competitive. What limits the system is the quality and evenness of the clauses, not the machinery.

## Limits of this evaluation

- **Held-out deals are silver labels.** One known investor per deal; other good candidates count as misses. The graded held-out test (pending) is meant to soften this.
- **Possible leakage.** Clauses the LLM extracted from dossier and research text, and the web clauses, were not rebuilt. 49 clauses that name a held-out counterparty were removed, but a cruder check still finds 22 of 161 deals where a remaining quote of the true investor contains a word of the counterparty's name; recall@50 is no higher on those (63.6% against 71.2%). Web search and the agent can find the deal itself; the leak flag catches the visible cases.
- **Concentrated labels.** All recorded deals come from 68 investors, and 64 of them are in the held-out set, so this tests ranking among documented investors. Providers with no direct evidence (82% of the database) are almost absent from the labels.
- **Offline LLM runs.** See "How the LLM baselines were run": subagent model, batched answers, small samples, no cost figures, and an uninformative paraphrase test for the intake.
- **Restrictions assumed correct** in Test 2, which the audit shows is false for a third of them. The audit itself was done by an agent, not a person.
- **No human preference test** has been run.

## Reproducing

```bash
./scripts/make_eval_db.sh
.venv/bin/python eval/heldout.py --save-top 20
.venv/bin/python eval/heldout.py --systems full_dealcount_0.05,full_dealcount_0.1,full_dealcount_0.2,full_dealcount_0.4,full_dealcount_0.8,full_dealcount_1.6,full_dealcount_3.2
.venv/bin/python eval/heldout.py --systems llm_web,rag,agent,llm_judge --split test --sample 30 --save-top 20 --workers 3
.venv/bin/python eval/report_heldout.py
.venv/bin/python eval/restrictions.py
.venv/bin/python eval/casestudy.py
.venv/bin/python eval/consistency.py
.venv/bin/python eval/gpt_grading.py export
.venv/bin/python eval/gpt_grading.py score
.venv/bin/python eval/charts.py
```

The first three and `report_heldout.py`, `charts.py` need no model. The fourth line and the next three call the Anthropic API (about USD 130 in total). Without a key, the same stages run offline: `eval/offline.py emit <stage>`, workers answer (`data/private/llm_tasks/WORKER.md`, `eval/batch.py`), `eval/offline.py consume <stage>`; `eval/offline.py status` shows progress. `gpt_grading.py score` needs the answers of a GPT grader (`docs/CODEX_GRADING.md`). `casestudy.py` and `consistency.py` need the briefs in `data/private/eval_datarooms/`.

| File in `eval/results/` | Contents |
|---|---|
| `heldout_deals.csv`, `heldout_ranks.csv`, `heldout_summary.csv` | Test 1: the deals, the rank of the true investor per system, the summary table |
| `restriction_results.csv` | Test 2: every control and violating deal with each system's answer and the judge's rationale |
| `consistency.csv` | Test 3 |
| `gpt_casestudy_grades.csv`, `gpt_casestudy_metrics.csv`, `gpt_grounding.csv`, `gpt_heldout_graded.csv` | Tests 4 and 5 and the graded held-out test, once graded |
| `*_usage.json` | How each LLM stage was run |

`eval/results_archive/` holds two earlier runs. They are not comparable with this one: they used a database in which many dossier deals had investor and investee the wrong way round.

## Engineering problems found while running this

- Z3 crashed the process when called from several threads; `capstack/verdict.py` now takes a lock around each solve.
- The local Postgres container crashed several times under load (a backend exiting with code 2, cause not found). Turning off JIT and parallel query for both databases and adding retries got the runs through. Still unexplained.
- Two missing indexes made clause deletion and verdict writes very slow; both are now in `db/schema.sql`.
- With several range limits on one field, the SQL pass and the solver disagreed (all binding against alternatives); they now both read them as alternatives.
