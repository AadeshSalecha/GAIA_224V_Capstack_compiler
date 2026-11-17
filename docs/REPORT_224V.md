# fin: Solver-Backed Matching of Climate-Finance Deals to Capital Providers

CS224V (Agentic AI), Stanford, Fall 2026. Final project report.
Code: <https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler> (private). Extended version with the full data model: [REPORT.md](REPORT.md). Full evaluation tables: [09_evaluation.md](09_evaluation.md).

## Abstract

Assembling the capital stack for a climate asset means finding, for each layer of financing (senior debt, mezzanine, equity, guarantee), institutions whose mandates allow them to fill it. The evidence for those mandates is sparse, uneven and buried in documents. We present **fin** (*SatIR@300 → VERDICT*), a system that adapts two clinical-trial matching methods to this domain:
- A **SatIR** stage compiles eligibility into a high-recall SQL pass over a knowledge base of typed mandate clauses.
- A **VERDICT** stage has an LLM only translate the deal brief, while an SMT solver (Z3 with MaxSMT) decides eligibility and explains it with assumptions and counterfactual "fits if…" conditions.

We extend both methods for noisy, incomplete mandate data:
- extracted restrictions eliminate a provider only after a person validates them;
- missing information is reported as an assumption, never a rejection;
- limits can apply to one capital-stack slot;
- deal facts are soft constraints and restrictions hard.

On 161 held-out past financings, the SatIR stage never eliminated the true investor, and *SatIR@300 → VERDICT* ranked it in the top 10 for 41% of deals. That beats *SatIR only* (29%), a deal-count lookup (36%), and, on the subsets they answered, four LLM baselines. Treating missing data as a rejection would have discarded 34% of true investors. In a restriction stress test the solver rejected 97 of 97 violations, naming the violated fact each time. A blind GPT grader found its rationales the best grounded (94% of claims supported, none contradicted), but rated the top-10 lists of *SatIR@20 → LLM* and of an LLM agent as more plausible. This points to a hybrid in which the solver decides membership and an LLM orders the eligible top.

---

## 1. Introduction

A fleet of electric scooters, a portfolio of rooftop solar systems or a battery-swapping network is typically financed by a **capital stack**: senior debt repaid first, subordinated (mezzanine) debt after it, equity last, and often a guarantee from a third party. For each layer, a deal team needs institutions that can and might fill it: banks, funds, insurers, guarantors and development finance institutions (DFIs) such as the IFC or FMO. Each institution has a **mandate**: the countries, sectors and instruments it covers, its ticket (amount per deal), its tenor (years) and the currencies it lends in. Today this matching is done from memory, spreadsheets and calls.

The task is hard for four reasons:
1. **Missing data is the norm.** In our knowledge base, ticket, tenor and currency each have direct evidence for fewer than 4% of providers.
2. **Evidence is uneven.** A large DFI has hundreds of disclosed deals; a provincial bank has a name and a model's guess at its sectors.
3. **The facts that rule a provider out are sentences in documents.** For example, "ASEAN+3 companies only" or "Fund resources will not be invested as equity".
4. **Analysts need reasons they can check** before weeks of outreach.

Clinical-trial matching has the same problems (sparse records, free-text criteria, decisions that must be audited). Read provider for trial and deal for patient, and the methods carry over.

**Contributions.**
1. **The fin system (*SatIR@300 → VERDICT*).** It maps SatIR's high-recall constraint retrieval and VERDICT's solver-decided, counterfactual verdicts onto capital-provider matching. It runs end to end from a pasted brief to a per-slot ranked list with evidence, assumptions and "fits if…" conditions.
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

| | Source | What the system sees | Hidden answer | Rank of the answer: *SatIR@300 → VERDICT* / *SatIR only* / deal-count lookup |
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

*Figure 1. fin (*SatIR@300 → VERDICT*). The only LLM calls at query time are the intake and the prose rationales; every eligibility decision is made by SQL and Z3.*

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

Each system is named by its two stages, **candidates → ordering**; `@k` is how many candidates reach the second stage.

| System | Candidates come from | Ordered or decided by | SatIR shortlist | Knowledge base | Web |
|---|---|---|---|---|---|
| ***SatIR@300 → VERDICT*** (ours) | SatIR shortlist, top 300 | Z3 verdict, then evidence ranking | ✓ | ✓ | — |
| ***SatIR only*** | SatIR shortlist | SatIR's own evidence ordering | ✓ | ✓ | — |
| ***SatIR@20 → LLM*** | SatIR shortlist, top 20 | An LLM reads each provider's full mandate record and re-orders them | ✓ | ✓ | — |
| ***Embed@100 → LLM*** | Embedding retrieval over descriptions and mandate text, top 100 | An LLM re-orders the top 50 | — | ✓ (text only) | — |
| ***LLM agent (SQL + web)*** | The agent's own read-only SQL queries against the knowledge base | The agent itself | — | ✓ (its own queries) | ✓ |
| ***LLM + web*** | The model's knowledge and web search; named institutions are matched to providers | The LLM itself | — | — | ✓ |
| ***Deal-count lookup*** | Recorded deals in the deal's country | Deal count | — | ✓ (deals only) | — |

The three SatIR-based systems share the same candidate stage and differ only in what follows it. The comparison we care most about is ***SatIR@300 → VERDICT*** against ***SatIR@20 → LLM***, which puts the solver and an LLM on the same shortlist. The solver judges 300 candidates per slot and the LLM 20, so the LLM row cannot find an investor that SatIR ranks below 20.

The system and all LLM baselines use Claude. To avoid a model grading its own family, all plausibility and grounding grades come from a separate **GPT grader** (GPT-6 Luna), blind to which system proposed what. The LLM baselines ran on samples of 15 to 30 deals (Appendix D).

### 5.2 Held-out financings

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did it?

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| *Deal-count lookup* | 26.7% | 36.0% | 40.4% | 40.4% | 40.4% |
| *SatIR only* | 20.5% | 28.6% | 45.3% | 65.2% | 74.5% |
| ***SatIR@300 → VERDICT*** | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |

![Recall on held-out deals](img/paper_fig3_recall.png)

*Figure 3. Held-out recall@k on all 161 deals: the share of deals whose true investor is in the top k. Bands are 95% bootstrap intervals over deals (shown for the two SatIR-based systems). The LLM baselines ran on smaller subsets and are compared on their own deals in Figure 4(a).*

- **Recall.** The SatIR stage kept the true investor in 161 of 161 deals.
- **The VERDICT stage improves ranking at every depth,** by 5 to 12 points over *SatIR only*.
- **Gains are largest where deal history runs out.** For the 96 deals whose investor has fewer than ten recorded deals, *SatIR@300 → VERDICT* finds 53% in the top 50 against 8% for the lookup, which cannot see an investor with no other deal in the country (deal B in section 3.3).
- **No LLM baseline finds the investor more often.** On the 15 held-out deals every system answered (Figure 4a), recall@20 is 87% for *SatIR@300 → VERDICT*, *SatIR@20 → LLM* and *SatIR only*, 73% for *LLM agent (SQL + web)*, 33% for *LLM + web* and 7% for *Embed@100 → LLM*. At top 10 on those deals, ours and the agent both find 73% and *SatIR@20 → LLM* 67%. The intervals are wide at this sample size.
  - *Embed@100 → LLM* rarely finds the investor because it was retrieved at all in only 3 of 30 deals: a three-fact deal query is not close in embedding space to the right institution's description.
  - The agent either names the investor near the top (every hit was at rank 8 or better) or not at all. Its hits are mostly deals where the text it read named the deal (see below), so its figure is an upper bound.
- **Leakage.** Leakage was checked for every LLM baseline: the leak flag marks a deal when text the system read names the true investor together with the deal's counterparty or amount. It fired for 9 of the agent's 15 deals, 1 of *Embed@100 → LLM*'s 30, and none for *LLM + web* or *SatIR@20 → LLM*. The agent's 9 came almost entirely from its SQL queries, not the web: the knowledge-base copy still holds descriptive text that mentions some held-out deals, and every database-backed system, *SatIR@300 → VERDICT* included, reads the same copy. The comparison is therefore like for like: *SatIR@300 → VERDICT* also ranks all 9 flagged deals in its top 10, and on the 6 clean deals both find 2.

**Graded top 10.** One known investor per deal undercounts good answers, so the GPT grader also graded every provider in each held-out top 10 for plausibility (0 to 3). On the 15 deals every system answered (Figure 4b, upper markers), nDCG@10 is 0.76 for *LLM agent (SQL + web)*, 0.72 for *SatIR@20 → LLM*, 0.70 for *LLM + web*, 0.66 for *SatIR@300 → VERDICT*, 0.64 for *SatIR only* and 0.59 for *Embed@100 → LLM*, with overlapping intervals. The LLM systems' lists read as more plausible, although *SatIR@300 → VERDICT* finds the historical investor as often. As a sanity check, the grader gave the true investor grade 2 or 3 in 23 of 24 cases.

![Against the LLM baselines](img/paper_fig4_vs_llm.png)

*Figure 4. Against the LLM baselines on shared inputs; bars are 95% bootstrap intervals. (a) Held-out recall@20 on the 15 deals every system answered. (b) Plausibility of the top 10 graded blind by the GPT grader: upper marker, the same 15 held-out deals; lower ■, 11 data-room slots. (c) Share of claims in written rationales supported by the writer's evidence (88 rationales per system), with the number of contradicted claims.*

### 5.3 Missing data as an assumption

Under the strict reading, where any provider field without observed evidence counts against eligibility, 52 of the 151 true investors that reached the solver (34%) come out `ineligible`. With the missing-data policy, none do. This is the single largest effect in the evaluation.

### 5.4 Consistency

On three real briefs rerun on identical input, *SatIR@300 → VERDICT* returned the same top 10 and the same verdicts every time. Everything after the intake is deterministic. *SatIR@20 → LLM* changed its verdict for about one provider in ten (top-10 Jaccard 0.80). We also reworded each brief twice; in our offline run all wordings of a brief were parsed by one agent in one batch, so this did not measure the intake's own variance (Appendix D). Figure 5(b) shows every comparison.

### 5.5 Restriction stress test

**Question.** When a deal breaks a recorded restriction, is it rejected, and is a compliant deal left alone?

**Method.** For each checkable restriction we built a control deal satisfying all of the provider's restrictions, plus violating deals that differ from it in exactly one fact. This gave 58 restrictions at 47 providers, with 58 control and 97 violating deals; restrictions were treated as correct for the test.

| | VERDICT stage (Z3) | SatIR stage (SQL) | *SatIR@20 → LLM* |
|---|---|---|---|
| Violating deals rejected | 97 / 97 | 97 / 97 | 84 / 97 (13 inconclusive) |
| Controls accepted | 58 / 58 | 58 / 58 | 57 / 58 |
| Pivotal condition names the changed fact | 97 / 97 | n/a | n/a |

The solver is exact, and its counterfactual names the changed fact every time. That is VERDICT's faithfulness property, checked on 97 cases.

![Restrictions and consistency](img/paper_fig5_reliability.png)

*Figure 5. Our pipeline against the LLM baseline in the two tests where the LLM baseline was run. (a) Restriction stress test: each system's second stage judges the same 155 provider–deal pairs, SatIR → VERDICT with the Z3 solver (restrictions treated as validated) and SatIR → LLM with the LLM; share of violating deals rejected and of controls accepted, hatched segments inconclusive. Neither accepted a violation or rejected a control; the SatIR pass on its own also flagged all 97 violations. (b) Consistency on identical input, SatIR@300 → VERDICT against SatIR@20 → LLM: one marker per pair of runs (3 data-room briefs, 2 slots each; 3 reruns and 9 reworded-brief pairs, which in our run read identical facts), the mean as a bar. Ours is deterministic after the intake, so it would also agree perfectly if restricted to the same 20 candidates.*

We then had an independent agent check 60 restrictions against the institutions' current documents: 16 were right, 21 wrong and 19 partly right. Most errors were one product's terms recorded as an institution-wide rule. So the solver's 97 of 97 shows it follows its clauses. It does not show the clauses are true. The validation gate of section 4.2 exists for this reason: if unvalidated restrictions were trusted, providers would be rejected for limits they do not have.

### 5.6 Data-room case studies

**Question.** On real briefs, are the top 10s plausible?

**Method.** Each system's top 10 for the 11 slots was pooled (360 provider-slot pairs) and graded 0 to 3 by the GPT grader.

| System | Mean grade | Share graded 2 or 3 | nDCG@10 |
|---|---|---|---|
| *LLM agent (SQL + web)* | **2.15** | **0.81** | **0.68** |
| *SatIR@20 → LLM* | 2.06 | 0.77 | 0.67 |
| ***SatIR@300 → VERDICT*** | 1.90 | 0.67 | 0.60 |
| *LLM + web* | 1.95 | 0.75 | 0.59 |
| *SatIR only* | 1.83 | 0.63 | 0.55 |
| *Embed@100 → LLM* | 1.60 | 0.52 | 0.47 |

Figure 4(b), lower markers, shows the nDCG@10 values with intervals. *SatIR@300 → VERDICT* improves on *SatIR only* and on *Embed@100 → LLM*, but trails *SatIR@20 → LLM* and the LLM agent. *SatIR@20 → LLM* reorders the same 20 providers the SatIR shortlist found, so its lead is in ordering. It weighs soft signals, such as an institution's known appetite or its size against the deal, that an evidence-weighted ordering does not. The gap is not explained by the agent choosing better-documented providers: its picks have less direct evidence (3.6 against 4.6 fields) and are still graded higher.

### 5.7 Grounding of rationales

**Question.** Is every claim in a written rationale supported by the evidence its writer had (the solver trace, the mandate record, the retrieved documents, or the search and SQL excerpts)?

| System | Claims | Supported | Contradicted | Fully supported (of 88) |
|---|---|---|---|---|
| ***SatIR@300 → VERDICT*** | 624 | **93.9%** | **0** | **57** |
| *SatIR@20 → LLM* | 494 | 81.2% | 9 | 30 |
| *Embed@100 → LLM* | 265 | 80.4% | 3 | 52 |
| *LLM agent (SQL + web)* | 371 | 68.5% | 5 | 25 |
| *LLM + web* | 226 | 52.2% | 3 | 28 |

Figure 4(c) shows the supported share with intervals. Rationales written from the solver trace make the most claims and the most supported ones, and none is contradicted. *SatIR@20 → LLM* reads the same records but adds what it knows, and nine of its claims contradicted them.

### 5.8 Cost

After the intake, *SatIR@300 → VERDICT* takes 0.3 seconds per slot and judges 300 providers. *SatIR@20 → LLM* needs 20 model calls per slot to judge 20.

---

## 6. Discussion

**Where the complexity pays off.** The SatIR and VERDICT stages give guarantees that an LLM pipeline does not. No true investor was dropped in 161 deals, and none can be until a person validates a restriction. The verdicts are exact and repeatable, and the counterfactual named the right fact in 97 of 97 cases. The explanations are the best grounded we measured: 94% of claims supported, none contradicted. The result we find most useful is the simplest one. Reading missing data strictly would have thrown away a third of the true investors, and treating it as an assumption costs nothing in exactness. The system also ranks well where deal history is thin, which is where a lookup fails.

**Where it does not.** Ordering the top of the list is the weak part. An LLM that reads the records orders it more plausibly to a blind grader. Our ordering is a hand-weighted count of documented fit, and how well an institution is documented says little about whether it wants this deal. The solver is also only as right as its restrictions, which is why the validation gate matters.

**Design implication.** We would split the work. The SatIR and VERDICT stages decide who is eligible, apply validated limits exactly, and state assumptions and counterfactuals. An LLM, given the solver's trace, then re-orders the eligible top 20 to 50 per slot, where the grading shows it adds plausibility. Giving it the trace should also keep its rationale grounded; *SatIR@20 → LLM* did not see a trace, and nine of its claims contradicted the records.

## 7. Limitations

- **Silver labels.** Held-out deals have one known investor each; the graded test only partly offsets this.
- **One model grader.** Plausibility and grounding rest on one GPT model, with no human grading or preference test yet.
- **Small samples.** LLM baselines ran on 15 to 30 deals, and some agent hits coincide with text naming the deal.
- **Unvalidated restrictions.** No restriction is validated by a person yet, so no real deal has produced an `ineligible` verdict.
- **Untuned ranking.** The ranking weights were set by hand.

## 8. Conclusion

SatIR and VERDICT carry over from clinical trials to climate finance. The resulting system did not drop a single true investor in our tests, decides eligibility exactly and the same way every time, and explains each decision in terms an analyst can check. Missing data shows up as an assumption to check instead of a reason to reject. Where it falls short is the order of the eligible top, which a blind grader found less plausible than an LLM's. Our next step is the hybrid this evaluation points to: an LLM re-ranker over the solver's eligible list, given the solver's trace, evaluated on a fresh held-out split and with analysts.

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

![Deal-count prior](img/paper_figA1_dealcount.png)

*Figure A1. Held-out recall at top 5, 10 and 20 as the deal-count prior's weight grows (161 deals; bands are 95% bootstrap intervals). The prior re-orders the top 10 (top-5 recall 23.0% at weight 0.05, 28.0% at 1.6, within the intervals) and leaves the top 50 unchanged (70.2% at every weight). It favours incumbents, which helps when the question is "who will most likely say yes" and hurts when it is "who have we not thought of".*

## Appendix B. Ablations

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| *SatIR@300 → VERDICT* | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| *SatIR@all → VERDICT* (no top-300 cut) | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| *SatIR@300 → VERDICT*, unvalidated restrictions eliminate | 28.0% | 41.0% | 56.5% | 70.2% | 85.1% |
| *SatIR@300 → VERDICT*, strict on missing data | 23.6% | 33.5% | 44.7% | 68.3% | 85.1% |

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

- ***SatIR@20 → LLM*.** It gets each candidate's complete mandate record: clauses, quotes, description and deals.
- ***Embed@100 → LLM*.** It embeds provider descriptions and mandate text with a sentence-transformer, retrieves 100 providers, and has the LLM re-order the top 50.
- ***LLM + web*.** It is allowed 5 searches and 3 page fetches per task.
- ***LLM agent (SQL + web)*.** It is allowed 12 read-only SQL queries through a logging wrapper that blocks the tables holding dossier text, plus 5 web searches.

API credit ran out during the evaluation, so the model calls of all LLM baselines were answered by Claude subagents through an offline harness. Each call becomes a task file with its exact prompt and schema, and the harness validates each answer before scoring. This changes nothing in the prompts, but the model is not a pinned API version and tasks were answered in batches.

Samples were limited by worker cost:
- *SatIR@20 → LLM* on 20 held-out deals;
- *Embed@100 → LLM* on 30;
- the web and agent baselines on 15;
- one LLM answer per stress-test deal;
- the case studies and consistency tests in full.

The GPT grader ran the same way: batches of up to 20 tasks, a fresh agent per batch, no web access. One side effect of batching: in the paraphrase test, the reworded versions of a brief were parsed by the same agent, which read identical facts from each, so that test says nothing about the intake's sensitivity to wording.
