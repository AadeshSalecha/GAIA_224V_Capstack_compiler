# 10. Data coverage: how evenly the knowledge base knows its providers, and what that does to the evaluation

This note asks one question: when an evaluation result is good or bad, is that the pipeline or the data? It profiles how much the knowledge base knows about each of the 4,667 capital providers, then sets that profile next to the evaluation results in [09_evaluation.md](09_evaluation.md). Everything is reproducible with

```
.venv/bin/python -m eval.coverage
```

which reads the local database and its evaluation copy (read-only), the web-enrichment log and the result CSVs, and writes `data/private/coverage/provider_coverage.csv` (one row per provider), `data/private/coverage/enrichment_targets.csv` (the target list in the last section) and `docs/img/coverage_*.png`. No API calls.

## How coverage is measured

The solver checks six fields: geography, instrument, sector, ticket, tenor and currency. For each provider and field, the script takes the best evidence in `kb.mandate_clause_current` and sorts it into one of five states:

| State | What it means |
|---|---|
| direct evidence | an observed clause from the provider's own mandate, desk research, its deal history, an interview or its own deck |
| GAIA field or tag | observed, but only from a GAIA column, a GAIA model tag or the generic regulatory rule (for example "home market is Vietnam", "sector p = 0.7") |
| category default | an imputed clause from `kb.category_prior` |
| nothing | no clause |

The main score, **direct fields**, counts the six fields with direct evidence (0 to 6). A looser score, counting any observed clause, is in the CSV too, but it says little: GAIA's home-market column gives most providers an "observed" geography whether or not anyone has looked at where they invest. A third score, `evidence_score`, mirrors the ranking's own arithmetic (field weight × best evidence weight, section 5.4 of the report); it correlates with held-out rank more strongly than direct fields do (Spearman −0.59 against −0.38 for `full`), as it should, since it is what the ranking rewards. The text uses the simpler one.

Tiers: **A** 4 to 6 direct fields; **B** 2 to 3; **C** 1; **D** no direct evidence, only GAIA fields and tags; **E** nothing beyond name and category (no observed clause on any field, no description, no mandate text, no deals).

## Where the data is thin and where it is rich

![Coverage distribution](img/coverage_distribution.png)

**Most providers are known only through GAIA's own tags.** 3,835 of 4,667 (82%) have no direct evidence on any solver field. 168 (3.6%) reach tier A. 171 (3.7%) have nothing beyond a name and a category. The focus cohort, the 942 providers whose mandates were researched, is far better off: 659 are in tiers A or B, 112 in C and 171 still in D or E.

![Field coverage](img/coverage_fields.png)

**Ticket, tenor and currency are nearly empty.** Direct evidence on ticket exists for 1.1% of providers, tenor 3.3%, currency 3.8%. For 96% to 97% of providers there is nothing at all on ticket or tenor, and currency is a category default for 95%. Instrument is a category default for 71%. Even among the 64 investors of the held-out deals, which are the best documented providers in the database, 64% have nothing on ticket and 69% nothing on tenor. These are exactly the fields where a restriction (a cap, a minimum, "local currency only") would let the solver earn its keep, and the data almost never has them.

![Tiers by category](img/coverage_tiers_by_category.png)

![Category by market](img/coverage_category_market.png)

**Coverage follows category much more than market.** Mean direct fields by category:

| Category | Providers | Mean direct fields | Share with none | With web clauses |
|---|---|---|---|---|
| Bilateral DFI | 63 | 2.79 | 17% | 49 |
| Guarantor | 34 | 2.74 | 9% | 28 |
| MDB | 60 | 2.25 | 18% | 46 |
| Apex / wholesale fund | 39 | 1.03 | 67% | 7 |
| NBFI | 562 | 0.95 | 60% | 41 |
| MFI | 144 | 0.91 | 69% | 28 |
| Domestic bank | 513 | 0.73 | 73% | 31 |
| State / policy bank | 98 | 0.71 | 76% | 10 |
| Strategic corporate | 344 | 0.71 | 70% | 45 |
| Rural bank | 135 | 0.58 | 78% | 4 |
| Insurer | 415 | 0.20 | 91% | 34 |
| Fund / asset manager | 1,658 | 0.11 | 96% | 34 |
| Pension fund | 153 | 0.00 | 100% | 0 |

By home market the spread is smaller: the Philippines (0.81), Indonesia (0.80), Thailand (0.71) and Pakistan (0.66) are best; Japan (0.24), Tanzania (0.27), Kenya (0.31), Rwanda and Uganda (0.37) are worst. The East African markets and Japan are thin almost everywhere outside their guarantors and DFIs. The heatmap shows the pattern is mostly "which category" rather than "which country".

![Source mix](img/coverage_sources.png)

**Different categories are known from different kinds of source.** DFIs, MDBs and guarantors have the most observed clauses per provider, and a large part of them come from deal history, their own published mandates or web research. Funds, insurers, pension funds, sovereign funds and family offices have few, mostly GAIA fields and model tags. Domestic banks, NBFIs, MFIs and rural banks sit between: their direct evidence is LLM extraction from GAIA dossier text and, since the second web pass, some web research, plus a generic regulatory rule. Interviews (75 clauses) are too few to matter at this scale.

![Concentration](img/coverage_concentration.png)

**Direct evidence is highly concentrated.** Counting all observed clauses, the top 10% of providers hold 41%, which looks fairly even, but only because GAIA tags are spread across everyone. Counting direct-evidence clauses, the top 1% hold 22% and the top 10% hold 82% (Gini 0.90); 82% of providers hold none. Deal history is far more extreme: with the dossier deal direction corrected, only 68 providers (1.5%) have any recorded deal as an investor, and 12 DFIs account for 933 of the 1,252 deals.

## How much of each evaluation result is data coverage

### Held-out deals: the labels sit almost entirely on documented investors

![Held-out recall by coverage](img/coverage_heldout_recall.png)

Coverage here is measured in the evaluation copy of the database, which is what the pipeline actually saw (the held-out deals and their derived clauses removed).

| True investor's direct fields | Deals / investors | `full` top 50 | `rules_only` top 50 | `popularity_country` top 50 | `full` top 10 |
|---|---|---|---|---|---|
| 0 | 4 / 3 | 0% | 0% | 0% | 0% |
| 1 | 2 / 2 | 0% | 0% | 0% | 0% |
| 2 | 6 / 5 | 17% | 17% | 0% | 0% |
| 3 | 49 / 22 | 65% | 65% | 24% | 20% |
| 4 to 6 | 100 / 32 | 80% | 72% | 53% | 56% |

What this shows:

- **The test now sits on the documented head.** 149 of the 161 deals have an investor with three or more direct fields, because the investors of recorded deals were the first to be researched (53 of the 64 have web clauses). The undocumented 82% of the database is represented by 6 deals, and no system finds any of them in the top 50. The held-out numbers in [09_evaluation.md](09_evaluation.md) are therefore a statement about ranking among documented investors.
- **Coverage still orders the result, but deal history explains most of it.** Spearman correlation between direct fields and `full`'s rank is −0.38 (95% interval −0.59 to −0.12, bootstrapped over investors). In a regression of log rank on direct fields, adding the deals left and the deal source as controls shrinks the effect from −0.48 to −0.13 per field; for `rules_only` and the popularity lookup it vanishes (0.01 and 0.00). Among the 71 deals whose investor has no deal left, the correlation is −0.22 for `full` and 0.08 for `rules_only`.
- **A possible label leak does not explain it.** In 22 deals a direct-evidence quote for the true investor contains a word of the held-out counterparty's name. Those deals are not easier (`full` top 50: 64% against 71%), and the coverage relationship is the same without them (−0.38, n = 139).
- **The pipeline adds most where deal history gives out.** At three direct fields, where the median investor has no deal left, `full` finds 65% in the top 50 against 24% for the lookup. At 4 to 6 fields, mostly frequent investors with deals left (median 5), the lookup is close at the top 10 (51% against 56%).

The honest summary: the ranking rewards documentation by design, so "coverage" and "the pipeline" are not separable. On this test the remaining coverage effect is modest because nearly every labelled investor is documented; that is a property of where the labels come from, not evidence that coverage has stopped mattering.

### Web research: does it matter whether the true investor was researched?

![Enrichment effect](img/coverage_enrichment_effect.png)

| True investor | Deals / investors | `full` top 50 | `full` median rank | `rules_only` top 50 |
|---|---|---|---|---|
| has web clauses | 133 / 53 | 73% | 13 | 67% |
| none, 2+ direct fields | 24 / 8 | 67% | 32.5 | 67% |
| none, 0 to 1 direct fields | 4 / 3 | 0% | 241 | 0% |

Web research went in two passes: first the bilateral DFIs, MDBs and guarantors, then a floor pass over the investors in the evaluations and the thinly documented part of the focus cohort (677 institutions researched in all, clauses kept for 382). An evidence-rewarding ranking fed evidence for one group only pushes everyone else down; the floor pass was the answer to that, and after it the investors without web clauses but with other direct evidence do about as well at top 50 as those with (67% against 73%), though they rank lower (median 32.5 against 13). Eight investors are too few to say more.

### Case studies: grades barely follow coverage

![Case-study grade by coverage](img/coverage_casestudy.png)

Across the 360 graded slot-provider pairs, grade hardly depends on how much the database knows about the provider (Spearman 0.11). Providers with no direct evidence average 1.49 (57 pairs, nearly all proposed by RAG, the web baseline or the agent); with one to six fields the average is 1.7 to 2.0. Web-researched providers average 1.81 against 1.78 for the rest.

| System | Mean direct fields of its top-10 picks | Share web-researched | Mean grade |
|---|---|---|---|
| `agent` | 3.61 | 71% | **2.15** |
| `llm_judge` | 4.54 | 94% | 2.06 |
| `full` | 4.55 | 94% | 1.90 |
| `abl_no_missing_policy` | 4.51 | 95% | 1.90 |
| `rules_only` | 4.62 | 96% | 1.83 |
| `rag` | 2.59 | 70% | 1.60 |

The pipeline, the SQL pass and the judge choose from the same documented head, so the judge's lead is ordering, not better-documented picks. The agent reaches into less documented providers and is still graded highest, which says the grader rewards what an institution is known to do, not what this database records about it. RAG also reaches into the tail and is graded lowest: reach alone is not enough. As before, the 82% of providers with no direct evidence appear only through these baselines' picks, 57 pairs in all, so the case studies say little about the long tail.

### Restriction test and consistency: not coverage-limited, but narrow

The restriction test uses the 47 providers that have a testable restriction: mean 3.5 direct fields, 40 of them with web clauses. The solver's 97 of 97 is a property of the solver, not the data, and it holds over 1% of providers. The audit that followed (Test 2) is the more important coverage finding: of 60 checkable restrictions, 21 were wrong and 19 only partly right, mostly one product's terms read as the institution's. More coverage of this kind, without a check on scope, adds wrong clauses as fast as right ones. Consistency depends on the intake, not on provider data.

## Do we need more enrichment?

Less than before, and of a different kind. The floor pass removed the two most urgent groups: every investor in the evaluations is researched, and no focus-cohort provider with 0 or 1 direct fields is left unresearched. What remains (the named list is in `data/private/coverage/enrichment_targets.csv`):

| Priority | Who | How many | Main categories | Main markets | Fields to look for |
|---|---|---|---|---|---|
| 3 | Focus cohort, not researched, 2 or 3 direct fields | 294 (208 with a website) | NBFIs 128, domestic banks 54, strategic corporates 44, funds 23 | Indonesia 123, Japan 31, Philippines 25, Thailand 24 | ticket (291 lack it), tenor (273), currency (258) |
| 4 | Outside the focus cohort, with GAIA text the LLM extraction never read | 2,846 | funds, insurers, NBFIs, domestic banks | Japan, global, Indonesia, Kenya | cheap first step: run the existing extraction over the description and mandate text (it covered only the 939 focus providers, at about USD 12) before any web search |

These 294 are the tail of `data/private/coverage/enrich_ids.txt`; `scripts/enrich_web.py --ids-file` skips institutions already done. Pension funds, sovereign funds and family offices (256 providers, almost none documented) can wait unless a deal type calls for them.

Three cautions. First, web research on a held-out investor will often find the held-out deal itself (a press release, a DFI disclosure), which leaks the label; drop findings that name a held-out counterparty, as `eval/prepare_heldout.py` now does, or draw a fresh hold-out after enriching. Second, ticket and tenor are exactly where the audit found the extraction least reliable: a limit found on a product page is usually that product's limit. The next pass should record what each limit applies to, and its restrictions should go through `scripts/review_restrictions.py` before they count. Third, enrichment can only reach a few hundred institutions; the 3,700 providers in tier D will stay thin, so the ranking should also stop rewarding documentation volume as such, for example by capping the evidence credit per field or comparing providers only on fields where both have evidence.
