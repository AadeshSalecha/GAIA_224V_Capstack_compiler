# A capital-stack compiler: constraint-satisfaction retrieval and solver-backed verdicts for climate-finance matching

CS224V (Agentic AI), Stanford, Fall 2026. Final project report.
Code: <https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler> (private). This is the comprehensive version, including how the knowledge base was built; the course-facing version, which treats the knowledge base as given, is [REPORT_224V.md](REPORT_224V.md). Detailed evaluation: [09_evaluation.md](09_evaluation.md). Build notes: [08_as_built.md](08_as_built.md).

**Summary.** An analyst at a fund manager that finances climate assets in Asia and Africa (electric two-wheelers, rooftop solar, battery swapping) pastes a deal brief. The system returns, for each slot of the deal's capital stack, a ranked list of capital providers drawn from 4,667 institutions, each with a verdict (eligible, inconclusive or ineligible), the evidence for each part of the fit, what was assumed, and the one fact that would change the verdict. It adapts two course papers. From SatIR it takes the idea of compiling eligibility into a high-recall SatIR pass that never drops a candidate on missing information. From VERDICT it takes the idea that an LLM should only translate, and a solver (here Z3 with MaxSMT) should decide and explain. On 161 held-out past deals the SatIR pass never eliminated the investor that actually did the deal, and the full pipeline put that investor in the top 10 for 41% of deals, ahead of the SQL ranking alone (29%), a lookup of who has done the most deals in the country (36%) and, on smaller samples, four LLM baselines (*SatIR@20 → LLM*, retrieval-augmented generation, an LLM with web search, and an agent with SQL and web search). Treating missing data as an assumption instead of a rejection kept the 34% of true investors that a strict reading would have thrown out. The solver handled 97 of 97 restriction violations exactly and named the violated fact every time, but an independent audit then found a third of the recorded restrictions wrong: the solver is faithful to its clauses, so it is only as right as they are, which is why no restriction eliminates a provider until a person has validated it. Graded blind by a GPT model, the pipeline's written rationales were the best grounded (94% of claims supported, none contradicted), but *SatIR@20 → LLM* and an LLM agent put more plausible providers in their top 10. The results point to a hybrid: the solver decides who is in and why, and an LLM given the solver's trace orders the eligible top.

---

## 1. The problem

### 1.1 The task

A climate asset such as a fleet of electric scooters is usually owned by a special-purpose company (an "AssetCo") and paid for by several kinds of money at once. That mix is the **capital stack**: the layers of financing behind one asset, ordered by who is paid back first. Each layer is a **tranche**, a slice of the financing with its own terms. A typical stack for a USD 35M fleet might be:

- **Senior debt**: a loan that is repaid before any other investor; lowest risk, lowest return. Here USD 20M.
- **Mezzanine (subordinated) debt**: a loan repaid only after senior debt; riskier, priced higher. Here USD 5M.
- **Equity**: ownership; paid last, takes the first loss and the upside.
- **Guarantee**: a promise by a third party to repay lenders if the borrower does not, which lets senior lenders lend more or more cheaply. Here a USD 10M partial credit guarantee.

For each slot the analyst needs institutions that can and might fill it. The candidates are banks, funds, insurers, guarantors and **development finance institutions (DFIs)**: government-owned lenders and investors, such as the IFC, FMO or British International Investment, whose mandate is to finance private projects in developing countries. Every institution has a mandate: which countries, sectors and instruments it does, the **ticket** (the amount it will put into one deal, usually with a minimum and maximum), the **tenor** (how many years a loan or guarantee runs), and the currencies it can lend in.

Today this is done from memory, spreadsheets and calls. The fund's research database (GAIA) lists 12,265 institutions in 11 markets plus a global layer; this project imports 4,668 of them.

### 1.2 Why it is hard

1. **Evidence is uneven.** A large DFI has hundreds of disclosed deals, a published policy and a website; a provincial bank has a name, a country and a model's guess at its sectors. Any ranking that rewards evidence will favour the well-documented, whether or not they fit better.
2. **Most data is missing.** On the 950 best-researched institutions, GAIA has a ticket size for 5%, an instrument for 21%, a sector label for 62%, and tenor, currency and exclusions for none. "Unknown" is the normal state of a field, not an exception.
3. **Hard limits hide in documents.** The facts that actually rule a provider out are sentences in PDFs and web pages: "ASEAN+3 companies only", "maximum loan tenor is 20 years", "Fund resources will not be invested as equity". They need to be found, typed and applied exactly.
4. **Analysts need reasons they can check.** A shortlist is the start of weeks of outreach. An analyst who is told "CGIF is ineligible" needs to know which sentence says so, whether anyone has checked it, and what about the deal would have to change. A score with no provenance is not usable, and a fluent rationale that mixes real and invented facts is worse.

These four properties are the same ones that make clinical-trial matching hard (sparse patient records, eligibility criteria in free text, a need for auditable decisions), which is why the two clinical-trial papers from the course transfer.

---

## 2. System overview

```mermaid
flowchart LR
  subgraph offline["Offline build (scripts/)"]
    A["GAIA on Supabase<br/>read-only export<br/>(export_snapshot.py)"] --> B["Import and scope<br/>4,668 providers<br/>(load_gaia.py)"]
    B --> C["Merge duplicates<br/>aliases, id map"]
    C --> D["Deal history<br/>1,252 deals<br/>(load_deals.py)"]
    C --> E["Clause extraction<br/>GAIA fields, tags, regulatory map,<br/>deal history, interviews,<br/>LLM over GAIA text<br/>(build_clauses.py, extract_mandates.py)"]
    D --> E
    E --> F["Web enrichment<br/>677 institutions, quotes verified<br/>(enrich_web.py)"]
    F --> G["Category priors<br/>for fields still empty"]
    E --> G
    G --> KB[("kb.mandate_clause<br/>31,381 current clauses")]
  end
  subgraph online["Online pipeline (capstack/)"]
    I["Brief text"] --> J["Intake (LLM)<br/>typed deal facts,<br/>each with a span<br/>(intake.py)"]
    J --> K["SatIR pass: SatIR shortlist per slot<br/>eliminate only on validated<br/>restrictions (shortlist.py)"]
    K --> L["VERDICT stage: Z3 MaxSMT<br/>top 300 per slot<br/>(verdict.py)"]
    L --> M["Rank: verdict, unproven fit,<br/>deal-count prior"]
    M --> N["Rationale: template for all,<br/>LLM for top 8 (explain.py)"]
  end
  KB --> K
  KB --> L
  N --> O["run.match_result<br/>and web page"]
```

**Offline**, a read-only export of GAIA is scoped, de-duplicated and loaded into a local Postgres database. Mandate facts from seven kinds of source become typed clauses. A web-enrichment step adds published eligibility rules for priority institutions. Category defaults fill fields that are still empty, marked as defaults. Nothing in the offline build is allowed to invent a value: unknown is a valid state.

**Online**, an LLM reads the brief into typed facts (country, sectors, and per slot the instrument, ticket, tenor and currency), each tied to the words of the brief it came from. A fact the brief does not state is `unresolved` and constrains nothing. Per slot, one SQL query keeps every provider that no validated restriction rules out and orders them by supporting evidence. Z3 then judges the top 300 per slot. Results are ranked and explained. The only LLM calls online are the intake and the optional prose rationales; every decision is made by SQL and Z3.

**Design choice: why a local database rather than an agent that searches each time.** The mandate facts change on a scale of months, but the analyst asks many questions a day. Extracting once, with provenance, and checking quotes mechanically means each fact is paid for once, can be validated once by a person, and is used identically by every later query. It also makes the decision step auditable: the solver sees exactly the rows a person can inspect.

---

## 3. The data

### 3.1 Schema

The database has three schemas ([db/schema.sql](../db/schema.sql)):

| Schema | Role | Main tables |
|---|---|---|
| `gaia` | A scoped, de-duplicated snapshot of GAIA. Read-only after import. | `provider`, `provider_id_map`, `provider_alias`, `deal_history`, `dossier`, `label_score`, `evidence` |
| `kb` | The mandate layer: vocabulary and typed clauses with provenance. | `vocab_term`, `vocab_ancestor`, `mandate_clause` (and view `mandate_clause_current`), `category_prior`, `confidence_rule`, `source_document`, `extraction_log` |
| `run` | Pipeline inputs and outputs. | `deal`, `deal_fact`, `match_run`, `match_result` |

The split matters: `gaia` holds what the source says, `kb` holds what this project believes about each mandate and why, and `run` holds what a given query produced. A rebuild can replace `kb` without touching the source, and every result row points at the run, configuration and model that made it.

Counts in the local database on 2026-11-16:

| Item | Count |
|---|---|
| Providers | 4,668 (4,667 capital providers); focus cohort with researched mandates: 942 |
| Duplicate groups merged | 93; 183 source ids map to a surviving row |
| Aliases | 1,156 |
| Past deals | 1,252 from 68 investors: 933 DFI disclosures (12 investors) and 319 GAIA dossier deals (64 investors) |
| Vocabulary terms | 73 (22 geography, 25 sector, 8 instrument, 18 currency) |
| Current mandate clauses | 31,381: 19,859 observed, 11,522 imputed category defaults; 1,582 of the observed ones come from web research (677 institutions researched, clauses kept for 382) |
| Restrictions (`only`/`excludes`, observed) | 227: 57 on fields the solver checks, 170 free-text exclusions; none validated by a person. 29 more are quarantined, 21 of them by the audit in section 8.3 |

### 3.2 A provider

```
canonical_id  TARA-01629
name          Credit Guarantee and Investment Facility (CGIF)
category      Credit Guarantor (non-DFI)
home_market   Thailand          in_focus_cohort  true        scope_reason  core
website       https://www.cgif-abmi.org
description   ADB trust fund established November 2010; funded by $700M in capital contributions from ADB;
              ASEAN member states; the People's Republic of China; Japan; and the Republic of Korea; ...
```

`home_market` records where GAIA filed the institution, not where it invests. This distinction is why geography is never a hard filter by default (section 5.3).

### 3.3 The clause model

One row of `kb.mandate_clause` is one typed condition on one provider. CGIF has 34 current clauses; a selection:

| field | polarity | value | slot | state | confidence | source_kind | extractor | quote |
|---|---|---|---|---|---|---|---|---|
| geography | only | ASEAN+3 | | observed | medium | pitchbook | llm:claude-sonnet-subagent | "Issuer eligibility — ASEAN+3 Company with acceptable credit profile to CGIF" |
| geography | only | ASEAN+3 | | observed | low | gaia_field | llm:claude-sonnet-5-5 | "provides local-currency bond guarantees to ASEAN+3 companies to facilitate access to regional bond markets" |
| ticket_usd | only | max 231.6M | guarantee | observed | medium | pitchbook | llm:claude-sonnet-subagent | "Size — Up to USD231.6 million per Issuer" |
| tenor_years | only | max 15 | guarantee | observed | medium | pitchbook | llm:claude-sonnet-subagent | "Tenor — Up to 10 years (15 years subject to credit quality and justification)" |
| currency | only | Local currency | guarantee | observed | medium | pitchbook | llm:claude-sonnet-subagent | "Currency — ASEAN+3 Currency" |
| geography | allows | Vietnam | | observed | medium | observed_deal | import | "3 recorded deal(s) in Vietnam, 2010" |
| geography | allows | Vietnam | | observed | medium | desk_research | llm:claude-sonnet-5-5 | "in May 2026, CGIF guaranteed a VND 580B, 7-year, 6.70%-coupon bond for SCommerce Investment Corporation" (as_of 2026) |
| geography | allows | Japan | | observed | low | model_tag | import | "GAIA role-tag model: relevance to Japan p=0.68" |
| instrument | allows | Guarantee | | observed | low | gaia_field | import | "GAIA research dossier financing model: Guarantees" |
| ticket_usd | allows | 700M to 700M | fund equity | observed | medium | observed_deal | import | "10th-90th percentile of 4 deal amounts, 2010; observed range, not a stated limit" |

A web-sourced restriction, from the enrichment step, carries its URL:

| provider | field | polarity | value | confidence | source_kind | quote | evidence_url |
|---|---|---|---|---|---|---|---|
| Land Bank of the Philippines | geography | only | Philippines | high | stated_mandate | "The bank has identified the location of eligible projects to be within the Philippines." | landbank.com/…/second-party-opinion-on-the-sff… |
| Land Bank of the Philippines | ticket_usd | only | 50k to 2M | high | stated_mandate | "…large loan sizes exceeding US$50,000 up to a maximum of US$2 million per eligible borrower." | landbank.com/…/esms-lbp-for-prime-24-apr-2026… |
| Canadian Climate and Nature Fund for the Private Sector in Asia | instrument | excludes | Equity | medium | desk_research | "Fund resources will not be invested as equity or any instruments convertible into equity." | adb.org/what-we-do/funds/canadian-climate-fund-for-the-private-sector-in-asia-2 |
| JICA | ticket_usd | only | at least 10M (debt) | high | stated_mandate | "Require debt financing of at least US$ 10 Million" | jica.go.jp/uganda/english/office/topics/210527.html |
| Swedfund | geography | only | Emerging markets | high | stated_mandate | "…only invests in developing countries as defined by the OECD/DAC." | swedfund.se/en/about-swedfund/how-we-operate |

And two non-observed kinds:

| provider | field | polarity | value | state | confidence | source_kind | quote |
|---|---|---|---|---|---|---|---|
| VPBank | sector | allows | Climate assets | observed | high | regulatory_rule | "Mandatory environmental risk assessment in credit extension from 1 June 2023; …" |
| VPBank | currency | allows | Local currency | imputed | low | category_prior | "Category default for currency (lcy native). Universal banks run direct corporate, MSME and retail books…" |

Each field exists for a reason:

- **`polarity`** (`allows` / `only` / `excludes`). "Has done deals in Vietnam" and "lends only in ASEAN+3" are different kinds of statement. An `allows` clause is evidence of fit and can never rule anyone out; only `only` and `excludes` can. Without this split, every observed deal would turn into an implicit restriction on everything the provider has not yet done.
- **`state`** (`observed` / `imputed` / `searched_not_found` / `quarantined`). VERDICT's distinction between observed, imputed and unresolved facts. An imputed category default ("banks in this category lend in local currency") helps rank but is reported as an assumption; a quarantined clause (8 today, an interview whose institution match is unconfirmed) is ignored. A field with no clause at all is unresolved.
- **`confidence`** and **`source_kind`**. Not all observed facts are equal. A provider's own policy page is better than a model's sector probability. `kb.confidence_rule` sets defaults: stated mandate, regulatory rule and observed deal high; interview, desk research and pitchbook medium; GAIA field, model tag and category prior low. Confidence feeds the ranking, never eligibility.
- **`as_of`** and **`captured_at`**. When the fact was true, and when this project collected it. They differ: a 2016 investor presentation captured in 2026 is a 2016 fact. `as_of` is left empty when unknown and never back-filled from an import timestamp.
- **`evidence_quote`**, **`evidence_url`**, **`extractor`**. Every clause can be traced to words a person can read. LLM-extracted clauses keep only those whose quote appears verbatim in the source text; web clauses only those whose quote appears in the text the search tools returned or in the fetched page.
- **`slot`**. A limit can apply to one instrument only: CGIF's USD 231.6M cap is for guarantees, and JICA's USD 10M minimum is for debt. A slot-scoped clause is ignored for other slots.
- **`validated_by`**, **`validated_at`**. A restriction can eliminate a provider only after a person has validated it. This is the project's main safety rule: a model-extracted sentence, however well quoted, is not enough to remove a provider from an analyst's view.
- **`superseded_by`**. Clauses are never edited in place; a correction supersedes the old row, so history is kept.

The audit of section 8.3 later judged the second and third of these rows wrong: the ticket range belongs to one lending window of a World Bank project, and the quote in the third row is from the page of a predecessor fund. Both are now quarantined. A quote that is really on the page does not make the clause right.

### 3.4 Vocabulary

Matching is hierarchical: a clause value matches a deal value when it equals it or is an ancestor of it. `kb.vocab_ancestor` is a closure table, so the SatIR pass can test ancestry with a join instead of recursion:

| term | ancestor | depth |
|---|---|---|
| geo:vietnam | geo:vietnam | 0 |
| geo:vietnam | geo:asean | 1 |
| geo:vietnam | geo:asean_plus_3 | 2 |
| geo:vietnam | geo:asia | 3 |
| geo:vietnam | geo:emerging_markets | 4 |
| geo:vietnam | geo:global | 5 |
| sector:mob_e2w (electric two-wheelers) | sector:mobility | 1 |
| sector:mob_e2w | sector:climate_assets | 2 |
| instr:senior_debt | instr:debt | 1 |
| ccy:vnd | ccy:local | 1 |

The vocabulary is deliberately small (73 terms). Every term is one the solver can reason about; anything else (coal exclusions, minimum credit ratings) stays as free text and is shown to the analyst as "check by hand".

### 3.5 Deal history

`gaia.deal_history` unifies two sources, GAIA dossier transactions and public DFI disclosures:

| deal_history_id | source | investor | counterparty | country | instrument | amount_usd | year | confidence |
|---|---|---|---|---|---|---|---|---|
| 1284 | dfi_dashboard | BII | Vietnam Prosperity Joint Stock Commercial Bank | Vietnam | senior debt (raw: "Loan") | 50,000,000 | 2025 | high |
| 1270 | dfi_dashboard | BII | Mega Motor Company (Private) Limited | Pakistan | senior debt | 23,000,000 | 2025 | high |

Deals feed `allows` clauses ("104 recorded deal(s) in Vietnam, 2000–2026"), ticket ranges (10th to 90th percentile, labelled "observed range, not a stated limit"), the ranking prior (section 5.4), and the held-out evaluation (section 8.2).

### 3.6 A run

`run.deal_fact` for the example brief used in the screenshots (an illustrative e-scooter AssetCo in Vietnam):

| slot | field | value | state | span of the brief |
|---|---|---|---|---|
| | geography | Vietnam | observed | "XanhMoto is setting up an asset company in Vietnam" |
| | sector | Electric two-wheelers | observed | "a fleet of electric two-wheelers" |
| senior debt | ticket_usd | 20M | observed | "USD 20 million senior debt facility" |
| senior debt | tenor_years | 5 | observed | "with a 5-year tenor" |
| senior debt | currency | VND | observed | "preferably in Vietnamese dong" |
| guarantee | tenor_years | | unresolved | |

And rows of `run.match_result` from the same run (13,101 shortlist rows across three slots, 900 solver verdicts):

| slot | rank | provider | verdict | pivotal |
|---|---|---|---|---|
| senior debt | 1 | International Finance Corporation (IFC) | eligible | |
| guarantee | 1 | International Finance Corporation (IFC) | eligible | |
| guarantee | 298 | InfraZamin Pakistan | inconclusive | fits if the geography were within Pakistan (the deal says Vietnam) |
| guarantee | 299 | African Guarantee Fund for SMEs | inconclusive | fits if the ticket size were at most $1M or at most $5M (the deal says $10M) |
| senior debt | 299 | Land Bank of the Philippines | inconclusive | fits if the geography were within Philippines (the deal says Vietnam); fits if the ticket size were $50k to $2M (the deal says $20M) |
| mezzanine | 299 | JICA | inconclusive | fits if the ticket size were at least $10M (the deal says $5M) |

---

## 4. SatIR and VERDICT, and how they map here

### 4.1 SatIR

SatIR (<https://arxiv.org/abs/2604.08849>) treats clinical-trial retrieval as constraint satisfaction. Trial eligibility criteria are compiled into structured constraints stored in a database, and the patient record into facts. A SatIR pass returns every trial whose constraints the patient does not contradict. Criteria that cannot be translated are dropped rather than guessed, so the pass errs on the side of keeping a trial: its job is recall, and precision is left to later stages.

### 4.2 VERDICT

VERDICT (<https://arxiv.org/abs/2609.03366>) makes the per-trial decision accountable. An LLM only translates criteria and patient facts into formulas; an SMT solver (Z3) decides. Each condition is observed, imputed or unresolved, so the decision states what it assumed. MaxSMT finds the smallest set of patient facts whose change would flip the decision, which gives an actionable, counterfactual rationale. Because the solver, not the LLM, decides, the rationale is faithful by construction and the decision is repeatable.

### 4.3 Why SatIR fits

Provider = trial, deal = patient. The fit is close:

- **Recall is the right first objective.** Missing a provider costs a fund a possible funder; including an unsuitable one costs an analyst a minute. A first pass that only removes what is provably ruled out is the right shape.
- **Most constraints cannot be translated with confidence.** Like trial criteria, mandate limits are scattered and partly free text. SatIR's rule (drop what you cannot translate, rather than guess) becomes this project's rule: a free-text exclusion is shown, never applied, and a restriction must be validated before it eliminates.
- **SQL is the right engine for 4,667 candidates.** One query per slot, with hierarchy joins through the closure table, runs in about a second and is easy to audit.

**How this project improves on SatIR for this domain.** The SatIR pass is this project's SatIR pass, adapted as follows.

- **Validation gates elimination.** SatIR eliminates on any translated constraint. Here a translated restriction is only a reason to mark a provider `inconclusive` until a person validates it, because the extracted mandate data is thinner and noisier than trial registries, and an analyst would rather see a doubtful provider than lose a real one. As a consequence, today the SatIR pass eliminates no one (no restriction is validated yet).
- **Ranking inside the pass.** SatIR leaves ranking to later stages. Here the SatIR pass also orders survivors by evidence (fields with supporting observed clauses, home or stated market, sector probability, deal count), because the solver only sees the top 300 per slot and something has to choose them. Running the solver on everyone changes recall at 100 by under 2 points (section 8.2).

### 4.4 Why VERDICT fits

- **Decisions have to be checkable.** An analyst needs "ineligible because of this sentence, validated by this person, and it would fit if the deal were in ASEAN+3". MaxSMT pivotal conditions give exactly that.
- **Missing data is the normal case.** VERDICT's observed / imputed / unresolved tiers map directly onto clause states and onto unresolved deal facts.
- **Repeatability.** Two analysts running the same deal must get the same answer. The solver is deterministic; *SatIR@20 → LLM* is not (section 8.4).

**How this project improves on VERDICT for this domain.** The Z3 stage is this project's VERDICT stage, adapted as follows.

- **Translation happens offline, with quote checks.** VERDICT translates criteria per query. Here mandates are translated once, stored, and each clause must quote its source verbatim, so a person can validate a clause once and every later query benefits.
- **Two tiers of hard constraint.** Unvalidated restrictions are solved separately from validated ones; a violation of an unvalidated restriction yields `inconclusive`, not `ineligible`.
- **Restrictions are hard, deal facts are soft.** The MaxSMT problem asks "what is the fewest deal facts that must change for the provider's restrictions to hold", rather than "which criteria does the patient fail". The answer reads naturally to a deal team: "fits if the ticket were at most $250M".
- **A ranking on top of the verdict.** Clinical trials are filtered; providers are also ranked, because a typical slot has hundreds of eligible ones.

### 4.5 What a plain LLM approach does well

A fair comparison matters, and the evaluation includes one: *SatIR@20 → LLM*, in which an LLM reads each provider's whole mandate record and judges fit for the top 20 of the SatIR shortlist. It does several things well:

- It reads context a typed clause has lost. Asked whether "motorcycle finance (any drivetrain)" covers electric two-wheelers, it says yes, which is arguably right; the vocabulary mapping says no.
- It hedges where a typed clause is doubtful: 6 of its 13 `inconclusive` answers in the stress test were on restrictions an audit later found wrong (section 8.3).
- It orders the top more plausibly: under blind grading its top 10 beat the pipeline's (section 8.5).
- It needs no vocabulary, no schema, and no validation step to start being useful.

What it does less well: it is not exact (it rejected 84 of 97 deals that broke a recorded limit and was undecided on the rest), not repeatable (one provider in ten got a different verdict on a plain rerun), not cheap (20 model calls per slot), it cannot look past the 20 providers it is shown, and its rationales are less grounded (81% of claims supported, against 94% for the pipeline). The project's position is that both have a place (section 9).

---

## 5. The verdict, missing data and ranking

### 5.1 The solver encoding

For one provider and one slot (`capstack/verdict.py`):

- Each stated deal fact becomes a Z3 variable with a soft constraint asserting its stated value: set fields (geography, sector, instrument, currency) as an integer equal to the term's index; range fields (ticket, tenor) as a real within the stated range.
- Each `only`/`excludes` restriction that is observed and applies to the slot becomes a hard constraint. For a set field, `only` requires the value to be one of the allowed terms or their ancestors and descendants; `excludes` forbids the term and its descendants. For a range field, several `only` ranges are read as alternatives (the deal has to fit one of them), and `excludes` ranges are forbidden.
- `z3.Optimize` maximises the number of soft constraints kept. Facts that had to change are the pivotal conditions.
- This is solved twice: first with validated restrictions only (a violation means `ineligible`), then, if nothing was violated, with all observed restrictions (a violation means `inconclusive`).

Z3's default context is not thread-safe; concurrent solves crashed the web server, so each solve takes a lock.

### 5.2 Worked example: CGIF and a deal outside ASEAN+3

CGIF's clauses are shown in section 3.3. Take a USD 10M guarantee for a project in Pakistan, with tenor and currency not stated. Running `verdict.decide` on CGIF's 34 current clauses gives:

- **Restriction check.** The `only ASEAN+3` geography clause is a hard constraint. The soft fact "geography = Pakistan" cannot hold with it, so MaxSMT drops it. The ticket fact (USD 10M) is kept: it is within the USD 231.6M guarantee cap.
- **Verdict.** The restriction is not validated, so the verdict is `inconclusive`, with the pivotal condition: *"fits if the geography were within ASEAN+3 (the deal says Pakistan)"*, and the assumption *"A restriction that no one has validated yet says this deal does not fit; validate it to settle the verdict."* With the restriction validated (or the `trust_unvalidated` flag), the verdict is `ineligible` with the same pivotal condition.
- **Unstated deal fields.** Tenor and currency are not in the brief. They constrain nothing, but the assumptions list says *"The brief does not state the tenor; this provider's mandate says: only at most 15 years"* and the same for local currency, so the analyst knows what to ask.
- **Counterfactual.** Change the deal to Vietnam, 7 years, VND: `eligible`, no assumptions. Change it to Pakistan, USD 300M, 18 years: `ineligible` with three pivotal conditions (geography within ASEAN+3; ticket at most $231.6M; tenor at most 15 years). The pivotal list is the fewest facts to change, and undoing them flips the verdict: that is what the restriction stress test checks at scale (section 8.3).

### 5.3 The missing-data policy

Three rules, applied everywhere:

1. **A deal fact the brief does not state constrains nothing.** It may surface the provider's limit as something to ask about.
2. **A provider field with no clause is unresolved, never a conflict.** "No evidence that CGIF works in Pakistan" is an assumption, listed as such, and costs rank, not eligibility.
3. **Geography and instrument are not hard filters by default.** GAIA's `home_market` says where a provider is filed, and DFIs, banks and insurers each use several instruments. Only an observed, validated `only`/`excludes` clause eliminates.

Why: in this data, absence of evidence is mostly absence of research. The evaluation tests the policy directly: switching it off (any field without observed support makes the provider ineligible) rejected 52 of the 151 true investors the solver judged (section 8.2, figure 2).

### 5.4 Ranking

Within each verdict tier, providers are sorted by **rank burden**, lowest first, then by evidence strength:

- **Unproven fit.** Each stated deal field adds `weight × (1 − evidence weight)`. Field weights: geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5 (not knowing whether a provider works in the country matters more than not knowing its tenor). Evidence weight: 0 for nothing known, 0.15 for a category default, 0.35 / 0.6 / 0.8 for low / medium / high confidence observed evidence, 1 for a validated clause; set-valued matches through a broader ancestor are discounted a little (for example "emerging markets" counts for less than "Vietnam").
- **Deal-count prior.** Minus `1.6 × log2(1 + n)`, where `n` is the provider's recorded deals in the deal's country with a compatible instrument. Each doubling of the deal count is worth 1.6 points, roughly the cost of an unknown geography.

The field weights are a first guess. The prior weight was chosen on an earlier held-out sample; section 8.2.1 shows how recall moves with it. The prior favours incumbents, which is useful when the question is "who will most likely say yes" and harmful when it is "who have we not thought of". The web page exposes all seven weights; setting "Past deals (bonus)" to 0 removes it, and the page re-ranks without re-running the search.

---

## 6. The solver tests

`tests/test_verdict.py` has 13 tests over a 12-term in-memory vocabulary; they need no database and run in 0.05 seconds (`.venv/bin/python -m pytest tests -q`: 13 passed).

| # | Test | What it checks | Property |
|---|---|---|---|
| 1 | `test_no_clauses_is_eligible_with_assumptions` | A provider with no clauses is `eligible` with three assumptions (geography, instrument, ticket). | Missing data is an assumption, not a rejection. |
| 2 | `test_only_clause_covers_descendant` | `only ASEAN+3` accepts a Vietnam deal and counts as support. | Hierarchical matching through the vocabulary. |
| 3 | `test_unvalidated_restriction_is_inconclusive_not_ineligible` | The same clause on a Pakistan deal gives `inconclusive`, with geography pivotal. | An unvalidated extraction cannot eliminate. |
| 4 | `test_validated_restriction_is_ineligible` | Once validated, `ineligible`, and the pivotal text names ASEAN+3. | Validated restrictions are hard; the rationale names the violated limit. |
| 5 | `test_trust_unvalidated_flag` | With the evaluation flag, an unvalidated restriction eliminates. | The ablation switch works as specified. |
| 6 | `test_unresolved_deal_field_never_conflicts` | A validated geography limit with no stated deal geography gives `eligible` plus a `deal_unresolved` assumption. | Unstated deal facts constrain nothing. |
| 7 | `test_ticket_only_range_and_pivot` | A validated USD 20–50M range rejects USD 10M and accepts USD 30M. | Range constraints in the real-valued encoding. |
| 8 | `test_allows_range_outside_is_only_an_assumption` | An observed (not stated) range that the ticket falls outside is `missing` evidence, not a conflict. | Polarity: observed behaviour never restricts. |
| 9 | `test_excludes_instrument_and_slot_scoping` | `excludes equity` rejects the equity slot, not the guarantee slot; a ticket limit scoped to equity does not apply to a guarantee. | Slot scoping: one provider, different verdicts per slot. |
| 10 | `test_imputed_counts_as_assumption_and_ranks_below_observed` | A category default is reported as imputed and ranks below observed evidence. | The observed / imputed distinction reaches the ranking. |
| 11 | `test_no_missing_policy_ablation` | With the ablation on, a provider with no clauses is `ineligible`. | The ablation is the strict reading it claims to be. |
| 12 | `test_ranking_weights_can_be_overridden` | Default weights rank known-geography above known-ticket; overriding them reverses it; an unknown weight name raises. | Weights are explicit, adjustable and validated. |
| 13 | `test_deal_count_bonus_breaks_ties` | More recorded deals lower the rank burden; the default weight is applied as `1.6 × log2(1 + n)`. | The prior is monotone and matches its specification. |

---

## 7. The web app

A single page served by FastAPI (`capstack/app.py`, `web/index.html`). The screenshots use the illustrative XanhMoto brief in `examples/brief_vietnam_e2w.txt` and were taken by `scripts/make_screenshots.sh`.

![Overview](img/ui_overview.png)

*Figure A. The analyst pastes a brief (top) and presses "Find providers". The intake took 23 seconds; the chips show the whole-deal facts it read (Vietnam; electric two-wheelers; battery swapping), and hovering a chip shows the words in the brief it came from. One tab per capital-stack slot. For the senior-debt slot, all 4,667 providers survived the SatIR pass; the 300 strongest were checked by the solver (298 eligible, 2 inconclusive). Each row shows the verdict, six "fit by field" chips (green: supported by evidence; amber: category default; grey: no evidence; dashed: not in the brief), the number of assumptions and the rank score (lower is better).*

![Results](img/ui_results.png)

*Figure B. The senior-debt list. IFC ranks first with every chip but sector green, then FMO, Proparco, Norfund, BII, DFC, DEG and Vietnamese banks. Rows 8 and 10 are two GAIA rows for the same bank (VPBank) that the de-duplication did not merge: a data issue the page makes visible.*

![Evidence](img/ui_evidence.png)

*Figure C. Expanding a row. The LLM rationale (top) is written only from the solver trace. Below it, one card per field shows the clause that supports the fit, with its quote, source kind, confidence, date and validation state: 104 recorded deals in Vietnam (past deals, high), 350 senior-debt deals, IFC's own statement that it "has provided financing in 74 local currencies" with a link to the source page, a ticket range labelled as an observed range rather than a limit, and an interview quote for tenor. Sector has no evidence either way, which becomes the first item under "Assumptions and things to check", followed by IFC's free-text exclusions, which the solver cannot check.*

![Guarantee slot](img/ui_guarantee_slot.png)

*Figure D. The guarantee slot. Tenor and currency are not in the brief (dashed chips). IFC again ranks first on 31 recorded guarantee deals. CGIF, the region's specialist bond guarantor, is ninth, behind DEG, DFC, two Vietnamese financial institutions and two Japanese regional banks (The Nishi-Nippon City Bank and Shiga Bank) whose chips show evidence on geography, sector and instrument. This is the ranking weakness that the evaluation measures: the order inside the eligible set follows how much evidence a row has, not how likely the provider is to do this deal.*

![Chip hover](img/ui_chip_hover.png)

*Figure A2. Hovering (or tabbing to) a fact chip shows the words in the brief it was read from: here the currency chip, read from "preferably in Vietnamese dong". Every fact the intake extracts carries such a quote; a fact with no supporting words in the brief is dropped.*

![Weights](img/ui_weights.png)

*Figure E. The ranking-weights panel, with the defaults: geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5, past deals (bonus) 1.6. The text explains the formula. Changing a weight re-ranks the current results in the browser without another search.*

Each restriction in an expanded row also has a "Mark as validated" button, which sets `validated_by`/`validated_at` and writes `data/curation/validations.csv` so the validation survives a rebuild.

---

## 8. Evaluation

### 8.1 Setup

There is no expert-labelled set of "right" providers for a deal, so the evaluation uses five tests that each answer one question without one. All numbers are recomputed from the CSV files in `eval/results/`; [09_evaluation.md](09_evaluation.md) has the full tables. The database evaluated is the one described in section 3. The audit of section 8.3 was applied after the evaluation; re-running the held-out test on the audited database moved the true investor by one rank in 9 of 161 deals and changed nothing else.

**Systems compared:**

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

The two lookups have no mandate knowledge; they are a floor.

**How the LLM baselines were run.** The API key ran out of credit during the evaluation, so each of its model calls (baselines, stress-test answers, consistency runs, rationales; not the case-study intake, which was reused from an earlier API run) was written to a file as a task (system prompt, input, answer schema) and answered by a Claude Code subagent under written rules; a harness (`eval/offline.py`) validates each answer and finishes the stage as it would with an API answer. Consequences: the model is the one behind the subagents, not a pinned API model; there are no token or cost figures; tasks without tools were answered in batches, so a worker saw other tasks of its batch; and samples are small (*Embed@100 → LLM* on 30 held-out deals, *SatIR@20 → LLM* on 20, *LLM + web* and *LLM agent (SQL + web)* on 15; one judge answer per stress-test deal). The agent reached the database only through a wrapper that logs queries, enforces the budget and blocks the tables holding dossier text.

**Grading.** The systems under test all use Claude, so the blind grading of plausibility (8.2.2, 8.5) and grounding (8.6) was done by a GPT model (GPT-6 Luna, medium reasoning effort) through Codex. Without an OpenAI API key it ran as batches of at most 20 tasks, each graded by a fresh agent with no web access and no knowledge of which system proposed what; all 1,635 tasks were graded. As a check, the grader gave the true investor of a held-out deal grade 2 or 3 in 23 of 24 cases. The evaluation ran on the database committed at `1f0c669`; the GAIA database has since been extended for Hyfin's own use and is not part of it.

### 8.2 Held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did it?

**Method.** 161 disclosed deals from 64 investors, at most 5 per investor, were removed from a copy of the database; every clause derived from deal history was rebuilt without them (292 such clauses in the main database, 151 in the copy) and 49 clauses whose quote names a held-out counterparty were removed. 40 of the 64 investors have no deal left in the copy. Each deal ran as a one-slot structured deal (no intake).

| n = 161 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| *Overall deal-count lookup* | 15.5% | 31.1% | 50.9% | 55.9% | 55.9% |
| *Deal-count lookup* | 26.7% | 36.0% | 40.4% | 40.4% | 40.4% |
| *SatIR only* | 20.5% | 28.6% | 45.3% | 65.2% | 74.5% |
| *SatIR@300 → VERDICT* | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |
| *SatIR@300 → VERDICT*, strict on missing data | 23.6% | 33.5% | 44.7% | 68.3% | **85.1%** |
| *SatIR@all → VERDICT* | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |
| *SatIR@300 → VERDICT*, unvalidated restrictions eliminate | **28.0%** | **41.0%** | **56.5%** | **70.2%** | **85.1%** |

| The 15 deals every LLM baseline answered | top 5 | top 10 | top 20 |
|---|---|---|---|
| *Deal-count lookup* | **73.3%** | **73.3%** | 73.3% |
| *SatIR only* | 46.7% | 60.0% | **86.7%** |
| *SatIR@300 → VERDICT* | **73.3%** | **73.3%** | **86.7%** |
| *SatIR@20 → LLM* | 53.3% | 66.7% | **86.7%** |
| *LLM agent (SQL + web)* | 53.3% | **73.3%** | 73.3% |
| *LLM + web* | 13.3% | 26.7% | 33.3% |
| *Embed@100 → LLM* | 6.7% | 6.7% | 6.7% |

![Recall on held-out deals](img/chart_recall_heldout.png)

*Figure 1. Recall at k. Left: all 161 deals. Right: the 15 deals every LLM baseline answered; these baselines return 20 to 25 providers, so their curves are flat after that.*

**Results.**

- **Recall of the SatIR pass is total.** 161 of 161 true investors survived it. Median rank in the shortlist: 27 of 4,667.
- **The solver stage helps at every depth.** *SatIR@300 → VERDICT* beats *SatIR only* by 5 to 12 points from top 5 to top 100.
- ***SatIR@300 → VERDICT* matches the deal-count lookup at the very top and passes it below** (28.0% against 26.7% at top 5, 41.0% against 36.0% at top 10). The lookup stops at 40%: it cannot find an investor with no other deal in that country. For the 96 deals whose investor has fewer than ten recorded deals, *SatIR@300 → VERDICT* finds 53% in the top 50 against 8% for the lookup.
- **No LLM baseline beats *SatIR@300 → VERDICT* on the deals they answered.** *SatIR@20 → LLM* is bounded by the 20 providers it is given. The agent found 11 of 15, but in 9 of those the text it saw named the true investor together with the deal's counterparty or amount, so its number is an upper bound. Web search alone named 52 institutions that are not in the database and found a third of the investors. *Embed@100 → LLM* failed: three facts about a deal are not close, in embedding space, to the right provider's description. The subset is small and easy (the lookup scores 73%), so this is weak evidence.
- **The 300-provider cut is free here** (*SatIR@all → VERDICT* is identical up to top 100), and ***SatIR@300 → VERDICT*, unvalidated restrictions eliminate equals *SatIR@300 → VERDICT***: the checkable restrictions never touch these deals.

![Missing-data ablation](img/chart_missing_policy.png)

*Figure 2. Share of true investors (among those the solver judged) that came out ineligible. With the missing-data policy: 0 of 151. Without: 52 of 151.*

#### 8.2.1 The deal-count prior

![Deal-count prior](img/chart_dealcount.png)

*Figure 3. Held-out recall as the weight of the deal-count prior grows, all 161 deals.*

The weight (section 5.4) was not re-tuned on these deals. Raising it from 0.05 to 1.6 lifts top-5 recall from 23.0% to 28.0% and top-10 from 37.3% to 41.0%, and changes nothing from top 50 down: the prior re-orders the head of the list among providers the verdict already put there. It does nothing for investors with no remaining deals, by construction.

#### 8.2.2 The held-out top 10, graded

One known investor per deal undercounts: other providers in a top 10 may be just as good. The GPT grader graded every provider in each system's held-out top 10 (835 pairs) for plausibility, 0 to 3.

| nDCG@10 | *LLM agent (SQL + web)* | *SatIR@20 → LLM* | *LLM + web* | *SatIR@300 → VERDICT* | *SatIR only* | *Deal-count lookup* | *Embed@100 → LLM* |
|---|---|---|---|---|---|---|---|
| The 15 deals all systems answered | **0.76** | 0.72 | 0.70 | 0.66 | 0.64 | 0.59 | 0.59 |
| The 30-deal sample | | | | **0.71** | 0.69 | 0.68 | 0.65 |

The LLM systems' top 10s are graded more plausible than the pipeline's, although the pipeline finds the historical investor as often or more often. Differences are small, on 15 to 30 deals.

### 8.3 Restriction stress test, and an audit of the restrictions

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each checkable restriction: a control deal that satisfies all of the provider's restrictions, and violating deals that differ from it in exactly one fact. Restrictions treated as correct for the test. 58 restrictions at 47 providers, 58 control and 97 violating deals; 19 restrictions at 6 providers were left out because several different limits on one field are read as alternatives, so no single one can be violated in isolation. *SatIR@20 → LLM* answered each deal once.

| | Z3 solver | SatIR pass | *SatIR@20 → LLM* |
|---|---|---|---|
| Violating deals rejected | 97 / 97 | 97 / 97 | 84 / 97 (13 inconclusive, 0 eligible) |
| Controls accepted | 58 / 58 | 58 / 58 | 57 / 58 |
| Pivotal condition names the changed fact | 97 / 97 | n/a | n/a |

![Restriction stress test](img/chart_restrictions.png)

*Figure 4. Share of violating deals rejected and controls accepted.*

The solver is exact, and its pivotal condition named the changed fact every time: the counterfactual faithfulness check.

**The audit.** An independent agent then checked 60 checkable restrictions against the institutions' current documents: **16 right, 21 wrong, 19 partly right, 4 undecided.** Nearly all the wrong and partly-right ones are one product's or programme's terms recorded as an institution-wide rule: a tenor cap from a single loan product, a ticket range from one lending window, and a "never India" for a fund whose board approved a USD 200 million India facility in 2025. Of the 58 restrictions in the stress test, 14 were judged wrong and 11 partly right.

This changes how the table above should be read. The solver's 97 of 97 is faithfulness to the clauses, not correctness about the world; on the wrong restrictions, exact means exactly wrong. *SatIR@20 → LLM*'s hedging tracked the problem only loosely: 6 of its 13 `inconclusive` answers were on restrictions the audit found wrong, but it also rejected 19 of the 25 deals that broke a wrong restriction. Neither system can tell a bad clause from a good one. The design's answer is the rule that a restriction eliminates only after a person validates it, and the audit shows that rule is doing real work: under *SatIR@300 → VERDICT*, unvalidated restrictions eliminate, a third of the checkable restrictions would reject providers for limits they do not have.

The 21 wrong restrictions are now quarantined. The 16 right ones are recorded but not yet validated, because the audit was done by an agent and validation is a person's decision.

### 8.4 Consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs, first two slots each; rerun the same parsed deal, and reword the brief twice and re-read it. Each of *SatIR@20 → LLM*'s runs of a slot was answered by a different worker.

| | *SatIR@300 → VERDICT* | *SatIR@20 → LLM* |
|---|---|---|
| Rerun: top-10 overlap (Jaccard) | 1.00 | 0.80 |
| Rerun: same verdict per provider | 100% | 89.2% |
| Paraphrase: top-10 overlap | 1.00 | 0.87 |
| Paraphrase: same verdict per provider | 100% | 90.0% |

![Consistency](img/chart_consistency.png)

*Figure 5. Consistency under rerun and paraphrase.*

Everything after the intake is deterministic, so *SatIR@300 → VERDICT*'s rerun figures hold by construction. Its paraphrase figures are not informative in this run: the reworded briefs of two of the three deals were read by one worker in one batch, which extracted identical facts from each wording, so the intake's variance was not measured. *SatIR@20 → LLM*'s figures are: on identical input, one provider in ten gets a different verdict.

### 8.5 Data-room case studies, blind-graded

**Question.** On real briefs, are the top 10 plausible?

**Method.** Seven data rooms condensed into briefs, 11 slots. All nine systems got the same parsed deal. Each system's top 10 per slot is pooled (360 provider-slot pairs) and graded 0 to 3 by the GPT model, blind to which system proposed which provider.

| Mean over 11 slots | Mean grade | Share graded 2 or 3 | nDCG@10 |
|---|---|---|---|
| *LLM agent (SQL + web)* | **2.15** | **0.81** | **0.68** |
| *SatIR@20 → LLM* | 2.06 | 0.77 | 0.67 |
| *SatIR@300 → VERDICT* | 1.90 | 0.67 | 0.60 |
| *LLM + web* | 1.95 | 0.75 | 0.59 |
| *SatIR only* | 1.83 | 0.63 | 0.55 |
| *Embed@100 → LLM* | 1.60 | 0.52 | 0.47 |

![Case studies](img/chart_casestudy.png)

*Figure 6. Precision@10 and nDCG@10 per system, n = 11 slots, GPT grader.*

The agent and *SatIR@20 → LLM* produce the most plausible top 10s; the pipeline is a step behind them and ahead of the SatIR pass and *Embed@100 → LLM*. *SatIR@20 → LLM* re-orders the same 20 providers the SatIR pass found, so its lead is ordering: it weighs soft signals, such as a provider's known appetite or its size against the deal, that the hand-weighted ranking does not. The agent's lead is partly reach, since it can pick providers the shortlist ranks low. Coverage does not explain the gap: the agent's picks have less direct evidence than the pipeline's (3.6 against 4.6 fields) and are still graded higher.

One result needs no grader. Of 14 funders that the data rooms name and that resolve to the database, *SatIR@300 → VERDICT* ranks 5 in its top 10, 6 in its top 20 and 9 in its top 50; *SatIR only* 3 / 4 / 7; the agent 5 / 9 / 10; *SatIR@20 → LLM* 4 of its 20; *Embed@100 → LLM* 2 / 3 / 3; and web search 8 in its 25. Web search does well here because a company's existing funders are in its press coverage, which the search returned without the company being named.

### 8.6 Grounding of rationales

**Question.** Is every claim in a written rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot for each of the five systems that write one (440 in total); a GPT model splits each into claims and checks them against what the writer had: the solver trace (*SatIR@300 → VERDICT*), the mandate record (*SatIR@20 → LLM*), the retrieved documents (*Embed@100 → LLM*), the reported search excerpts (*LLM + web*), the logged SQL rows and excerpts (*LLM agent (SQL + web)*).

| | Claims | Supported | Contradicted | Fully supported (of 88) |
|---|---|---|---|---|
| *SatIR@300 → VERDICT* | 624 | **93.9%** | **0** | **57** |
| *SatIR@20 → LLM* | 494 | 81.2% | 9 | 30 |
| *Embed@100 → LLM* | 265 | 80.4% | 3 | 52 |
| *LLM agent (SQL + web)* | 371 | 68.5% | 5 | 25 |
| *LLM + web* | 226 | 52.2% | 3 | 28 |

![Grounding](img/chart_grounding.png)

*Figure 7. Share of claims supported and of rationales with every claim supported, GPT grader.*

The pipeline writes its rationale from the solver trace, so every claim has a row behind it: the most claims, the highest share supported, none contradicted. *SatIR@20 → LLM* draws on the same mandate record but adds what it knows, and nine of its claims contradict the record. The web and agent baselines keep only short excerpts, so for them "unsupported" often means "not in the excerpt", not "false".

### 8.7 Speed

Without the intake, *SatIR@300 → VERDICT* took 0.3 seconds per one-slot held-out deal and *SatIR only* 0.6 seconds. The LLM baselines were run offline and were not timed; *SatIR@20 → LLM* needs 20 model calls per slot and the agent up to 17 tool calls. The intake took 23 seconds on the example brief.

---

## 9. Discussion

### 9.1 Where the formal machinery earns its complexity

- **Recall guarantee.** The SatIR pass never dropped a true investor in 161 deals, and cannot by construction until a person validates a restriction. An analyst can trust that absence from the list means "ruled out by a sentence someone checked", not "the model did not think of it".
- **The missing-data result.** A strict reading rejects 34% of true investors. Making "unknown" an explicit, displayed assumption is the most useful idea in the project, and it needs the observed / imputed / unresolved structure to work.
- **Ranking, with clean deal data.** The pipeline ranks better than the SatIR pass alone at every depth and better than a deal-count lookup from the top 5 down; most of its margin is for investors with few recorded deals, where a lookup has nothing to go on.
- **Exact, repeatable, explainable verdicts.** 97 of 97 violations rejected, 58 of 58 controls accepted, the changed fact named every time, and identical on every run. *SatIR@20 → LLM* is undecided on 13% of violations and changes its verdict on one provider in ten between runs.
- **Speed and cost.** Sub-second per slot after the intake, against tens of model calls per slot for a judge or an agent; the solver looks at 300 providers per slot, *SatIR@20 → LLM* at 20.
- **Grounded explanations.** The pipeline's rationales had 93.9% of claims supported and none contradicted, against 81.2% and nine contradicted for *SatIR@20 → LLM* (section 8.6).
- **Provenance.** Every chip in the web page links to a clause with a quote, a source kind and a date. This is what made the audit possible: each restriction could be checked against its own quote and link.

### 9.2 Where it does not

- **The clauses are the weak point.** A third of the checkable restrictions were wrong and another third only partly right, and the solver applied all of them exactly. Mechanical quote-checking catches invented quotes; it does not catch a true quote about one product being read as a rule for the institution. Extraction that asks "what does this limit apply to" would help; validation by a person is the intended fix; neither has happened, so no real deal has produced an `ineligible` verdict.
- **Typed clauses lose context.** *SatIR@20 → LLM*'s `inconclusive` answers were often better readings of the source than the clause. A scope field richer than "which instrument" (which product, which window, which programme) is the missing piece of the clause model.
- **Dependence on uneven data.** 82% of providers have no direct evidence at all, and all recorded deals come from 68 investors. The held-out test therefore measures ranking among documented investors; for an investor with one to three recorded deals *SatIR@300 → VERDICT* reaches the top 10 one time in ten ([10_data_coverage.md](10_data_coverage.md)).
- **Ordering the top.** Graded for plausibility, *SatIR@20 → LLM*'s and the agent's top 10s beat the pipeline's on the case studies (nDCG 0.67 and 0.68 against 0.60) and on held-out deals (0.72 and 0.76 against 0.66 on the same 15 deals). The ranking is a hand-weighted count of documented fit, and documentation is not appetite.

### 9.3 The design this points to

Keep the SatIR pass and the solver for what they are good at: deciding membership, applying validated limits exactly, listing assumptions, and producing pivotal conditions. Use an LLM where reading matters: at extraction time, to record what a limit applies to, and at review time, as a second reader that flags clauses whose quote does not support their scope (*SatIR@20 → LLM*'s hedging and the audit both did this after the fact). And hand the ordering of the eligible top, say the first 20 to 50 per slot, to an LLM given the solver's trace and evidence: the grading shows an LLM orders the top more plausibly, and giving it the trace keeps its rationale grounded, which is where the plain judge lost ground (nine contradicted claims). The pipeline still finds the historical investor as often as any LLM baseline, so the ordering stage should re-rank the solver's eligible list, not replace the search.

---

## 10. Limitations, cost, reproduction and future work

### 10.1 Limitations and threats to validity

- **Silver labels.** Held-out deals have one known investor each; other good candidates count as misses. 111 of the 161 come from GAIA dossiers and 50 from DFI disclosures, and the systems do much better on the DFI deals (*SatIR@300 → VERDICT* top 10: 72.0% against 27.0%).
- **Leakage.** Clauses extracted by the LLM from dossier and research text, and the web clauses, were not rebuilt for the held-out copy. 49 clauses naming a held-out counterparty were removed; a cruder word-match still flags 22 of 161 deals, on which recall is no higher. The agent and *LLM + web* can find the deal itself.
- **Offline LLM runs.** The LLM baselines and *SatIR@20 → LLM* were answered by subagents, in batches, on small samples, without a pinned model or cost figures. The paraphrase test of the intake is uninformative.
- **One model grader.** Plausibility and grounding rest on one GPT model, run as batched agents rather than one API call per task; no person has graded anything, and the grader's agreement with a person is unknown.
- **Restrictions.** The stress test assumes they are right, and the audit shows a third are not. The audit was done by an agent; 16 restrictions it did not cover remain unchecked.
- **The prior weight** was chosen on an earlier sample of held-out deals that overlaps this one.
- **Data quality.** Unmerged duplicates remain (two VPBank rows in figure B); ticket size, tenor and currency are empty for most providers; the vocabulary misses some distinctions (motorcycle finance against electric two-wheelers).
- **Operations.** The local Postgres container crashed several times under evaluation load, cause unknown; runs were completed with retries.

### 10.2 Cost

| Item | How | Cost |
|---|---|---|
| Bulk mandate extraction (939 providers) | Claude Sonnet 5.5, API | about USD 12 |
| Web enrichment (677 institutions researched) | Claude Sonnet 5.5 with web search | about USD 46 at list prices for the first 162 institutions; not recorded for the rest |
| Evaluation: *SatIR@20 → LLM*, *Embed@100 → LLM*, *LLM + web*, *LLM agent (SQL + web)*, case studies, stress-test answers, consistency | subagents, through the offline harness | not metered; the same stages through the API are estimated at USD 130 |

At query time the pipeline costs one intake call and, optionally, one rationale call per slot.

### 10.3 Reproduction

```bash
./scripts/run.sh
.venv/bin/python -m pytest tests -q
.venv/bin/python eval/charts.py
```

`run.sh` starts Postgres in Docker, creates the environment and starts the web app; on a machine without Docker, `./scripts/cloud_setup.sh` installs Postgres, restores the database from `data/db/gaia224v.sql.gz` and rebuilds the evaluation copy. `charts.py` redraws the figures from the result CSVs (no database, no API). The full evaluation sequence, including which scripts call a model and how to run them without an API key, is in [09_evaluation.md](09_evaluation.md#reproducing). The data-room briefs, interviews and the GAIA snapshot are private.

### 10.4 Future work

1. **The LLM re-ranking stage** of section 9.3, on the solver's eligible top, evaluated on a fresh held-out split and the case studies.
2. **A person validates the 16 restrictions the audit found right**, and corrects the 19 partly-right ones; only then can the solver return `ineligible` on a real deal.
3. **Scope in the clause model**: record which product, window or programme a limit applies to, and re-extract the restrictions with that question asked.
4. **Even enrichment**: 294 focus-cohort providers with two or three evidenced fields are not yet researched.
5. **Human blinded preference test**: analysts compare the pipeline's and an LLM's top 10 on real briefs, without labels.
6. **More of the vocabulary**: common free-text exclusions (coal, fossil fuels, minimum ratings) as terms the solver can check, and a fix for the motorcycle-finance mapping.
7. **Partial participation**: a provider whose maximum ticket is below the slot could still join a syndicate; today that is read as not fitting.
8. **Write-back** of validated clauses, merges and aliases to the source database, through an audited path.

---

## 11. AI declaration

We used Claude (Anthropic), through Claude Code, throughout the project:

- **Implementation.** It wrote most of the code: the import and clause-building scripts, the SatIR pass, the Z3 encoding, the intake and rationale prompts, the web app and the 13 solver tests. We specified the design and reviewed the code.
- **Knowledge base.** It ran the LLM extraction of mandate clauses from GAIA text and the web research on 677 institutions, under mechanical verbatim-quote checks, and wrote the curation files (duplicate merges, review categories, deal direction). These were reviewed by a subagent, not by a person.
- **Evaluation harness.** It designed and built the five tests and the four LLM baselines, and the offline harness through which Claude subagents answered the baselines' model calls when API credit ran out.
- **Components of the system.** Claude models are the pipeline's intake and rationale writer and the model behind every LLM baseline, which is why grading went to a different model family.
- **Independent checks.** A separate agent audited the solver-checkable restrictions; OpenAI's GPT-6 Luna, through Codex, did the blind grading.
- **Analysis and writing.** It computed the results, drew the figures and drafted this report and the documentation, which we edited.
- **Engineering.** It debugged the database, the solver threading and the cloud setup.
