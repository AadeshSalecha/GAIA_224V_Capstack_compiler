# fin(VERDICT + SatIR): Solver-Backed Matching of Climate-Finance Deals to Capital Providers

CS224V (Agentic AI), Stanford, Fall 2026. Final project report.
Code: <https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler> (private). Extended version with the full data model: [REPORT.md](REPORT.md). Full evaluation tables: [09_evaluation.md](09_evaluation.md).

## Abstract

Assembling the capital stack for a climate asset means finding, for each layer of financing (senior debt, mezzanine, equity, guarantee), institutions whose mandates allow them to fill it. The evidence for those mandates is sparse, uneven and buried in documents. We present **fin(VERDICT + SatIR)**, a system that adapts two clinical-trial matching methods to this domain:
- A **SatIR** stage compiles eligibility into a high-recall SQL pass over a knowledge base of typed mandate clauses.
- A **VERDICT** stage has an LLM only translate the deal brief, while an SMT solver (Z3 with MaxSMT) decides eligibility and explains it with assumptions and counterfactual "fits if…" conditions.

We extend both methods for noisy, incomplete mandate data:
- extracted restrictions eliminate a provider only after a person validates them;
- missing information is reported as an assumption, never a rejection;
- limits can apply to one capital-stack slot;
- deal facts are soft constraints and restrictions hard.

On 161 held-out past financings, the SatIR stage never eliminated the true investor, and fin(VERDICT + SatIR) ranked it in the top 10 for 41% of deals. That beats the SatIR shortlist alone (29%), a country deal-count lookup (36%), and, on the subsets they answered, four LLM baselines. Treating missing data as a rejection would have discarded 34% of true investors. In a restriction stress test the solver rejected 97 of 97 violations, naming the violated fact each time. A blind GPT grader found its rationales the best grounded (94% of claims supported, none contradicted), but rated an LLM re-ranker's and an LLM agent's top-10 lists as more plausible. This points to a hybrid in which the solver decides membership and an LLM orders the eligible top.

---

## 1. Introduction

A fleet of electric scooters, a portfolio of rooftop solar systems or a battery-swapping network is typically financed by a **capital stack**: senior debt repaid first, subordinated (mezzanine) debt after it, equity last, and often a guarantee from a third party. For each layer, a deal team needs institutions that can and might fill it: banks, funds, insurers, guarantors and development finance institutions (DFIs) such as the IFC or FMO. Each institution has a **mandate**: the countries, sectors and instruments it covers, its ticket (amount per deal), its tenor (years) and the currencies it lends in. Today this matching is done from memory, spreadsheets and calls.

The task is hard for four reasons:
1. **Missing data is the norm.** In our knowledge base, ticket, tenor and currency each have direct evidence for fewer than 4% of providers.
2. **Evidence is uneven.** A large DFI has hundreds of disclosed deals; a provincial bank has a name and a model's guess at its sectors.
3. **The facts that rule a provider out are sentences in documents.** For example, "ASEAN+3 companies only" or "Fund resources will not be invested as equity".
4. **Analysts need reasons they can check** before weeks of outreach.

These are the properties of clinical-trial matching (sparse records, free-text criteria, auditable decisions), with provider in place of trial and deal in place of patient.

**Contributions.**
1. **The fin(VERDICT + SatIR) system.** It maps SatIR's high-recall constraint retrieval and VERDICT's solver-decided, counterfactual verdicts onto capital-provider matching. It runs end to end from a pasted brief to a per-slot ranked list with evidence, assumptions and "fits if…" conditions.
2. **Domain extensions to both methods:** a validation gate on extracted restrictions, a missing-data policy that reports unknowns as assumptions, slot-scoped limits, and a MaxSMT formulation in which deal facts are soft.
3. **An evaluation with no expert-labelled ground truth.** It has five tests (held-out financings, a restriction stress test, consistency, blind-graded case studies and rationale grounding) and four LLM baselines, graded by a model from a different family than the system's.

---

## 2. Background

**SatIR** (<https://arxiv.org/abs/2604.08849>) casts clinical-trial retrieval as constraint satisfaction. Eligibility criteria are compiled into structured constraints, and a SQL pass returns every trial whose constraints the patient does not contradict. Criteria that cannot be translated are dropped rather than guessed, so the pass favours recall and leaves precision to later stages.

**VERDICT** (<https://arxiv.org/abs/2609.03366>) makes the per-trial decision accountable:
- An LLM only translates criteria and patient facts into logic, and an SMT solver decides.
- Each condition is observed, imputed or unresolved, so the decision states its assumptions.
- MaxSMT finds the smallest set of facts whose change flips the decision.

The rationale is therefore faithful by construction and the decision repeatable.

---

## 3. Data

### 3.1 The knowledge base

The pipeline runs over a Postgres knowledge base derived from **GAIA**, Hyfin's research database of capital providers for climate assets in eleven Asian and East African markets plus a global layer. GAIA was assembled by agents that discovered and scraped official public registers in each market (bank, cooperative and microfinance registries). It merges these with public datasets (DFI project disclosures, member directories such as AVPN and Convergence, sovereign-fund and market-intelligence lists) and with Hyfin's proprietary research dossiers and investor interviews.

From it we use **4,667 capital providers**, whose mandates are stored as about **31,400 typed clauses**. Clauses come from five kinds of source:
- GAIA's structured fields and model tags;
- regulatory rules;
- 1,252 recorded past deals (933 public DFI disclosures from 12 DFIs, 319 transactions from proprietary dossiers);
- interviews;
- the institutions' own published mandate documents.

**Coverage is very uneven.** 82% of providers have no direct evidence on any field the solver checks; 3.6% have four or more. Development banks, DFIs and guarantors are well documented, while funds, insurers and pension funds are known mostly by name and category.

### 3.2 The clause model

Each clause is one typed condition on one provider. A selection of CGIF's 34 (CGIF is a regional bond guarantor):

| field | polarity | value | slot | state | confidence | quote |
|---|---|---|---|---|---|---|
| geography | only | ASEAN+3 | | observed | medium | "Issuer eligibility — ASEAN+3 Company with acceptable credit profile to CGIF" |
| ticket_usd | only | ≤ 231.6M | guarantee | observed | medium | "Size — Up to USD231.6 million per Issuer" |
| tenor_years | only | ≤ 15 | guarantee | observed | medium | "Tenor — Up to 10 years (15 years subject to credit quality and justification)" |
| geography | allows | Vietnam | | observed | medium | "3 recorded deal(s) in Vietnam, 2010" |

- **Polarity** separates evidence of fit (`allows`, which never rules anyone out) from restrictions (`only`, `excludes`).
- **State** carries VERDICT's distinction: `observed` versus `imputed`, a category default reported as an assumption. A field with no clause is unresolved.
- **Confidence** reflects the source and affects ranking, never eligibility.
- **Slot** scopes a limit to one instrument.
- **Validated by** records whether a person has confirmed a restriction.

Every clause keeps the verbatim quote it was typed from. Values come from a 73-term hierarchical vocabulary (Vietnam ⊂ ASEAN ⊂ ASEAN+3 ⊂ Asia ⊂ emerging markets), and a clause value matches a deal value when it equals or contains it. The knowledge base holds 227 observed restrictions, 57 of them on fields the solver can check, and none is yet validated.

### 3.3 Evaluation data

**Held-out financings.** The main test uses real past deals: a financing, its country, instrument and amount, and the investor that provided it. We hold out 161 deals from 64 investors (at most five per investor): 50 public DFI disclosures and 111 proprietary dossier transactions. Each is removed from a copy of the knowledge base together with every clause derived from it. Two examples:

| | Source | What the system sees | Hidden answer | Rank of the answer: fin(VERDICT + SatIR) / SatIR shortlist / country lookup |
|---|---|---|---|---|
| A | Public DFI disclosure (2025) | Senior debt, about USD 25M, Bangladesh | Norfund (lending to Mutual Trust Bank) | 5 / 5 / 3 |
| B | Proprietary dossier (2024) | Debt, about USD 150M, Vietnam | AIIB (lending to VPBank) | 39 / 203 / not found |

Deal A is typical of DFI disclosures: the investor has other recorded deals in the country, so even a lookup finds it. Deal B is typical of the harder dossier deals. The investor has no other recorded deal in Vietnam, so the lookup cannot see it, and only its mandate evidence brings it into range.

**Data-room briefs.** Seven real data rooms (two-wheeler, bus and battery-swap fleets, solar portfolios, mini-grids) were condensed into briefs with 11 capital-stack slots in total. They are used for blind-graded case studies and for consistency tests.

---

## 4. Method

```mermaid
flowchart LR
  KB[("Mandate knowledge base<br/>typed clauses with quote,<br/>confidence, validation")]
  I["Deal brief"] --> J["Intake (LLM)<br/>VERDICT translator:<br/>brief → typed deal facts,<br/>each tied to a span;<br/>unstated → unresolved"]
  J --> K["SatIR shortlist (SQL)<br/>per slot: keep every provider<br/>no validated restriction rules out;<br/>order by supporting evidence"]
  KB --> K
  K --> S["Top 300 per slot"]
  S --> L["VERDICT stage (Z3 MaxSMT)<br/>restrictions hard, deal facts soft;<br/>verdict, assumptions,<br/>pivotal 'fits if…' facts"]
  KB --> L
  L --> M["Rank and explain<br/>verdict tier, unproven fit;<br/>rationale from the solver trace"]
  M --> O["Analyst view"]
```

*Figure 1. fin(VERDICT + SatIR). The only LLM calls at query time are the intake and the prose rationales; every eligibility decision is made by SQL and Z3.*

### 4.1 Intake

An LLM reads the brief into typed deal facts: country and sectors for the whole deal, and per slot the instrument, ticket, tenor and currency. Each fact must quote the span of the brief it came from. A fact the brief does not state is `unresolved` and constrains nothing.

### 4.2 SatIR shortlist

For each slot, one SQL query over the clause table keeps every provider that no validated restriction rules out. Hierarchical matches use a closure table of the vocabulary. The survivors are ordered by observed supporting evidence, and the top 300 per slot go to the solver.

**How we extend SatIR:**
- **A validation gate.** SatIR applies every translated constraint. Extracted mandate restrictions are far noisier than trial registries (section 5.5 finds a third of them wrong), so a typed restriction only makes a provider `inconclusive` until a person validates it, and only validated restrictions eliminate in this pass.
- **Missing data never eliminates.** An unstated deal fact constrains nothing, and an empty provider field is unresolved. Geography and instrument are never hard filters on their own, since where an institution is filed is not where it invests.
- **Ordering inside the pass.** SatIR leaves ranking to later stages. Here the pass orders survivors by evidence because the solver judges only the top of the list. Judging every provider changes recall by under 2 points (Appendix B).
- **Slot-scoped limits.** A clause can apply to one instrument, so one provider can be eligible for the guarantee slot and not the equity slot.

### 4.3 VERDICT stage

For each shortlisted provider and slot:
1. **Encode.** Each stated deal fact becomes a soft constraint, and each observed restriction applying to the slot becomes a hard constraint.
2. **Solve.** Z3's MaxSMT keeps as many deal facts as possible; the facts it must drop are the **pivotal conditions**.
3. **Solve twice.** Validated restrictions only (a violation means `ineligible`), then, if nothing is violated, all observed restrictions (a violation means `inconclusive`).
4. **Report.** Unknown provider fields and imputed defaults are listed as assumptions.

Encoding details are in Appendix C.

**Example.** CGIF, for a USD 10M guarantee in Pakistan with tenor and currency unstated:
- **Verdict.** The `only ASEAN+3` clause cannot hold together with "geography = Pakistan", so that fact is pivotal. The verdict is `inconclusive` (the clause is unvalidated), with *"fits if the geography were within ASEAN+3 (the deal says Pakistan)"*.
- **Assumptions.** The unstated tenor and currency constrain nothing, but appear as things to check: *"The brief does not state the tenor; this provider's mandate says: only at most 15 years."*
- **Counterfactuals.** Changing the deal to Vietnam, 7 years, VND gives `eligible`. Pakistan, USD 300M, 18 years gives three pivotal conditions, and undoing them flips the verdict.

**How we extend VERDICT:**
- **Mandates are translated once, with quotes.** VERDICT translates criteria per query. Here they are stored as clauses with the sentence they came from, so a person validates a clause once and every later query benefits. Only the deal is translated at query time.
- **Deal facts are soft, restrictions hard.** Instead of "which criteria does the patient fail", the solver answers "what is the fewest deal facts that must change for this provider's limits to hold". That reads naturally to a deal team: "fits if the ticket were at most $231.6M".
- **Two tiers of hard constraint**, validated and unvalidated, so an unchecked extraction can never yield `ineligible`.
- **Ranking on top of the verdict.** A slot typically has hundreds of eligible providers, where a trial search mostly filters.

### 4.4 Ranking and explanation

Within each verdict tier, providers are ordered by how much of the deal's stated facts their observed evidence supports, weighted by field importance and evidence confidence, with a small prior for recorded deals in the country (exact weights in Appendix A). Every result has a template rationale from the solver trace, and the top 8 per slot get a prose rationale an LLM writes from that trace only. The analyst view (Figure 2) shows each fact's support, every assumption, and a button to validate a restriction.

![Analyst view](img/ui_overview.png)

*Figure 2. The analyst view: deal facts with their spans, one tab per slot, verdict and fit-by-field chips per provider.*

---

## 5. Experiments

### 5.1 Systems and grading

| System | Description |
|---|---|
| **fin(VERDICT + SatIR)** | The full system (section 4). |
| **SatIR shortlist** | The SatIR pass's own ordering, without the solver. |
| **Country deal-count lookup** | Providers with the most recorded deals in the deal's country. No mandate knowledge. |
| **LLM re-ranker (SatIR top 20)** | An LLM reads the full mandate record of each of the SatIR shortlist's top 20 and re-orders them. |
| **RAG (mandates + descriptions)** | Retrieves the 100 providers whose descriptions and mandate text are nearest the deal in embedding space; an LLM re-orders the top 50. |
| **LLM + web search** | An LLM with web search and no knowledge base; named institutions are matched to providers. |
| **LLM + web search + DB (via SQL)** | An LLM agent with read-only SQL on the knowledge base and web search. |

The system and all LLM baselines use Claude. To avoid a model grading its own family, all plausibility and grounding grades come from a separate **GPT grader** (GPT-6 Luna), blind to which system proposed what. The LLM baselines ran on samples of 15 to 30 deals (Appendix D).

### 5.2 Held-out financings

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did it?

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| Country deal-count lookup | 26.7% | 36.0% | 40.4% | 40.4% | 40.4% |
| SatIR shortlist | 20.5% | 28.6% | 45.3% | 65.2% | 74.5% |
| **fin(VERDICT + SatIR)** | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |

![Recall on held-out deals](img/chart_recall_heldout.png)

*Figure 3. Share of deals with the true investor in the top k. Right: the 15 deals every LLM baseline answered; these baselines return at most 20 to 25 providers.*

- **Recall.** The SatIR stage kept the true investor in 161 of 161 deals.
- **The VERDICT stage improves ranking at every depth,** by 5 to 12 points over the SatIR shortlist.
- **Gains are largest where deal history runs out.** For the 96 deals whose investor has fewer than ten recorded deals, fin(VERDICT + SatIR) finds 53% in the top 50 against 8% for the lookup, which cannot see an investor with no other deal in the country (deal B in section 3.3).
- **No LLM baseline finds the investor more often** on the 15 deals all answered: fin(VERDICT + SatIR) 73% in the top 10, LLM + web search + DB 73%, the LLM re-ranker 67%, LLM + web search 27%, RAG 7%.
  - RAG's curve is flat because the investor was retrieved at all in only 3 of its 30 deals: a three-fact deal query is not close in embedding space to the right institution's description.
  - The agent's curve plateaus after k = 10 because it either names the investor near the top (every hit was at rank 8 or better) or not at all. Its hits are mostly deals where the text it read named the deal (see below), so its figure is an upper bound.
- **Leakage.** Leakage was checked for every LLM baseline: the leak flag marks a deal when text the system read names the true investor together with the deal's counterparty or amount. It fired for 9 of the agent's 15 deals, 1 of RAG's 30, and none for the web-only baseline or the re-ranker. The agent's 9 came almost entirely from its SQL queries, not the web: the knowledge-base copy still holds descriptive text that mentions some held-out deals, and every database-backed system, fin(VERDICT + SatIR) included, reads the same copy. The comparison is therefore like for like: fin(VERDICT + SatIR) also ranks all 9 flagged deals in its top 10, and on the 6 clean deals both find 2.

**Graded top 10.** One known investor per deal undercounts good answers, so the GPT grader also graded every provider in each held-out top 10 for plausibility (0 to 3). On the 15 shared deals, nDCG@10 was:

| LLM + web + DB | LLM re-ranker | LLM + web search | **fin(VERDICT + SatIR)** | SatIR shortlist | Country lookup | RAG |
|---|---|---|---|---|---|---|
| 0.76 | 0.72 | 0.70 | 0.66 | 0.64 | 0.59 | 0.59 |

The LLM systems' lists read as more plausible, although fin(VERDICT + SatIR) finds the historical investor as often. As a sanity check, the grader gave the true investor grade 2 or 3 in 23 of 24 cases.

### 5.3 Missing data as an assumption

Under the strict reading, where any provider field without observed evidence counts against eligibility, 52 of the 151 true investors that reached the solver (34%) come out `ineligible`. With the missing-data policy, none do. This is the single largest effect in the evaluation.

![Missing-data policy](img/chart_missing_policy.png)

*Figure 4. True investors judged ineligible, with and without the missing-data policy.*

### 5.4 Consistency

On three real briefs rerun on identical input, fin(VERDICT + SatIR) returned the same top 10 and the same verdicts every time. Everything after the intake is deterministic. The LLM re-ranker changed its verdict for about one provider in ten (top-10 Jaccard 0.80). We also reworded each brief twice; in our offline run all wordings of a brief were parsed by one agent in one batch, so this did not measure the intake's own variance (Appendix D).

![Consistency](img/chart_consistency.png)

*Figure 5. Consistency under rerun and paraphrase.*

### 5.5 Restriction stress test

**Question.** When a deal breaks a recorded restriction, is it rejected, and is a compliant deal left alone?

**Method.** For each checkable restriction we built a control deal satisfying all of the provider's restrictions, plus violating deals that differ from it in exactly one fact. This gave 58 restrictions at 47 providers, with 58 control and 97 violating deals; restrictions were treated as correct for the test.

| | VERDICT stage (Z3) | SatIR shortlist (SQL) | LLM re-ranker |
|---|---|---|---|
| Violating deals rejected | 97 / 97 | 97 / 97 | 84 / 97 (13 inconclusive) |
| Controls accepted | 58 / 58 | 58 / 58 | 57 / 58 |
| Pivotal condition names the changed fact | 97 / 97 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

*Figure 6. Violating deals rejected and controls accepted.*

The solver is exact, and its counterfactual names the changed fact every time: VERDICT's faithfulness property, checked at scale.

We then had an independent agent check 60 restrictions against the institutions' current documents: 16 were right, 21 wrong and 19 partly right. Most errors were one product's terms recorded as an institution-wide rule. The solver's exactness is therefore faithfulness to its clauses, not correctness about the world. This is what the validation gate of section 4.2 is for: trusting unvalidated restrictions would reject providers for limits they do not have.

### 5.6 Data-room case studies

**Question.** On real briefs, are the top 10s plausible?

**Method.** Each system's top 10 for the 11 slots was pooled (360 provider-slot pairs) and graded 0 to 3 by the GPT grader.

| System | Mean grade | Share graded 2 or 3 | nDCG@10 |
|---|---|---|---|
| LLM + web search + DB (via SQL) | **2.15** | **0.81** | **0.68** |
| LLM re-ranker (SatIR top 20) | 2.06 | 0.77 | 0.67 |
| **fin(VERDICT + SatIR)** | 1.90 | 0.67 | 0.60 |
| LLM + web search | 1.95 | 0.75 | 0.59 |
| SatIR shortlist | 1.83 | 0.63 | 0.55 |
| RAG (mandates + descriptions) | 1.60 | 0.52 | 0.47 |

![Case studies](img/chart_casestudy.png)

*Figure 7. Precision@10 and nDCG@10 on 11 slots, GPT grader.*

fin(VERDICT + SatIR) improves on the SatIR shortlist and on RAG, but trails the LLM re-ranker and the agent. The re-ranker reorders the same 20 providers the SatIR shortlist found, so its lead is in ordering. It weighs soft signals, such as an institution's known appetite or its size against the deal, that an evidence-weighted ordering does not. The gap is not explained by the agent choosing better-documented providers: its picks have less direct evidence (3.6 against 4.6 fields) and are still graded higher.

### 5.7 Grounding of rationales

**Question.** Is every claim in a written rationale supported by the evidence its writer had (the solver trace, the mandate record, the retrieved documents, or the search and SQL excerpts)?

| System | Claims | Supported | Contradicted | Fully supported (of 88) |
|---|---|---|---|---|
| **fin(VERDICT + SatIR)** | 624 | **93.9%** | **0** | **57** |
| LLM re-ranker (SatIR top 20) | 494 | 81.2% | 9 | 30 |
| RAG (mandates + descriptions) | 265 | 80.4% | 3 | 52 |
| LLM + web search + DB (via SQL) | 371 | 68.5% | 5 | 25 |
| LLM + web search | 226 | 52.2% | 3 | 28 |

![Grounding](img/chart_grounding.png)

*Figure 8. Grounding of rationales, GPT grader.*

Rationales written from the solver trace make the most claims and the most supported ones, and none is contradicted. The LLM re-ranker reads the same records but adds what it knows, and nine of its claims contradicted them.

### 5.8 Cost

After the intake, fin(VERDICT + SatIR) takes 0.3 seconds per slot and judges 300 providers. The LLM re-ranker needs 20 model calls per slot to judge 20.

---

## 6. Discussion

**Where the complexity pays off.** The SatIR and VERDICT stages deliver guarantees an LLM pipeline does not:
- **Total recall:** no true investor dropped in 161 deals, and none can be until a person validates a restriction.
- **A missing-data policy that matters:** a strict reading discards a third of true investors.
- **Exact and repeatable verdicts** with faithful counterfactuals (97 of 97).
- **The best-grounded explanations:** 94% of claims supported, none contradicted.

Unlike lookups, the system also ranks well exactly where deal history is thin.

**Where it does not.** Ordering the top of the list is the weak part. An LLM that reads the records orders it more plausibly to a blind grader, because the hand-weighted ordering measures documented fit, and documentation is not appetite. The solver is also only as right as its restrictions, which is why the validation gate matters.

**Design implication.** The parts are complementary:
- The SatIR and VERDICT stages should decide who is eligible, apply validated limits exactly, and state assumptions and counterfactuals.
- An LLM, given the solver's trace, should re-order the eligible top 20 to 50 per slot, where the grading shows it adds plausibility. Feeding it the trace keeps its rationale grounded, where the stand-alone re-ranker was not.

## 7. Limitations

- **Silver labels.** Held-out deals have one known investor each; the graded test only partly offsets this.
- **One model grader.** Plausibility and grounding rest on one GPT model, with no human grading or preference test yet.
- **Small samples.** LLM baselines ran on 15 to 30 deals, and some agent hits coincide with text naming the deal.
- **Unvalidated restrictions.** No restriction is validated by a person yet, so no real deal has produced an `ineligible` verdict.
- **Untuned ranking.** The ranking weights were set by hand.

## 8. Conclusion

Adapting SatIR and VERDICT from clinical trials to climate finance gives a matching system whose eligibility decisions are high-recall, exact, repeatable and explained in checkable terms, with missing data surfaced rather than punished. Its evidence-weighted ordering of the eligible top is less plausible than an LLM's. Our next step is the hybrid this evaluation points to: an LLM re-ranker over the solver's eligible list, given the solver's trace, evaluated on a fresh held-out split and with analysts.

## AI declaration

We used Claude (Anthropic), through Claude Code, throughout the project:

- **Implementation.** It wrote most of the code: the SatIR pass, the Z3 encoding, the intake and rationale prompts, the web app and the 13 solver tests. We specified the design and reviewed the code.
- **Knowledge-base tooling.** It wrote the scripts that turn source text into typed clauses with verbatim-quote checks, and ran the LLM extraction under those checks.
- **Evaluation.** It designed and built the five tests, the four LLM baselines, and an offline harness through which Claude subagents answered the baselines' model calls when API credit ran out.
- **System components.** Claude models are the system's intake and rationale writer and the model behind every LLM baseline, which is why grading went to a different model family.
- **Independent checks.** A separate agent audited the checkable restrictions; OpenAI's GPT-6 Luna, through Codex, did the blind grading.
- **Analysis and writing.** It computed the results, drew the figures and drafted this report, which we edited.
- **Engineering.** It debugged the database, the solver threading and the cloud setup.

## References

- SatIR: <https://arxiv.org/abs/2604.08849>
- VERDICT: <https://arxiv.org/abs/2609.03366>

---

## Appendix A. Ranking details

Within a verdict tier, each stated deal field adds `w_field × (1 − w_evidence)` to a provider's rank burden (lower ranks first):
- **Field weights:** geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5.
- **Evidence weights:** 0 for nothing known, 0.15 for a category default, 0.35, 0.6 or 0.8 for low, medium or high confidence observed evidence, and 1 for a validated clause.
- **Broader matches count slightly less.** A match through a broader term (for example "emerging markets" for a Vietnam deal) is discounted a little.
- **Deal-count prior.** The burden is reduced by `1.6 × log2(1 + n)`, where n is the provider's recorded deals in the deal's country with a compatible instrument.

Analysts can change every weight in the interface and re-rank without a new search.

![Deal-count prior](img/chart_dealcount.png)

*Figure A1. Held-out recall as the deal-count prior's weight grows. The prior re-orders the top 10 (top-5 recall 23.0% at weight 0.05, 28.0% at 1.6) and leaves the top 50 unchanged. It favours incumbents, which helps when the question is "who will most likely say yes" and hurts when it is "who have we not thought of".*

## Appendix B. Ablations

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| fin(VERDICT + SatIR) | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| Solver on every provider, not the top 300 | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| Unvalidated restrictions eliminate | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| Missing data counts against a provider | 23.6% | 33.5% | 44.7% | 68.3% | 85.1% |

- **Running the solver on every provider changes nothing** up to the top 100, so the 300-provider cut is safe.
- **Trusting unvalidated restrictions changes nothing here,** because no checkable restriction touches these deals. Section 5.5 tests that case directly.
- **The missing-data ablation** is the only one with an effect (section 5.3).

## Appendix C. Solver encoding

For one provider and one slot (`capstack/verdict.py`):
- **Variables.** Set-valued deal fields (geography, sector, instrument, currency) are Z3 integers equal to a vocabulary index; range fields (ticket, tenor) are reals.
- **Set restrictions.** `only` requires the value to be an allowed term, or an ancestor or descendant of one; `excludes` forbids a term and its descendants.
- **Range restrictions.** Several `only` ranges on one field are alternatives (providers state different limits for different products); `excludes` ranges are forbidden.
- **Optimisation.** `z3.Optimize` maximises the number of deal facts kept.

The 13 unit tests check:
- hierarchical matching;
- that an unvalidated restriction yields `inconclusive`, never `ineligible`;
- that unstated deal facts never conflict;
- slot scoping;
- the observed/imputed distinction in ranking;
- the ablation switches;
- the ranking weights.

## Appendix D. How the baselines were run

- **LLM re-ranker.** It gets each candidate's complete mandate record: clauses, quotes, description and deals.
- **RAG.** It embeds provider descriptions and mandate text with a sentence-transformer, retrieves 100 providers, and has the LLM re-order the top 50.
- **LLM + web search.** It is allowed 5 searches and 3 page fetches per task.
- **LLM + web search + DB.** It is allowed 12 read-only SQL queries through a logging wrapper that blocks the tables holding dossier text, plus 5 web searches.

API credit ran out during the evaluation, so the model calls of all LLM baselines were answered by Claude subagents through an offline harness. Each call becomes a task file with its exact prompt and schema, and the harness validates each answer before scoring. This changes nothing in the prompts, but the model is not a pinned API version and tasks were answered in batches.

Samples were limited by worker cost:
- the LLM re-ranker on 20 held-out deals;
- RAG on 30;
- the web and agent baselines on 15;
- one LLM answer per stress-test deal;
- the case studies and consistency tests in full.

The GPT grader ran the same way: batches of up to 20 tasks, a fresh agent per batch, no web access. One side effect of batching: in the paraphrase test, the reworded versions of a brief were parsed by the same agent, which read identical facts from each, so that test says nothing about the intake's sensitivity to wording.
