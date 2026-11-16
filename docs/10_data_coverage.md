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

The main score, **direct fields**, counts the six fields with direct evidence (0 to 6). A looser score, counting any observed clause, is in the CSV too, but it says little: GAIA's home-market column gives 91% of providers an "observed" geography whether or not anyone has looked at where they invest. A third score, `evidence_score`, mirrors the ranking's own arithmetic (field weight × best evidence weight, section 5.4 of the report). It behaves almost the same as direct fields (Spearman correlation with held-out rank −0.72 against −0.70), so the text uses the simpler one.

Tiers: **A** 4 to 6 direct fields; **B** 2 to 3; **C** 1; **D** no direct evidence, only GAIA fields and tags; **E** nothing beyond name and category (no observed clause on any field, no description, no mandate text, no deals).

## Where the data is thin and where it is rich

![Coverage distribution](img/coverage_distribution.png)

**Most providers are known only through GAIA's own tags.** 3,904 of 4,667 (84%) have no direct evidence on any solver field. Only 143 (3%) reach tier A. 174 (4%) have nothing beyond a name and a category. The focus cohort, the 942 providers whose mandates were researched, is far better off: 583 are in tiers A or B, but 238 are still in D or E.

![Field coverage](img/coverage_fields.png)

**Ticket, tenor and currency are nearly empty.** Direct evidence on ticket exists for 1.0% of providers, tenor 2.5%, currency 3.1%. For 97% of providers there is nothing at all on ticket or tenor, and currency is a category default for 95%. Instrument is a category default for 72%. Even among the 209 providers that appear in the held-out or case-study evaluations, which are the best documented, 83% have nothing on ticket and 79% nothing on tenor. These are exactly the fields where a restriction (a cap, a minimum, "local currency only") would let the solver earn its keep, and the data almost never has them.

![Tiers by category](img/coverage_tiers_by_category.png)

![Category by market](img/coverage_category_market.png)

**Coverage follows category much more than market.** Mean direct fields by category:

| Category | Providers | Mean direct fields | Share with none | Web-enriched |
|---|---|---|---|---|
| Bilateral DFI | 63 | 2.86 | 17% | 49 |
| Guarantor | 34 | 2.85 | 9% | 28 |
| MDB | 60 | 2.30 | 18% | 46 |
| NBFI | 562 | 0.92 | 60% | 0 |
| Domestic bank | 513 | 0.70 | 75% | 0 |
| Strategic corporate | 344 | 0.67 | 72% | 1 |
| MFI | 144 | 0.64 | 76% | 0 |
| Rural bank | 135 | 0.51 | 79% | 0 |
| Fund / asset manager | 1,658 | 0.08 | 97% | 3 |
| Insurer | 415 | 0.06 | 97% | 0 |
| Pension fund | 153 | 0.00 | 100% | 0 |

By home market the spread is smaller: Indonesia (0.77), the Philippines (0.66) and Thailand (0.65) are best; Japan (0.23), Tanzania (0.23), Kenya (0.26), Uganda (0.34) and Rwanda (0.37) are worst. The East African markets and Japan are thin almost everywhere outside their guarantors and DFIs. The heatmap shows the pattern is mostly "which category" rather than "which country": within a category the cells vary little, except Indonesian NBFIs (1.8, n = 165), which got more LLM extraction from dossier text.

![Source mix](img/coverage_sources.png)

**Different categories are known from different kinds of source.** DFIs, MDBs and guarantors have 11 to 19 observed clauses per provider, and a third or more of them come from deal history, their own published mandates or web research. Funds, insurers, pension funds, sovereign funds and family offices have 2 to 6, and 60% to 100% of those are GAIA fields and model tags. Domestic banks, NBFIs, MFIs and rural banks sit between: their direct evidence is LLM extraction from GAIA dossier text, plus a generic regulatory rule. Interviews (76 clauses at 13 providers) are too few to matter at this scale.

![Concentration](img/coverage_concentration.png)

**Direct evidence is highly concentrated.** Counting all observed clauses, the top 10% of providers hold 40%, which looks fairly even, but only because GAIA tags are spread across everyone. Counting direct-evidence clauses, the top 1% hold 23% and the top 10% hold 85% (Gini 0.90); 84% of providers hold none. Deal history is more extreme: 196 providers (4.2%) have any recorded deal, and the top 1% hold 84% of all deals.

## How much of each evaluation result is data coverage

### Held-out deals: mostly coverage, with a real pipeline effect in the middle

![Held-out recall by coverage](img/coverage_heldout_recall.png)

Coverage here is measured in the evaluation copy of the database, which is what the pipeline actually saw (the held-out deals and their derived clauses removed).

| True investor's direct fields | Deals / investors | `full` top 50 | `rules_only` top 50 | `popularity_country` top 50 | `full` top 10 |
|---|---|---|---|---|---|
| 0 | 56 / 43 | 4% | 2% | 0% | 0% |
| 1 | 30 / 17 | 7% | 10% | 3% | 0% |
| 2 | 60 / 35 | 40% | 35% | 25% | 0% |
| 3 | 89 / 45 | 79% | 63% | 26% | 10% |
| 4 to 6 | 94 / 44 | 78% | 73% | 59% | 36% |

What this shows:

- **A quarter of the test cannot be passed by any evidence-based system.** For 86 deals (26%) the true investor has at most one field of direct evidence once its held-out deals are removed. All three systems put almost none of them in the top 50. These 86 deals account for 82 of `full`'s 158 misses at top 50 (52%). On the 243 deals whose investor has two or more direct fields, `full`'s top-50 recall is about 69%, not 52%. That half of the headline miss rate is a statement about the data, not the pipeline.
- **The relationship is strong and survives the obvious confounds.** Spearman correlation between direct fields and `full`'s rank is −0.70 (95% interval −0.77 to −0.60, bootstrapped over investors, since each investor contributes up to three deals). Among the 205 deals whose investor has no other recorded deal, it is −0.72, so it is not just "investors with more deals rank higher". In a regression of log rank on direct fields, adding the deals left and the deal source as controls shrinks the effect only from −0.74 to −0.59 per field (each extra field roughly halves the rank). As a sanity check, the same controls make the effect vanish for the popularity lookup (−0.66 to −0.10), which uses only deal counts.
- **A possible label leak does not explain it.** In 54 deals, a desk-research quote for the true investor names the held-out counterparty: the dossier text the LLM read describes the very deal that was held out. Those deals are easier (`full` top 50: 67% against 49%), which flatters the overall number a little, but the coverage relationship is the same without them (−0.72, n = 275).
- **The pipeline matters where coverage is middling.** At 2 to 3 direct fields `full` beats the SQL pass by 5 to 16 points and the popularity lookup by 15 to 53 points at top 50. This is the solver stage and the missing-data policy doing their job: these investors are documented but have no deals left, so the lookup cannot see them. At 4 to 6 fields the lookup wins the top 10 (48% against 36%), because these are mostly frequent investors with deals left (median 3) and 26% are DFI disclosures.

The honest summary: coverage explains the floor (the 26% no system finds) and much of the ordering among the rest. The ranking rewards documentation by design, so "coverage" and "the pipeline" are not separable here. What the data does show is that the pipeline adds most for investors that are documented but have no deal history, and nothing for those that are not documented.

### Web enrichment: the even-coverage problem, measured

![Enrichment effect](img/coverage_enrichment_effect.png)

Comparing the first run (before enrichment) with the second run on the same 329 deals:

| True investor | Deals / investors | `full` top 50, before → after | Median rank | Better / worse |
|---|---|---|---|---|
| enriched | 73 / 34 | 79% → 88% | 14 → 11 | 25 / 24 |
| not enriched, 2+ direct fields | 171 / 91 | 70% → 60% | 32 → 41 | 2 / 161 |
| not enriched, 0 to 1 direct fields | 85 / 59 | 8% → 5% | 999 → 999 | 0 / 37 |

Enrichment went importance-first: 157 of the 162 institutions researched were bilateral DFIs, MDBs and guarantors, and those three categories hold 123 of the 127 institutions that gained clauses. 150 of the 184 held-out investors were not researched. The damage fell on the middle group: documented local banks, NBFIs and corporates, which lost ten points of top-50 recall because enriched DFIs moved above them. The `rules_only` pattern is the same (54% → 49% for the middle group). This is not an effect of the solver; it is what happens when a ranking that rewards evidence is fed evidence for one group only.

### Case studies: the long tail is invisible

![Case-study grades](img/coverage_casestudy.png)

All 70 providers that any system put in a top 10 across the 11 slots have at least two direct fields; 140 of the 192 graded pairs are web-enriched institutions. Mean grade is flat or slightly lower with more coverage (2.00, n = 9; 2.00, n = 45; 1.79, n = 138; Spearman −0.04). The four systems pick providers with nearly the same coverage (4.26 to 4.53 direct fields, 73% to 85% enriched, against 0.42 and 2.7% across the database). So:

- The LLM judge's lead in the case studies is **not** explained by it choosing better-documented providers; its picks are, if anything, slightly less documented than `rules_only`'s.
- The case studies say nothing about the 84% of providers with no direct evidence. None of them appears in any system's top 10, so we cannot tell whether they would have been good suggestions. Precision@10 is measured only on the documented head.

### Restriction test, grounding and consistency: not coverage-limited, but narrow

The restriction test uses the 34 providers that have a checkable restriction, mean 3.2 direct fields, 24 of them enriched. The solver's 65 of 65 is a property of the solver, not the data, but it holds over 1% of providers, because only 39 providers have a restriction on a field the solver can check. Grounding is high at every coverage level that appears (92% to 97% of claims supported for `full`), on small cells. Consistency depends on the intake, not on provider data.

## Do we need more enrichment?

Yes, but a different kind. More DFI and MDB research would deepen the gap that already cost ten points of recall. The aim of the next pass should be to raise the floor, not the ceiling: get every provider that the evaluations and the analyst are likely to see to at least two or three direct fields, and fill ticket, tenor and currency where a provider is already documented. At the last pass's cost (about USD 46 for 162 institutions, roughly USD 0.30 each), the first three priorities below cost around USD 250.

Prioritised targets (all exclude the 162 already researched; the named list is in `data/private/coverage/enrichment_targets.csv`):

| Priority | Who | How many | Main categories | Main markets | Fields to look for |
|---|---|---|---|---|---|
| 1 | Providers in the held-out or case-study evaluations, not yet researched | 152 (119 with a website) | strategic corporates 37, domestic banks 33, NBFIs 25, funds 20, MFIs 15 | Bangladesh 28, Philippines 25, Vietnam 22, Pakistan 20, Thailand 19, Japan 18 | ticket (143 lack it), tenor (135), currency (130), sector (61) |
| 2 | Focus cohort, 0 or 1 direct fields | 355 (235 with a website) | NBFIs 68, rural banks 59, domestic banks 58, strategic corporates 49, insurers 40, MFIs 27 | Pakistan 63, Philippines 60, Thailand 46, Indonesia 41, Japan 35, Vietnam 29 | all six; geography, instrument and sector first (5.5 of the ranking's 7.5 weight) |
| 3 | Focus cohort, 2 or 3 direct fields | 298 | NBFIs 129, domestic banks 53, strategic corporates 45 | Indonesia 123 | ticket, tenor, currency |
| 4 | Outside the focus cohort, with GAIA text the LLM extraction never read | 2,848 | funds, insurers, NBFIs, domestic banks | all | cheap first step: run the existing extraction over the description and mandate text (it covered only the 939 focus providers, at about USD 12) before any web search |

Why this order: priority 1 makes the evaluation fair, by giving the investors it tests the same depth of evidence as the DFIs they compete with; without it, any future ranking change is measured mostly on how well it handles documentation gaps. Priority 2 removes the "invisible to everyone" tier among providers the project actually cares about, and is weighted toward Pakistan, the Philippines and East Africa, where coverage is thinnest. Priority 3 fills the fields the solver needs for restrictions; ticket and tenor are where the stated limits live. Pension funds, sovereign funds and family offices (256 providers, none documented) can wait unless a deal type calls for them.

Two cautions. First, web research on a held-out investor will often find the held-out deal itself (a press release, a DFI disclosure), which leaks the label. Either drop findings that name a held-out counterparty or draw a fresh hold-out after enriching. Second, even-coverage enrichment can only reach a few hundred institutions; the 3,700 providers in tier D will stay thin. The ranking should therefore also stop rewarding documentation volume as such, for example by capping the evidence credit per field or comparing providers only on fields where both have evidence. That change is outside the scope of this note, but enrichment alone will not remove the bias.
