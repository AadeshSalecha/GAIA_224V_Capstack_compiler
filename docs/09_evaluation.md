# 09 — Evaluation

Five tests, none of which needs an expert-curated shortlist. Every number here is recomputed from the files in `eval/results/`; `eval/charts.py` draws the figures from the same files. Read "What these results do and do not show" before quoting any of it.

**State of the database evaluated.** 4,667 capital providers, 1,252 recorded deals from 68 investors (dossier deal direction corrected), 31,402 current clauses, of which 1,582 come from web research (677 institutions researched, clauses kept for 382). No clause is validated by a person. After the evaluation, an independent audit of the checkable restrictions was applied and 21 of them were quarantined (Test 2); re-running the held-out test on the audited database moved the true investor by one rank in 9 of 161 deals and changed nothing else. This database is the dump committed at `1f0c669`; the GAIA database has since been extended (more DFI deals and web research, [08_as_built.md](08_as_built.md)), which is not part of this evaluation.

**Grading.** Every system under test uses Claude, so the blind grading of the case studies (Test 4), the written rationales (Test 5) and the held-out top-10 lists (Test 1d) was done by a GPT model, GPT-6 Luna at medium reasoning effort, run through Codex ([CODEX_GRADING.md](CODEX_GRADING.md)). There was no OpenAI API key, so it used the guide's fallback: batches of at most 20 tasks, each graded by a fresh agent with no web access and no view of which system proposed what. All 1,635 tasks were graded (`data/private/grading/README.txt`).

## Systems compared

Each system is named by its two stages, **candidates → ordering**; `@k` is how many candidates reach the second stage. The code name used in `eval/results/` is in brackets.

| System | Candidates come from | Ordered or decided by | SatIR shortlist | Knowledge base | Web |
|---|---|---|---|---|---|
| ***SatIR@300 → VERDICT*** (ours) [`full`] | SatIR shortlist, top 300 | Z3 verdict, then evidence ranking with the deal-count prior at 1.6 | ✓ | ✓ | — |
| ***SatIR only*** [`rules_only`] | SatIR shortlist | SatIR's own evidence ordering | ✓ | ✓ | — |
| ***SatIR@20 → LLM*** [`llm_judge`] | SatIR shortlist, top 20 | An LLM reads each provider's full mandate record, one call per provider, and re-orders them | ✓ | ✓ | — |
| ***Embed@100 → LLM*** [`rag`] | Embedding retrieval (sentence-transformers) over descriptions and mandate text, top 100 | An LLM re-orders the top 50; retrieval order fills 51 to 100 | — | ✓ (text only) | — |
| ***LLM agent (SQL + web)*** [`agent`] | The agent's own read-only SQL queries (at most 12) against the knowledge base, and web search (at most 5) | The agent itself; up to 25 providers | — | ✓ (its own queries) | ✓ |
| ***LLM + web*** [`llm_web`] | The model's knowledge and web search; up to 25 institutions, matched to providers by name | The LLM itself | — | — | ✓ |
| ***Deal-count lookup*** [`popularity_country`] | Recorded deals in the deal's country (ties broken by instrument) | Deal count | — | ✓ (deals only) | — |
| ***Overall deal-count lookup*** [`popularity_overall`] | All recorded deals | Deal count | — | ✓ (deals only) | — |

Variants of our system:

| Variant | Code name | Change |
|---|---|---|
| *SatIR@300 → VERDICT*, deal-count prior w | `full_dealcount_<w>` | The deal-count prior at weight w; 0.05 is close to none. |
| *SatIR@all → VERDICT* | `abl_no_shortlist` | The solver judges every provider, not the top 300. |
| *SatIR@300 → VERDICT*, strict on missing data | `abl_no_missing_policy` | A deal field with no observed evidence makes the provider ineligible. |
| *SatIR@300 → VERDICT*, unvalidated restrictions eliminate | `abl_trust_unvalidated` | Restrictions no person has validated can eliminate. |

The three SatIR-based systems share the same candidate stage, so *SatIR@300 → VERDICT* against *SatIR@20 → LLM* compares solver and LLM on the same shortlist. The solver judges 300 candidates and the LLM 20.

### How the LLM baselines were run

The API key ran out of credit during the evaluation, so the evaluation's LLM calls (the four LLM baselines, the stress-test answers, the consistency runs and the written rationales) were run through an offline harness (`eval/offline.py`). The one exception is the intake: the seven case-study briefs had been parsed by the intake through the API in an earlier run, and that parsed deal was reused. The LLM extraction and web research that built the knowledge base used the API and are not part of the evaluation. In the harness, each model call is written to a file as a task with its exact system prompt, input and answer schema; a Claude Code subagent answers it under written rules (`data/private/llm_tasks/WORKER.md`); the harness validates the answer against the schema and finishes the stage exactly as it would with an API answer. What this changes:

- **The model** is the Claude model behind Claude Code subagents, not a pinned API model, and there are no token counts or dollar costs.
- **Batches.** Tasks without tools were answered in batches of 3 to 26 per worker, with an instruction to answer each on its own. A worker therefore saw other tasks of the same batch. For the consistency test each run of a deal went to a different worker, so repeats were judged independently; the six reworded briefs of two deals were read by one worker, which makes the intake part of that test uninformative (Test 3).
- **Tools.** Web tasks allowed 5 searches and 3 page fetches; agent tasks reached the database only through `eval/sql_ro.py`, which logs each query, enforces the 12-query budget and blocks the tables that hold dossier text and earlier results. Most web evidence is search-result summaries, not page text.
- **Sample sizes**, set by worker cost: *Embed@100 → LLM* on the first 30 held-out test deals, *SatIR@20 → LLM* on the first 20, *LLM + web* and *LLM agent (SQL + web)* on the first 15; the stress-test judge gave one answer per deal instead of three; the case studies and the consistency test ran in full.

## Test 1 — held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did the deal?

**Method.** 161 disclosed deals from 64 investors were removed from a copy of the database (`gaia224v_eval`), at most 5 per investor so one prolific DFI cannot dominate; 111 come from GAIA dossiers and 50 from DFI disclosures. Every clause derived from deal history was rebuilt without them (deal-history clauses: 292 in the main database, 151 in the copy), and 49 clauses whose quote names a held-out counterparty were removed. 40 of the 64 investors have no deal left in the copy. Each deal was run as a structured deal with one slot; sector was left unstated because the deal records carry no usable sector.

**Results, all 161 deals** (share of deals whose true investor is in the top k):

| System | top 5 | top 10 | top 20 | top 50 | top 100 | MRR |
|---|---|---|---|---|---|---|
| *Overall deal-count lookup* | 15.5% | 31.1% | 50.9% | 55.9% | 55.9% | 0.108 |
| *Deal-count lookup* | 26.7% | 36.0% | 40.4% | 40.4% | 40.4% | **0.153** |
| *SatIR only* | 20.5% | 28.6% | 45.3% | 65.2% | 74.5% | 0.126 |
| *SatIR@300 → VERDICT*, prior 0.05 | 23.0% | 37.3% | 55.3% | **70.2%** | **85.1%** | 0.145 |
| *SatIR@300 → VERDICT* | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** | 0.152 |
| *SatIR@300 → VERDICT*, strict on missing data | 23.6% | 33.5% | 44.7% | 68.3% | **85.1%** | 0.137 |
| *SatIR@all → VERDICT* | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** | 0.152 |
| *SatIR@300 → VERDICT*, unvalidated restrictions eliminate | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** | 0.152 |

![Recall at k on held-out deals](img/chart_recall_heldout.png)

**The LLM baselines, on the 15 deals all of them answered** (9 DFI disclosures, 6 dossier deals, 10 investors; an easy subset, as the lookup row shows):

| System | top 5 | top 10 | top 20 | top 50 | Notes |
|---|---|---|---|---|---|
| *Deal-count lookup* | 73.3% | 73.3% | 73.3% | 73.3% | |
| *SatIR only* | 46.7% | 60.0% | 86.7% | 86.7% | |
| *SatIR@300 → VERDICT* | **73.3%** | **73.3%** | **86.7%** | **93.3%** | |
| *SatIR@20 → LLM* | 53.3% | 66.7% | **86.7%** | 86.7% | re-orders the SQL top 20, so it cannot exceed *SatIR only* at 20 |
| *LLM agent (SQL + web)* | 53.3% | **73.3%** | 73.3% | 73.3% | 11 of 15 found; in 9 of those the text the agent saw named the true investor together with the deal's counterparty or amount (leak flag) |
| *LLM + web* | 13.3% | 26.7% | 33.3% | 33.3% | 52 of the institutions it named have no provider record |
| *Embed@100 → LLM* | 6.7% | 6.7% | 6.7% | 6.7% | |

On their own larger samples: *SatIR@20 → LLM* on 20 deals 55.0% / 65.0% / 80.0% at top 5 / 10 / 20 (*SatIR@300 → VERDICT* on the same 20: 70.0% / 70.0% / 80.0%); *Embed@100 → LLM* on 30 deals 6.7% at every cut-off up to 50 (*SatIR@300 → VERDICT*: 63.3% / 70.0% / 80.0% / 86.7%).

**By how often the investor appears in the deal data** (top 10 / top 50):

| Investor group | Deals | *Deal-count lookup* | *SatIR only* | *SatIR@300 → VERDICT* |
|---|---|---|---|---|
| Frequent (10 or more deals) | 65 | 81.5% / 87.7% | 52.3% / 96.9% | 75.4% / 95.4% |
| Occasional (4 to 9) | 37 | 8.1% / 16.2% | 13.5% / 54.1% | 29.7% / 62.2% |
| Rare (1 to 3) | 59 | 3.4% / 3.4% | 11.9% / 37.3% | 10.2% / 47.5% |

By source, *SatIR@300 → VERDICT* finds 72.0% of the DFI-disclosure deals in the top 10 and 27.0% of the dossier deals (*Deal-count lookup*: 70.0% and 20.7%).

**What it shows.**

- **Recall of the SatIR pass.** The true investor was never eliminated (161 of 161 kept); its median rank in the 4,667-provider shortlist was 27, and 151 of 161 were inside the top 300 the solver judges.
- **The solver stage helps at every depth.** *SatIR@300 → VERDICT* beats *SatIR only* by 5 to 12 points at every cut-off from 5 to 100.
- ***SatIR@300 → VERDICT* matches the deal-count lookup at the very top and passes it below.** 28.0% against 26.7% in the top 5, 41.0% against 36.0% in the top 10, and the lookup stops at 40%: it cannot find an investor with no other deal in that country. For the 96 deals of occasional and rare investors, *SatIR@300 → VERDICT* finds 53% in the top 50 against 8% for the lookup.
- **The deal-count prior is a small effect now.** It adds 5 points at top 5 and 4 at top 10 and nothing from top 50 down (Test 1b).
- **The missing-data policy matters.** With it switched off, 52 of the 151 true investors the solver judged came out `ineligible`. With it on, none did (Test 1c).
- **The top-300 cut costs nothing here:** *SatIR@all → VERDICT* is identical up to top 100.
- ***SatIR@300 → VERDICT*, unvalidated restrictions eliminate is identical to *SatIR@300 → VERDICT***: the checkable restrictions never touch these deals. Test 2 covers that case directly.
- **Of the LLM baselines, only *SatIR@20 → LLM* and the agent are competitive, and neither beats *SatIR@300 → VERDICT* on these deals.** *SatIR@20 → LLM* is bounded by the shortlist it is given. The agent's hits mostly coincide with the leak flag, so its number is an upper bound. The leak flag fired for 9 of the agent's 15 deals, 1 of *Embed@100 → LLM*'s 30 and none for the web-only baseline or *SatIR@20 → LLM*; the agent's flagged text came almost entirely from its SQL queries (8 of the 9 deals used no web search), that is from the evaluation copy that every database-backed system reads. *SatIR@300 → VERDICT* also ranks all 9 flagged deals in its top 10, and on the 6 clean deals the agent and *SatIR@300 → VERDICT* both find 2, so the comparison is like for like. Web search alone finds the well-known DFIs and little else; *Embed@100 → LLM* over descriptions fails, because a deal description of three facts is not close in embedding space to the right provider's description.

### Test 1b — the deal-count prior

Rank score = unproven-fit burden − w × log2(1 + the provider's recorded deals in the deal's country with a compatible instrument). The default weight 1.6 (`DEAL_COUNT_W` in `capstack/verdict.py`) was chosen earlier, on a different held-out sample; it was not re-tuned here, so this is a sensitivity check on all 161 deals.

| Weight | 0.05 | 0.1 | 0.2 | 0.4 | 0.8 | 1.6 | 3.2 |
|---|---|---|---|---|---|---|---|
| top 5 | 23.0% | 23.0% | 23.0% | 23.0% | 22.4% | 28.0% | 28.0% |
| top 10 | 37.3% | 37.3% | 41.0% | 41.6% | 41.6% | 41.0% | 41.6% |
| top 20 | 55.3% | 55.3% | 55.3% | 56.5% | 56.5% | 56.5% | 56.5% |
| top 50 | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% | 70.2% |

![Deal-count prior](img/chart_dealcount.png)

The prior re-orders the top 10 and does not change who is in the top 50. On the fixed test half of the deals (96 deals, by a hash of the row id) *SatIR@300 → VERDICT* at 1.6 has 26.0% / 38.5% / 54.2% at top 5 / 10 / 20 against 20.8% / 34.4% / 52.1% at 0.05 and 24.0% / 35.4% / 39.6% for the deal-count lookup.

**Caveat.** The prior favours incumbents: it ranks providers that have already done deals in the country above ones that might but have not. That is what a held-out test rewards, since its labels are past deals, but it works against finding new money. An analyst can set "Past deals (bonus)" to 0 in the web page's ranking-weights panel, which re-ranks without re-running the search.

### Test 1c — missing data as an assumption

![Missing-data ablation](img/chart_missing_policy.png)

Among true investors that reached the solver (the top 300), the share judged `ineligible`: *SatIR@300 → VERDICT* 0 of 151; *SatIR@300 → VERDICT*, strict on missing data 52 of 151 (34%). Treating "no evidence" as "does not fit" would have thrown out a third of the investors who actually did these deals.

### Test 1d — the held-out top 10, graded

A held-out deal has one known investor, but other providers in a top 10 may be just as good. The GPT grader graded every provider in each system's top 10 (835 pairs) for plausibility, 0 to 3, the same rubric as Test 4, given only the deal's country, instrument and amount. As a check, the true historical investor got grade 2 or 3 in 23 of the 24 cases where it appeared.

| Deals | *LLM agent (SQL + web)* | *SatIR@20 → LLM* | *LLM + web* | *SatIR@300 → VERDICT* | *SatIR only* | *Deal-count lookup* | *Embed@100 → LLM* |
|---|---|---|---|---|---|---|---|
| The 15 all systems answered: nDCG@10 | **0.76** | 0.72 | 0.70 | 0.66 | 0.64 | 0.59 | 0.59 |
| Same 15: share graded 2 or 3 | **0.90** | 0.83 | 0.89 | 0.80 | 0.74 | 0.72 | 0.76 |
| The 20 *SatIR@20 → LLM* answered: nDCG@10 | | **0.73** | | 0.68 | 0.66 | 0.63 | 0.62 |
| The 30 of the sample: nDCG@10 | | | | **0.71** | 0.69 | 0.68 | 0.65 |

Graded this way, the LLM systems put more plausible providers in their top 10 than the pipeline does, although the pipeline finds the true investor as often or more often (Test 1). Among the systems that ran on all 30 deals, *SatIR@300 → VERDICT* is ahead of the SatIR pass, the lookup and *Embed@100 → LLM*. The differences between systems are small (0.03 to 0.10 nDCG) on 15 to 30 deals.

## Test 2 — restriction stress test

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each restriction the solver can check: a control deal that respects all of that provider's restrictions (in the provider's home market where it has one), plus violating deals that differ from the control in exactly one fact. Restrictions were treated as correct (`trust_unvalidated`), since none is validated by a person. 58 restrictions at 47 providers were tested, with 58 control and 97 violating deals; 19 restrictions at 6 providers were left out because a provider with several different limits on one field has them read as alternatives (for example different products), so no single one can be violated in isolation. *SatIR@20 → LLM* answered each deal once.

| | Solver | SatIR pass | *SatIR@20 → LLM* |
|---|---|---|---|
| Violating deals rejected | 97 of 97 | 97 of 97 flagged | 84 `ineligible`, 13 `inconclusive`, 0 `eligible` |
| Control deals accepted | 58 of 58 | 0 of 58 flagged | 57 `eligible`, 1 `inconclusive` |
| Pivotal condition names the changed fact | 97 of 97 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

**What it shows.** The solver and the SatIR pass agree with each other and are exact, and the solver's "what would change the verdict" statement named the one changed fact every time. That is the counterfactual faithfulness check: undo the named fact and the verdict flips. *SatIR@20 → LLM* rejected 86.6% of violating deals and never accepted one; it answered `inconclusive` where it read the limit as narrower than the typed clause.

**The audit of the restrictions.** After the test, an independent agent checked 60 checkable restrictions against the institutions' own current documents (`data/curation/restriction_decisions.csv`): 16 right, 21 wrong, 19 partly right, 4 undecided. Most wrong and partly-right ones are one product's or one programme's terms recorded as an institution-wide rule (a tenor cap from a single loan product; a ticket range from one lending window; a "never India" from an interview remark, when the fund approved a USD 200 million India facility in 2025). 42 of the 58 tested restrictions were in the audit:

| Audit verdict on the restriction | Tested | Violating deals | Judge `ineligible` | Judge `inconclusive` |
|---|---|---|---|---|
| right | 13 | 15 | 14 | 1 |
| partly right | 11 | 19 | 17 | 2 |
| wrong | 14 | 25 | 19 | 6 |
| undecided | 4 | 6 | 6 | 0 |
| not audited | 16 | 32 | 28 | 4 |

Two things follow. First, the solver's 97 of 97 measures faithfulness to the clauses, not correctness about the world: on the 14 restrictions the audit found wrong, exactness means being exactly wrong, which is why an unvalidated restriction is never allowed to eliminate. Second, *SatIR@20 → LLM*'s hedging is informative but not a safeguard: 6 of its 13 `inconclusive` answers were on restrictions the audit found wrong (LandBank's ticket range three times, Bangkok Bank, the Agricultural Cooperative Federation of Thailand, the Green Climate Fund), yet it still rejected 19 of the 25 deals that broke a wrong restriction. The one control it did not accept was CGIF (ASEAN+3 only, audited right) on a Thai senior-debt deal, because CGIF's limits are recorded for its guarantee product.

The 21 wrong restrictions are now quarantined and no longer count. The 16 right ones are recorded but not marked validated: that needs a person (`scripts/review_restrictions.py`).

## Test 3 — consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs (XSolar, BasiGo, Oyika), first two slots each (BasiGo has one). Rerun: the same parsed deal run twice. Paraphrase: the brief reworded twice with the same facts, then re-read by the intake (three pairwise comparisons per brief). For *SatIR@20 → LLM*, each run of a slot (20 providers) was answered by a different worker.

| | *SatIR@300 → VERDICT* | *SatIR@20 → LLM* |
|---|---|---|
| Rerun: top-10 overlap (Jaccard) | 1.00 | 0.80 |
| Rerun: same verdict per provider | 100% | 89.2% |
| Paraphrase: top-10 overlap | 1.00 | 0.87 |
| Paraphrase: same verdict per provider | 100% | 90.0% |

![Consistency](img/chart_consistency.png)

Everything after the intake is deterministic, so the pipeline's rerun figures are exact by construction. Its paraphrase figures are **not informative in this run**: the three wordings of BasiGo and of Oyika were read by one worker in one batch, which extracted identical facts from all of them (fact overlap 1.00), so the intake's own variance was not measured. *SatIR@20 → LLM*'s figures are informative: with the same input, one provider in ten gets a different verdict from one run to the next.

## Test 4 — data-room case studies with blind grading

**Question.** On real briefs, are the providers each system puts in its top 10 plausible?

**Method.** Seven data rooms condensed into briefs (AETP, BasiGo, C&I Solar Fund, Gridless, Oyika, SolShare, XSolar; 11 slots in total). The intake read each brief once and all nine systems got the same parsed deal. Every system's top 10 per slot is pooled into 360 provider-slot pairs, to be graded 0 to 3 by a GPT model that does not know which system proposed which provider.

| System | Mean grade (0 to 3) | Share graded 2 or 3 | Graded 3 per slot | nDCG@10 |
|---|---|---|---|---|
| *LLM agent (SQL + web)* | **2.15** | **0.81** | **3.5** | **0.68** |
| *SatIR@20 → LLM* | 2.06 | 0.77 | 3.0 | 0.67 |
| *SatIR@300 → VERDICT* | 1.90 | 0.67 | 2.7 | 0.60 |
| *LLM + web* | 1.95 | 0.75 | 2.2 | 0.59 |
| *SatIR only* | 1.83 | 0.63 | 2.5 | 0.55 |
| *Embed@100 → LLM* | 1.60 | 0.52 | 1.5 | 0.47 |

Means over the 11 slots. The three ablations have the same top 10 as *SatIR@300 → VERDICT* here (*SatIR@300 → VERDICT*, strict on missing data 0.60 nDCG), because no checkable restriction and no missing-field rejection touches these slots.

![Case-study grades](img/chart_casestudy.png)

**What it shows.** The agent and *SatIR@20 → LLM* produce the most plausible top 10s; the pipeline is a step behind them and ahead of the SatIR pass and *Embed@100 → LLM*. *SatIR@20 → LLM* re-orders the same 20 providers the SatIR pass found, so its lead over *SatIR@300 → VERDICT* is ordering, not reach: an LLM weighs soft signals (a provider's known appetite, its size against the deal) that the hand-weighted ranking does not. The agent's lead is partly reach: it can pick providers the shortlist ranks low. Coverage does not explain the gap (see [10_data_coverage.md](10_data_coverage.md)): the agent's picks are less documented than the pipeline's (3.6 against 4.6 fields with direct evidence) and still graded higher.

**Funders named in the data rooms** (no grader needed). 57 names were collected from the data rooms and the AssetCo workbook; 14 distinct provider-and-data-room pairs resolve to a provider in the database (most of the rest are venture investors and foreign funders outside GAIA's scope). How many of the 14 each system ranked, best rank over the data room's slots:

| System | in top 10 | in top 20 | in top 50 |
|---|---|---|---|
| *SatIR@300 → VERDICT* | 5 | 6 | 9 |
| *SatIR only* | 3 | 4 | 7 |
| *LLM agent (SQL + web)* (returns 25) | 5 | 9 | 10 |
| *LLM + web* (returns 25) | 8 | 8 | 8 |
| *SatIR@20 → LLM* (orders 20) | 4 | 4 | 4 |
| *Embed@100 → LLM* (returns 20) | 2 | 3 | 3 |

The *LLM + web* does best here for a reason that is not ranking skill: a company's existing funders are in its press coverage, and the search results returned them even though no query named the company (one agent query did name it). This is a coverage finding more than a ranking one.

## Test 5 — grounding of written rationales

**Question.** Is every claim in a rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot from Test 4 for each system that writes one (440 rationales). A GPT model splits each into claims and checks each against the evidence the writer had: the solver trace for *SatIR@300 → VERDICT*, the provider's mandate record for *SatIR@20 → LLM*, the retrieved documents for *Embed@100 → LLM*, the reported search excerpts for *LLM + web*, and the logged SQL rows and excerpts for *LLM agent (SQL + web)*.

| System | Claims | Supported | Contradicted | Rationales fully supported (of 88) |
|---|---|---|---|---|
| *SatIR@300 → VERDICT* | 624 | **586 (93.9%)** | **0** | **57** |
| *SatIR@20 → LLM* | 494 | 401 (81.2%) | 9 | 30 |
| *Embed@100 → LLM* | 265 | 213 (80.4%) | 3 | 52 |
| *LLM agent (SQL + web)* | 371 | 254 (68.5%) | 5 | 25 |
| *LLM + web* | 226 | 118 (52.2%) | 3 | 28 |

![Grounding](img/chart_grounding.png)

**What it shows.** The pipeline's rationales are the best grounded by a clear margin, with the most claims and none contradicted: they are written from the solver trace, so every claim has a row behind it. *SatIR@20 → LLM*'s rationales draw on the same mandate record but add claims from the model's own knowledge, nine of them contradicted by the record. The web and agent baselines report short excerpts, so much of what they say is not in the evidence they kept; for them "unsupported" often means "not in the excerpt", not "false".

## What these results do and do not show

**Supported by the evidence here:**

- The SatIR pass keeps recall: no true investor was eliminated in 161 held-out deals.
- Treating missing information as an assumption is necessary: without it 34% of the true investors the solver judged are rejected.
- The pipeline ranks better than the SatIR pass alone at every depth, better than a country deal-count lookup from the top 5 down, and far better for investors with few recorded deals.
- The solver is exact and stable on restrictions (97 of 97 rejected, 58 of 58 controls accepted), and its pivotal conditions are faithful (97 of 97).
- The pipeline is deterministic after the intake; *SatIR@20 → LLM* changes its verdict on about one provider in ten between identical runs.
- On held-out deals none of four LLM baselines found the true investor more often than the pipeline; *Embed@100 → LLM* and web search alone were far behind.
- The pipeline's written rationales are the best grounded (93.9% of claims supported, none contradicted, against 81.2% and 9 contradicted for *SatIR@20 → LLM*).

**Not supported, or against the pipeline:**

- The restrictions themselves are poor: an audit found 21 of 60 wrong and 19 only partly right. The solver applied all of them exactly. Exactness is only worth having on validated clauses, and no clause is validated by a person yet, so no real deal has produced an `ineligible` verdict.
- The top of the ranking still leans on deal history: for investors with one to three recorded deals, *SatIR@300 → VERDICT* finds 10% in the top 10.
- The LLM comparisons are small (15 to 30 deals), on an easy subset, and run by subagents rather than a pinned model.
- Graded for plausibility, *SatIR@20 → LLM* and the agent produce better top 10s than the pipeline, on the case studies (nDCG 0.67 and 0.68 against 0.60) and on held-out deals (0.72 and 0.76 against 0.66 on the same 15 deals). The ranking is the weak part.

**A fair reading.** The formal parts earn their place on guarantees: recall, exact and explainable verdicts, missing data, repeatability, grounded rationales and speed. On ordering the top of the list, an LLM that reads the mandate records is more plausible to a blind grader, while the pipeline finds the historical investor as often. The parts are complementary: the solver should decide who is in and why, and an LLM given the solver's trace can order the eligible top.

## Limits of this evaluation

- **Held-out deals are silver labels.** One known investor per deal; other good candidates count as misses. The graded held-out test (Test 1d) softens this.
- **Possible leakage.** Clauses the LLM extracted from dossier and research text, and the web clauses, were not rebuilt. 49 clauses that name a held-out counterparty were removed, but a cruder check still finds 22 of 161 deals where a remaining quote of the true investor contains a word of the counterparty's name; recall@50 is no higher on those (63.6% against 71.2%). Web search and the agent can find the deal itself; the leak flag catches the visible cases.
- **Concentrated labels.** All recorded deals come from 68 investors, and 64 of them are in the held-out set, so this tests ranking among documented investors. Providers with no direct evidence (82% of the database) are almost absent from the labels.
- **Offline LLM runs.** See "How the LLM baselines were run": subagent model, batched answers, small samples, no cost figures, and an uninformative paraphrase test for the intake.
- **Restrictions assumed correct** in Test 2, which the audit shows is false for a third of them. The audit itself was done by an agent, not a person.
- **Model grader.** Tests 1d, 4 and 5 rest on one GPT model's judgement, run as batched agents rather than an API call per task, with no human check. It shares no model family with the systems, but its grades of the same items have not been compared with a person's.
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
| `restriction_results.csv` | Test 2: every control and violating deal with each system's answer and *SatIR@20 → LLM*'s rationale |
| `consistency.csv` | Test 3 |
| `gpt_casestudy_grades.csv`, `gpt_casestudy_metrics.csv`, `gpt_grounding.csv`, `gpt_heldout_graded.csv` | Tests 1d, 4 and 5, from the GPT grader's answers in `data/private/grading/` |
| `*_usage.json` | How each LLM stage was run |

`eval/results_archive/` holds two earlier runs. They are not comparable with this one: they used a database in which many dossier deals had investor and investee the wrong way round.

## Engineering problems found while running this

- Z3 crashed the process when called from several threads; `capstack/verdict.py` now takes a lock around each solve.
- The local Postgres container crashed several times under load (a backend exiting with code 2, cause not found). Turning off JIT and parallel query for both databases and adding retries got the runs through. Still unexplained.
- Two missing indexes made clause deletion and verdict writes very slow; both are now in `db/schema.sql`.
- With several range limits on one field, the SatIR pass and the solver disagreed (all binding against alternatives); they now both read them as alternatives.
