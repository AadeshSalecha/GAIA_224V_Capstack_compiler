# A capital-stack compiler: SatIR retrieval and VERDICT-style solver verdicts for climate-finance matching

CS224V (Agentic AI), Stanford, Fall 2026. Final project report.
Code: <https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler> (private). A longer version with the full data model and build notes is [REPORT.md](REPORT.md); full evaluation tables are in [09_evaluation.md](09_evaluation.md).

**Summary.** An analyst at a fund that finances climate assets in Asia and Africa (electric two-wheelers, rooftop solar, battery swapping) pastes a deal brief. The system returns, for each slot of the deal's capital stack, a ranked list of capital providers from a knowledge base of 4,667 institutions. Each provider comes with a verdict (eligible, inconclusive or ineligible), the evidence behind each part of the fit, what was assumed, and the fact that would change the verdict. We adapt two course papers to this domain. A **SatIR pass** compiles eligibility into a high-recall SQL query that never drops a provider on missing information. A **VERDICT stage** has an LLM only translate the brief into typed facts while Z3 (MaxSMT) decides and explains.

On 161 held-out past deals:
- **Recall:** the SatIR pass never eliminated the investor that actually did the deal.
- **Ranking:** the full pipeline put that investor in the top 10 for 41% of deals, against 29% for the SatIR ranking alone and 36% for a lookup of who has done the most deals in the country. On smaller samples it also matched or beat four LLM baselines.
- **Missing data:** treating it as an assumption rather than a rejection kept the 34% of true investors that a strict reading throws out.

In a restriction stress test the VERDICT stage rejected 97 of 97 violations and named the violated fact every time. Graded blind by a GPT model, its rationales were the best grounded of five systems (94% of claims supported, none contradicted). LLM-based systems, however, ordered the top of the list more plausibly, which points to a hybrid: the solver decides who is eligible and why, and an LLM orders the eligible top.

---

## 1. The problem

### 1.1 The task

A climate asset such as a fleet of electric scooters is usually owned by a special-purpose company and paid for by several kinds of money at once. That mix is the **capital stack**: the layers of financing behind one asset, ordered by who is repaid first. A typical USD 35M fleet might need:

- **Senior debt**, repaid first, lowest risk (USD 20M);
- **Mezzanine debt**, repaid after senior debt (USD 5M);
- **Equity**, paid last;
- **A guarantee**, a third party's promise to repay lenders if the borrower does not (USD 10M).

For each slot the analyst needs institutions that can and might fill it: banks, funds, insurers, guarantors and **development finance institutions (DFIs)** such as the IFC or FMO. Each has a **mandate**, which sets:
- the countries, sectors and instruments it covers;
- its **ticket**, the amount per deal;
- its **tenor**, how many years it lends;
- the currencies it can lend in.

Today this matching is done from memory, spreadsheets and calls.

### 1.2 Why it is hard

1. **Most of the data is missing.** In the knowledge base, ticket, tenor and currency each have direct evidence for fewer than 4% of providers. "Unknown" is the normal state of a field, not an exception.
2. **Evidence is uneven.** A large DFI has hundreds of disclosed deals and a published policy; a provincial bank has a name, a country and a model's guess at its sectors. Any ranking that rewards evidence favours the well documented.
3. **The limits that rule a provider out are sentences.** For example: "ASEAN+3 companies only"; "maximum loan tenor is 20 years"; "Fund resources will not be invested as equity". They have to be typed and applied exactly.
4. **Analysts need reasons they can check.** A shortlist starts weeks of outreach. "CGIF is ineligible" is only useful with the sentence that says so, whether anyone has checked it, and what about the deal would have to change.

These are the properties that make clinical-trial matching hard: sparse patient records, eligibility criteria in free text, and decisions that must be auditable. That is why SatIR and VERDICT transfer, with provider in place of trial and deal in place of patient.

---

## 2. The pipeline

```mermaid
flowchart LR
  KB[("Mandate knowledge base<br/>4,667 providers<br/>typed clauses: field, polarity,<br/>value, quote, confidence,<br/>validated or not")]
  I["Deal brief<br/>(free text)"] --> J["Intake (LLM)<br/>VERDICT: the LLM only translates<br/>brief → typed deal facts,<br/>each tied to a span of the brief;<br/>unstated → unresolved"]
  J --> K["SatIR pass (SQL), per slot<br/>keep every provider no validated<br/>restriction rules out;<br/>order by supporting evidence"]
  KB --> K
  K --> S["Shortlist<br/>top 300 per slot"]
  S --> L["VERDICT stage (Z3 MaxSMT)<br/>clauses → hard constraints,<br/>deal facts → soft constraints;<br/>observed / imputed / unresolved;<br/>pivotal facts"]
  KB --> L
  L --> M["Rank<br/>verdict tier, then unproven fit,<br/>then a deal-count prior"]
  M --> N["Rationale<br/>template for all; LLM for the top 8,<br/>written only from the solver trace"]
  N --> O["Analyst view<br/>per-slot list, evidence chips,<br/>assumptions, 'fits if…'"]
```

1. **Intake (VERDICT's translator).** An LLM reads the brief into typed facts: country and sectors for the whole deal, and per slot the instrument, ticket, tenor and currency. Each fact must quote the words of the brief it came from. A fact the brief does not state is `unresolved` and constrains nothing.
2. **SatIR pass (SQL).** For each slot, one SQL query over the clause table keeps every provider that no *validated* restriction rules out, and orders the survivors by how much observed evidence supports the fit.
3. **VERDICT stage (Z3).** The top 300 providers per slot are judged by Z3 with MaxSMT. The output is a verdict, the assumptions it rests on, and the fewest deal facts that would have to change to flip it.
4. **Rank and explain.** Providers are ranked by verdict, then by unproven fit. Every result gets a template rationale, and the top 8 per slot also get a prose rationale an LLM writes from the solver trace only.

The only LLM calls at query time are the intake and the optional prose rationales. Every eligibility decision is made by SQL and Z3, over rows a person can inspect.

---

## 3. The knowledge base the pipeline builds on

The pipeline treats one Postgres database as its source. Each provider's mandate is stored as **typed clauses**, one row per condition. For CGIF (a regional bond guarantor), a selection of its 34 clauses:

| field | polarity | value | slot | state | confidence | quote |
|---|---|---|---|---|---|---|
| geography | only | ASEAN+3 | | observed | medium | "Issuer eligibility — ASEAN+3 Company with acceptable credit profile to CGIF" |
| ticket_usd | only | max 231.6M | guarantee | observed | medium | "Size — Up to USD231.6 million per Issuer" |
| tenor_years | only | max 15 | guarantee | observed | medium | "Tenor — Up to 10 years (15 years subject to credit quality and justification)" |
| geography | allows | Vietnam | | observed | medium | "3 recorded deal(s) in Vietnam, 2010" |
| instrument | allows | Guarantee | | observed | low | "research dossier financing model: Guarantees" |

What each column is for:

- **`polarity`.** `allows` ("has done deals in Vietnam") is evidence of fit and can never rule anyone out. Only `only` and `excludes` are restrictions.
- **`state`.** This is VERDICT's observed / imputed / unresolved distinction. A category default ("banks of this kind lend in local currency") is `imputed`: it helps ranking and is reported as an assumption. A field with no clause is unresolved.
- **`confidence`.** It reflects the source: a provider's own policy page is high, a model-assigned sector probability is low. Confidence affects ranking, never eligibility.
- **`slot`.** A limit can apply to one instrument only: CGIF's ticket cap is for guarantees and is ignored for other slots.
- **`validated_by`.** A restriction can eliminate a provider only after a person has validated it.
- **Quote.** Every clause carries the verbatim quote it was typed from.

Values come from a small hierarchical vocabulary (73 terms). A clause value matches a deal value when it equals it or is an ancestor of it: Vietnam → ASEAN → ASEAN+3 → Asia → emerging markets → global, and electric two-wheelers → mobility → climate assets. A closure table lets the SQL pass test ancestry with a join. The knowledge base used in this report holds about 31,400 clauses, 227 of them observed restrictions; 57 of those are on fields the solver can check, and none is validated yet. It also holds 1,252 recorded past deals, which feed `allows` clauses, a ranking prior and the held-out evaluation.

---

## 4. The SatIR pass

### 4.1 What SatIR does

SatIR (<https://arxiv.org/abs/2604.08849>) treats clinical-trial retrieval as constraint satisfaction:
- Eligibility criteria are compiled into structured constraints, and a SQL pass returns every trial the patient does not contradict.
- Criteria that cannot be translated are dropped, not guessed.
- The pass is built for recall, and precision is left to later stages.

### 4.2 Why it fits

- **Recall is the right first objective.** Missing a provider costs a fund a possible funder; including an unsuitable one costs an analyst a minute.
- **Many limits cannot be typed with confidence.** SatIR's rule, drop what cannot be translated, becomes ours: a free-text exclusion is shown to the analyst and never applied.
- **SQL suits 4,667 candidates.** It is one query per slot with ancestry joins, runs in under a second, and is easy to audit.

### 4.3 How we improved on it for this domain

- **Two-tier restrictions behind a validation gate.** SatIR applies every translated constraint. Mandate data is thinner and noisier than trial registries, so here a typed restriction only marks a provider `inconclusive` until a person validates it, and only validated restrictions eliminate in the SatIR pass. The evaluation shows why this matters: an independent check found a third of the solver-checkable restrictions wrong (section 7.3).
- **Missing data never eliminates.** An unstated deal fact constrains nothing, and an empty provider field is unresolved, not a conflict. Geography and instrument are never hard filters on their own, because where an institution is filed is not where it invests.
- **Ranking inside the pass.** SatIR leaves ordering to later stages. Here the pass orders survivors by observed evidence (supported fields, stated or home market, sector probability, deal count). It has to, because the solver judges only the top 300 per slot. Running the solver on everyone changed recall by under 2 points.
- **Instrument-scoped limits.** A clause can apply to one capital-stack slot, so one query per slot gives the same provider different verdicts for different slots.

---

## 5. The VERDICT stage

### 5.1 What VERDICT does

VERDICT (<https://arxiv.org/abs/2609.03366>) makes each trial decision accountable:
- An LLM only translates criteria and patient facts into formulas; an SMT solver decides.
- Each condition is observed, imputed or unresolved, so the decision states what it assumed.
- MaxSMT finds the smallest set of patient facts whose change flips the decision.

The rationale is therefore faithful by construction, and the decision is repeatable.

### 5.2 The encoding

For one provider and one slot (`capstack/verdict.py`):

- **Deal facts become soft constraints.** Each stated deal fact is a Z3 variable with a soft constraint holding its stated value. Set fields (geography, sector, instrument, currency) are integers; range fields (ticket, tenor) are reals.
- **Restrictions become hard constraints.** Each observed `only`/`excludes` restriction that applies to the slot is one. Set restrictions respect the vocabulary hierarchy. Several `only` ranges on one field are read as alternatives, since providers often state different limits for different products.
- **MaxSMT keeps as many deal facts as possible.** The facts it had to drop are the **pivotal conditions**.
- **The problem is solved twice.** First with validated restrictions only, where a violation means `ineligible`. If nothing is violated, again with all observed restrictions, where a violation means `inconclusive`.

### 5.3 Worked example

Take CGIF and a USD 10M guarantee for a project in Pakistan, with tenor and currency not stated in the brief:

- **Verdict.** The `only ASEAN+3` clause cannot hold together with "geography = Pakistan", so MaxSMT drops that fact. The restriction is not yet validated, so the verdict is `inconclusive`, with the pivotal condition *"fits if the geography were within ASEAN+3 (the deal says Pakistan)"*.
- **Assumptions.** The unstated tenor and currency constrain nothing. The assumption list still surfaces them: *"The brief does not state the tenor; this provider's mandate says: only at most 15 years"*. The analyst knows what to ask.
- **Counterfactuals.** Change the deal to Vietnam, 7 years, VND, and the verdict is `eligible` with no assumptions. Change it to Pakistan, USD 300M, 18 years, and it is `ineligible` (once validated) with three pivotal conditions. Undoing them flips the verdict; the stress test in section 7.3 checks exactly that at scale.

### 5.4 How we improved on it for this domain

- **Translate once, with verbatim quotes, not per query.** VERDICT translates criteria for every query. Here mandates are translated once into stored clauses, each with the sentence it came from, so a person can validate a clause once and every later query benefits. Only the deal is translated at query time, and every deal fact must cite its span of the brief.
- **Deal facts are soft and restrictions are hard.** VERDICT asks which criteria a patient fails. We ask what is the fewest deal facts that must change for the provider's restrictions to hold. The answer reads naturally to a deal team: "fits if the ticket were at most $231.6M".
- **Two tiers of hard constraint.** Validated and unvalidated restrictions are solved separately, so an extracted but unchecked limit yields `inconclusive` with a "validate this" assumption, never `ineligible`.
- **A missing-data policy as first-class output.** Unknowns appear as listed assumptions ("no evidence this provider works in Pakistan") that cost rank, not eligibility.
- **Ranking on top of the verdict.** Trials are filtered; a deal slot typically has hundreds of eligible providers, so they are also ranked (section 6).

---

## 6. Ranking, explanation and the analyst view

**Ranking.** Within each verdict tier, providers are sorted by unproven fit. Each stated deal field adds `weight × (1 − evidence weight)`:
- **Field weights:** geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5.
- **Evidence weights:** 0 for nothing known, 0.15 for a category default, 0.35, 0.6 or 0.8 for low, medium or high confidence evidence, and 1 for a validated clause.
- **Deal-count prior:** `1.6 × log2(1 + n)` is subtracted, where n is the provider's recorded deals in the deal's country with a compatible instrument.

The analyst can change every weight in the page and re-rank without a new search.

**Explanation.** Every result has a template rationale built from the solver trace. The top 8 per slot also get a prose rationale an LLM writes from that trace only, which is why they score well on grounding (section 7.6).

![Overview](img/ui_overview.png)

*Figure 1. The analyst view. Chips show the deal facts the intake read, each linked to its span of the brief. One tab per capital-stack slot; each row shows the verdict, six fit-by-field chips (green: supported; amber: category default; grey: no evidence; dashed: not in the brief), the number of assumptions and the rank score.*

![Evidence](img/ui_evidence.png)

*Figure 2. An expanded row. The rationale is written only from the solver trace; below it, one card per field shows the supporting clause with its quote, source, confidence, date and validation state. Unknowns become "Assumptions and things to check". Restrictions have a "Mark as validated" button.*

---

## 7. Evaluation

### 7.1 Setup

There is no expert-labelled set of "right" providers for a deal, so the evaluation uses five tests that each answer one question without one.

| System | What it is |
|---|---|
| `full` | The pipeline: SatIR pass, VERDICT stage on the top 300, ranking. |
| `rules_only` | The SatIR pass's own ranking, without the solver. |
| `abl_no_missing_policy` | `full`, but any field without observed evidence makes the provider ineligible. |
| `abl_no_shortlist` | `full`, but the solver judges every provider, not the top 300. |
| `abl_trust_unvalidated` | `full`, but unvalidated restrictions eliminate. |
| `popularity_country` | A lookup: who has the most recorded deals in the deal's country. |
| `llm_judge` | An LLM judges the top 20 of the SatIR shortlist from each provider's full mandate record and re-orders them. |
| `rag` | Embed provider descriptions, retrieve the 50 nearest to the deal, and have an LLM re-rank them. |
| `llm_web` | An LLM with web search and no database. |
| `agent` | An LLM agent with read-only SQL on the knowledge base and web search. |

All LLM components of the pipeline and the baselines use Claude, so the blind grading in sections 7.2, 7.5 and 7.6 was done by a GPT model (GPT-6 Luna) that did not know which system proposed what. LLM baselines ran on samples of 15 to 30 deals.

### 7.2 Held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did the deal?

**Method.** 161 disclosed deals from 64 investors (at most 5 per investor) were removed from a copy of the knowledge base, together with every clause derived from them. Each deal was run as a one-slot structured deal.

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| `popularity_country` | 26.7% | 36.0% | 40.4% | 40.4% | 40.4% |
| `rules_only` (SatIR only) | 20.5% | 28.6% | 45.3% | 65.2% | 74.5% |
| `full` | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |
| `abl_no_missing_policy` | 23.6% | 33.5% | 44.7% | 68.3% | **85.1%** |

![Recall on held-out deals](img/chart_recall_heldout.png)

*Figure 3. Recall at k. Left: all 161 deals. Right: the 15 deals every LLM baseline answered.*

- **The SatIR pass has total recall.** 161 of 161 true investors survived it.
- **The VERDICT stage improves ranking at every depth.** `full` beats `rules_only` by 5 to 12 points from top 5 to top 100.
- **The pipeline beats the lookup, most of all where the lookup has nothing to go on.** It finds 53% of investors with fewer than ten recorded deals in the top 50, against 8% for the lookup.
- **No LLM baseline beats it on the deals they answered.** On the 15 deals all of them answered: `full` 73% in the top 10, the agent 73%, the judge 67%, web search alone 27% and RAG 7%.
- **The missing-data policy is essential.** Without it, 52 of the 151 true investors the solver judged (34%) come out `ineligible`; with it, none do.

![Missing-data ablation](img/chart_missing_policy.png)

*Figure 4. True investors judged ineligible, with and without the missing-data policy.*

**The held-out top 10, graded.** One known investor per deal undercounts, because other providers may be just as good. The GPT grader scored every provider in each system's held-out top 10 for plausibility (0 to 3). On the 15 deals every system answered, nDCG@10 was:

| System | agent | llm_judge | llm_web | full | rules_only | popularity_country | rag |
|---|---|---|---|---|---|---|---|
| nDCG@10 | 0.76 | 0.72 | 0.70 | 0.66 | 0.64 | 0.59 | 0.59 |

The LLM systems' top 10s look more plausible, although the pipeline finds the historical investor as often.

### 7.3 Restriction stress test

**Question.** When a deal breaks a recorded restriction, is it rejected, and is a compliant deal left alone?

**Method.** For each checkable restriction, a control deal satisfying all of the provider's restrictions, plus violating deals that differ from it in exactly one fact. 58 restrictions at 47 providers gave 58 control and 97 violating deals, with restrictions treated as correct for the test.

| | VERDICT (Z3) | SatIR (SQL) | LLM judge |
|---|---|---|---|
| Violating deals rejected | 97 / 97 | 97 / 97 | 84 / 97 (13 inconclusive) |
| Controls accepted | 58 / 58 | 58 / 58 | 57 / 58 |
| Pivotal condition names the changed fact | 97 / 97 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

*Figure 5. Violating deals rejected and controls accepted.*

The solver is exact, and its pivotal condition named the changed fact every time: VERDICT's counterfactual faithfulness, checked at scale.

An independent check of 60 checkable restrictions against the institutions' current documents then found 16 right, 21 wrong and 19 partly right. Most errors were one product's terms recorded as an institution-wide rule. So the 97 of 97 is faithfulness to the clauses, not correctness about the world. This is exactly why the validation gate of section 4.3 exists: with unvalidated restrictions trusted, a third of them would reject providers for limits they do not have.

### 7.4 Consistency

Three real briefs were rerun, and each brief was reworded twice and read again.

| | `full` | `llm_judge` |
|---|---|---|
| Rerun: same top 10 (Jaccard) | 1.00 | 0.80 |
| Rerun: same verdict per provider | 100% | 89.2% |

![Consistency](img/chart_consistency.png)

*Figure 6. Consistency under rerun and paraphrase.*

Everything after the intake is deterministic. An LLM judge gives one provider in ten a different verdict on identical input.

### 7.5 Data-room case studies, blind-graded

**Question.** On real briefs, are the top 10s plausible?

**Method.** Seven data rooms were condensed into briefs (11 slots). Every system's top 10 per slot was pooled (360 provider-slot pairs) and graded 0 to 3 by the GPT model, blind to the system.

| System | Mean grade | Share graded 2 or 3 | nDCG@10 |
|---|---|---|---|
| `agent` | **2.15** | **0.81** | **0.68** |
| `llm_judge` | 2.06 | 0.77 | 0.67 |
| `full` | 1.90 | 0.67 | 0.60 |
| `llm_web` | 1.95 | 0.75 | 0.59 |
| `rules_only` | 1.83 | 0.63 | 0.55 |
| `rag` | 1.60 | 0.52 | 0.47 |

![Case studies](img/chart_casestudy.png)

*Figure 7. Precision@10 and nDCG@10, GPT grader, 11 slots.*

The pipeline is ahead of the SatIR ranking alone and of RAG, and behind the judge and the agent. The judge re-orders the same 20 providers the SatIR pass found, so its lead is in ordering. It weighs soft signals, such as a provider's known appetite or its size against the deal, that a hand-weighted evidence count does not.

### 7.6 Grounding of rationales

**Question.** Is every claim in a written rationale supported by the evidence its writer had?

| System | Claims | Supported | Contradicted | Rationales fully supported (of 88) |
|---|---|---|---|---|
| `full` | 624 | **93.9%** | **0** | **57** |
| `llm_judge` | 494 | 81.2% | 9 | 30 |
| `rag` | 265 | 80.4% | 3 | 52 |
| `agent` | 371 | 68.5% | 5 | 25 |
| `llm_web` | 226 | 52.2% | 3 | 28 |

![Grounding](img/chart_grounding.png)

*Figure 8. Grounding of written rationales, GPT grader.*

The pipeline's rationales are written from the solver trace, so every claim has a row behind it. The judge reads the same records but adds what it knows, and nine of its claims contradicted them.

### 7.7 Speed

Without the intake, the pipeline takes 0.3 seconds per one-slot deal. The LLM judge needs 20 model calls per slot and looks at 20 providers; the solver looks at 300.

---

## 8. Discussion: is the complexity justified?

**Where SatIR and VERDICT earn their place:**

- **A recall guarantee.** No true investor was dropped in 161 deals, and none can be until a person validates a restriction. Absence from the list means "ruled out by a sentence someone checked".
- **Missing data as an assumption.** This is the largest single effect: a strict reading rejects a third of true investors. It needs VERDICT's observed / imputed / unresolved structure.
- **Exact, repeatable, explained verdicts.** 97 of 97 violations rejected, the changed fact named every time, and identical answers on every run.
- **Grounded explanations.** 94% of claims supported and none contradicted, against 81% and nine contradicted for an LLM judge.
- **Ranking where data is thin.** The pipeline beats a deal-count lookup and the SatIR ranking alone, by most where an investor has few recorded deals.

**Where they do not:**

- **Ordering the top.** An LLM that reads the mandate records orders the top 10 more plausibly (nDCG 0.67 against 0.60 on case studies). Our ranking counts documented fit, and documentation is not appetite.
- **The clauses.** The solver is only as right as its restrictions, and typed clauses lose scope (which product, which window). The validation gate is what keeps this safe.

**The design this points to** is a hybrid that keeps each part where it is strongest:
- The SatIR pass and the VERDICT stage decide membership, apply validated limits exactly, list assumptions and produce pivotal conditions.
- An LLM, given the solver's trace, re-orders the eligible top 20 to 50 per slot, where the grading shows it adds plausibility. Feeding it the trace keeps its rationale grounded, which the plain judge was not.

---

## 9. Limitations and future work

**Limitations.**

- **Silver labels.** Held-out deals have one known investor each, which the graded held-out test only partly offsets.
- **One model grader.** Plausibility and grounding rest on one GPT model, with no human grading or preference test yet.
- **Small LLM samples.** The LLM baselines ran on 15 to 30 deals, and the agent's held-out hits often coincided with text that named the deal.
- **Unvalidated restrictions.** No restriction is validated by a person yet, so no real deal has produced an `ineligible` verdict.
- **A first-guess ranking.** The field weights were not tuned.

**Future work.**
1. The LLM re-ranking stage of section 8, evaluated on a fresh held-out split.
2. Person-validated restrictions, and a richer scope field on clauses (product, window, programme).
3. A human blinded preference test with analysts.

---

## 10. AI declaration

We used Claude (Anthropic), through Claude Code, throughout the project:

- **Implementation.** It wrote most of the code: the SatIR pass (`capstack/shortlist.py`), the Z3 encoding (`capstack/verdict.py`), the intake and rationale prompts, the web app and the 13 solver tests. We specified the design and reviewed the code.
- **Knowledge-base tooling.** It wrote the scripts that turn source text into typed clauses with verbatim-quote checks, and ran the LLM extraction under those checks.
- **Evaluation harness.** It designed and built the five tests and the four LLM baselines. It also built an offline harness, which let Claude subagents answer the baselines' model calls when API credit ran out.
- **Components of the system.** Claude models are the pipeline's intake and rationale writer, and the model behind every LLM baseline. For that reason grading was given to a different model family.
- **Independent checks.** A separate agent audited the solver-checkable restrictions against current documents. The blind grading was done by OpenAI's GPT-6 Luna through Codex.
- **Analysis and writing.** It computed the results, drew the figures and drafted this report and the project documentation, which we edited.
- **Engineering.** It debugged the database, the solver threading and the cloud setup.
