# A capital-stack compiler: constraint-satisfaction retrieval and solver-backed verdicts for climate-finance matching

CS224V (Agentic AI), Stanford, Fall 2026. Final project report.
Code: <https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler> (private). Detailed evaluation: [09_evaluation.md](09_evaluation.md). Build notes: [08_as_built.md](08_as_built.md).

**Summary.** An analyst at a fund manager that finances climate assets in Asia and Africa (electric two-wheelers, rooftop solar, battery swapping) pastes a deal brief. The system returns, for each slot of the deal's capital stack, a ranked list of capital providers drawn from 4,667 institutions, each with a verdict (eligible, inconclusive or ineligible), the evidence for each part of the fit, what was assumed, and the one fact that would change the verdict. It adapts two course papers. From SatIR it takes the idea of compiling eligibility into a high-recall SQL pass that never drops a candidate on missing information. From VERDICT it takes the idea that an LLM should only translate, and a solver (here Z3 with MaxSMT) should decide and explain. On 329 held-out past deals the SQL pass never eliminated the investor that actually did the deal; the solver handled 65 of 65 restriction violations exactly and named the violated fact every time; and treating missing data as an assumption instead of a rejection kept the 31% of true investors that a strict reading would have thrown out. The formal machinery does not rank the very top better: a lookup of who has done the most deals in the country wins the top 5, and an LLM judge produces a more plausible top 10 under blind grading. A web-enrichment pass made held-out recall worse, because it documented only the largest institutions. The results point to a hybrid: the solver decides who is in and why, and something else orders the top.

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
    C --> D["Deal history<br/>1,453 deals<br/>(load_deals.py)"]
    C --> E["Clause extraction<br/>GAIA fields, tags, regulatory map,<br/>deal history, interviews,<br/>LLM over GAIA text<br/>(build_clauses.py, extract_mandates.py)"]
    D --> E
    E --> F["Web enrichment<br/>162 institutions, quotes verified<br/>(enrich_web.py)"]
    F --> G["Category priors<br/>for fields still empty"]
    E --> G
    G --> KB[("kb.mandate_clause<br/>30,864 current clauses")]
  end
  subgraph online["Online pipeline (capstack/)"]
    I["Brief text"] --> J["Intake (LLM)<br/>typed deal facts,<br/>each with a span<br/>(intake.py)"]
    J --> K["SQL shortlist per slot<br/>eliminate only on validated<br/>restrictions (shortlist.py)"]
    K --> L["Z3 MaxSMT verdict<br/>top 300 per slot<br/>(verdict.py)"]
    L --> M["Rank: verdict, unproven fit,<br/>deal-count bonus"]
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

Counts in the local database on 2026-11-13:

| Item | Count |
|---|---|
| Providers | 4,668 (4,667 capital providers); focus cohort with researched mandates: 942 |
| Duplicate groups merged | 93; 183 source ids map to a surviving row |
| Aliases | 1,156 |
| Past deals | 1,453 (9 flagged as implausible amounts) |
| Vocabulary terms | 73 (22 geography, 25 sector, 8 instrument, 18 currency) |
| Current mandate clauses | 30,864: 19,258 observed, 11,606 imputed category defaults |
| Restrictions (`only`/`excludes`, observed) | 154: 60 on fields the solver checks, 94 free-text exclusions; none validated |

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

### 3.4 Vocabulary

Matching is hierarchical: a clause value matches a deal value when it equals it or is an ancestor of it. `kb.vocab_ancestor` is a closure table, so the SQL pass can test ancestry with a join instead of recursion:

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

Deals feed `allows` clauses ("104 recorded deal(s) in Vietnam, 2000–2026"), ticket ranges (10th to 90th percentile, labelled "observed range, not a stated limit"), the ranking bonus (section 5.4), and the held-out evaluation (section 8.2).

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

SatIR (<https://arxiv.org/abs/2604.08849>) treats clinical-trial retrieval as constraint satisfaction. Trial eligibility criteria are compiled into structured constraints stored in a database, and the patient record into facts. A SQL pass returns every trial whose constraints the patient does not contradict. Criteria that cannot be translated are dropped rather than guessed, so the pass errs on the side of keeping a trial: its job is recall, and precision is left to later stages.

### 4.2 VERDICT

VERDICT (<https://arxiv.org/abs/2609.03366>) makes the per-trial decision accountable. An LLM only translates criteria and patient facts into formulas; an SMT solver (Z3) decides. Each condition is observed, imputed or unresolved, so the decision states what it assumed. MaxSMT finds the smallest set of patient facts whose change would flip the decision, which gives an actionable, counterfactual rationale. Because the solver, not the LLM, decides, the rationale is faithful by construction and the decision is repeatable.

### 4.3 Why SatIR fits

Provider = trial, deal = patient. The fit is close:

- **Recall is the right first objective.** Missing a provider costs a fund a possible funder; including an unsuitable one costs an analyst a minute. A first pass that only removes what is provably ruled out is the right shape.
- **Most constraints cannot be translated with confidence.** Like trial criteria, mandate limits are scattered and partly free text. SatIR's rule (drop what you cannot translate, rather than guess) becomes this project's rule: a free-text exclusion is shown, never applied, and a restriction must be validated before it eliminates.
- **SQL is the right engine for 4,667 candidates.** One query per slot, with hierarchy joins through the closure table, runs in about a second and is easy to audit.

**Where this project departs from SatIR.**

- **Validation gates elimination.** SatIR eliminates on any translated constraint. Here a translated restriction is only a reason to mark a provider `inconclusive` until a person validates it, because the extracted mandate data is thinner and noisier than trial registries, and an analyst would rather see a doubtful provider than lose a real one. As a consequence, today the SQL pass eliminates no one (no restriction is validated yet).
- **Ranking inside the pass.** SatIR leaves ranking to later stages. Here the SQL pass also orders survivors by evidence (fields with supporting observed clauses, home or stated market, sector probability, deal count), because the solver only sees the top 300 per slot and something has to choose them. Running the solver on everyone changes recall at 100 by under 2 points (section 8.2).

### 4.4 Why VERDICT fits

- **Decisions have to be checkable.** An analyst needs "ineligible because of this sentence, validated by this person, and it would fit if the deal were in ASEAN+3". MaxSMT pivotal conditions give exactly that.
- **Missing data is the normal case.** VERDICT's observed / imputed / unresolved tiers map directly onto clause states and onto unresolved deal facts.
- **Repeatability.** Two analysts running the same deal must get the same answer. The solver is deterministic; an LLM judge is not (section 8.4).

**Where this project departs from VERDICT.**

- **Translation happens offline, with quote checks.** VERDICT translates criteria per query. Here mandates are translated once, stored, and each clause must quote its source verbatim, so a person can validate a clause once and every later query benefits.
- **Two tiers of hard constraint.** Unvalidated restrictions are solved separately from validated ones; a violation of an unvalidated restriction yields `inconclusive`, not `ineligible`.
- **Restrictions are hard, deal facts are soft.** The MaxSMT problem asks "what is the fewest deal facts that must change for the provider's restrictions to hold", rather than "which criteria does the patient fail". The answer reads naturally to a deal team: "fits if the ticket were at most $250M".
- **A ranking on top of the verdict.** Clinical trials are filtered; providers are also ranked, because a typical slot has hundreds of eligible ones.

### 4.5 What a plain LLM approach does well

A fair comparison matters, and the evaluation includes one: an LLM judge (Claude Opus 5.5) that reads each provider's whole mandate record and judges fit for the top 20 of the SQL shortlist. It does several things well:

- It reads context a typed clause has lost. Asked whether "motorcycle finance (any drivetrain)" covers electric two-wheelers, it says yes, which is arguably right; the vocabulary mapping says no.
- It produces a more plausible top 10 under blind grading (section 8.5).
- It needs no vocabulary, no schema, and no validation step to start being useful.

What it does less well: it is not exact (it accepted 10 of 195 answers on deals that broke a recorded limit), not repeatable (its top 10 changed by 20% on a plain rerun), not cheap (about 75 seconds and 20 Opus calls per slot), cannot look past the 20 providers it is shown, and its rationales are slightly less grounded. The project's position is that both have a place (section 9).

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

Why: in this data, absence of evidence is mostly absence of research. The evaluation tests the policy directly: switching it off (any field without observed support makes the provider ineligible) rejected 82 of the 265 true investors the solver judged (section 8.2, figure 3).

### 5.4 Ranking

Within each verdict tier, providers are sorted by **rank burden**, lowest first, then by evidence strength:

- **Unproven fit.** Each stated deal field adds `weight × (1 − evidence weight)`. Field weights: geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5 (not knowing whether a provider works in the country matters more than not knowing its tenor). Evidence weight: 0 for nothing known, 0.15 for a category default, 0.35 / 0.6 / 0.8 for low / medium / high confidence observed evidence, 1 for a validated clause; set-valued matches through a broader ancestor are discounted a little (for example "emerging markets" counts for less than "Vietnam").
- **Deal-count bonus.** Minus `1.6 × log2(1 + n)`, where `n` is the provider's recorded deals in the deal's country with a compatible instrument. Each doubling of the deal count is worth 1.6 points, roughly the cost of an unknown geography.

The field weights are a first guess. The bonus weight was set by a dev/test protocol on held-out deals (section 8.2.1). The bonus is a prior toward incumbents, which is useful when the question is "who will most likely say yes" and harmful when it is "who have we not thought of". The web page exposes all seven weights; setting "Past deals (bonus)" to 0 removes it, and the page re-ranks without re-running the search.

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
| 13 | `test_deal_count_bonus_breaks_ties` | More recorded deals lower the rank burden; the default weight is applied as `1.6 × log2(1 + n)`. | The bonus is monotone and matches its specification. |

---

## 7. The web app

A single page served by FastAPI (`capstack/app.py`, `web/index.html`). The screenshots use the illustrative XanhMoto brief in `examples/brief_vietnam_e2w.txt` and were taken by `scripts/make_screenshots.sh`.

![Overview](img/ui_overview.png)

*Figure A. The analyst pastes a brief (top) and presses "Find providers". The intake took 23 seconds; the chips show the whole-deal facts it read (Vietnam; electric two-wheelers; battery swapping), and hovering a chip shows the words in the brief it came from. One tab per capital-stack slot. For the senior-debt slot, all 4,667 providers survived the SQL pass; the 300 strongest were checked by the solver (298 eligible, 2 inconclusive). Each row shows the verdict, six "fit by field" chips (green: supported by evidence; amber: category default; grey: no evidence; dashed: not in the brief), the number of assumptions and the rank score (lower is better).*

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

There is no expert-labelled set of "right" providers for a deal, so the evaluation uses five tests that each answer one question without one. All numbers are recomputed from the CSV files in `eval/results/` and `eval/results_v1_before_enrichment/`; [09_evaluation.md](09_evaluation.md) has the full tables.

There were two runs. The **first run** (2026-11-12) used the database as first built. The **second run** (2026-11-13) used it after web enrichment, on the same held-out deals, and is the main result. The LLM judge was not re-run on held-out deals in the second run because of cost; its held-out numbers come from 24 deals of the first run.

**Systems compared:**

| Name | What it is |
|---|---|
| `full` | The pipeline: SQL pass, Z3 verdict for the top 300, ranking. |
| `rules_only` | The SQL pass's own ranking. No solver. |
| `llm_judge` | Claude Opus 5.5 judges the top 20 of the SQL shortlist from each provider's mandate record and re-orders them. |
| `abl_no_missing_policy` | `full`, but a field with no observed evidence makes the provider ineligible. |
| `abl_no_shortlist` | `full`, but the solver runs on every provider, not the top 300. |
| `abl_trust_unvalidated` | `full`, but unvalidated restrictions eliminate. |
| `popularity_overall` | A lookup: providers with the most recorded deals overall. |
| `popularity_country` | A lookup: most recorded deals in the deal's country, ties broken by instrument. |

The two lookups have no mandate knowledge; they are a floor, and a surprisingly strong one.

### 8.2 Held-out deals

**Question.** Given only a past deal's country, instrument and amount, does the system rank the investor that actually did it?

**Method.** 329 disclosed deals from 184 investors, at most 3 per investor, were removed from a copy of the database, and every clause derived from deal history was rebuilt without them (598 such clauses in the main database, 222 in the copy). Each deal ran as a one-slot structured deal (no intake).

| Second run, n = 329 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| `popularity_overall` | 4.6% | 9.1% | 17.0% | 32.2% | 37.7% |
| `popularity_country` | **16.1%** | 22.2% | 26.4% | 28.6% | 28.6% |
| `rules_only` | 8.5% | 15.8% | 26.7% | 45.6% | 54.7% |
| `full` (no bonus) | 7.9% | 13.1% | 26.1% | 52.0% | 70.8% |
| `full` (bonus 1.6)\* | 12.5% | **22.8%** | **29.5%** | **52.6%** | **72.0%** |
| `abl_no_missing_policy` | 7.9% | 12.2% | 23.4% | 51.7% | 69.9% |
| `abl_no_shortlist` | 7.9% | 13.1% | 25.8% | 51.7% | 69.3% |
| `abl_trust_unvalidated` | 7.9% | 13.1% | 26.1% | 52.0% | 70.8% |

\* The bonus weight was chosen on the dev half of these 329 deals (section 8.2.1), so this row is slightly optimistic; the clean comparison is the test-half table in 8.2.1. The ablation rows have no bonus and compare with `full` (no bonus).

![Recall on held-out deals](img/chart_recall_heldout.png)

*Figure 1. Recall at k. Left: second run, all 329 deals. Right: the 24 deals on which the LLM judge ran in the first run; the judge orders only 20 providers, so its curve is flat after 20.*

**Results.**

- **Recall of the SQL pass is total.** 329 of 329 true investors survived it, in both runs. Median rank in the shortlist: 64 of 4,667.
- **The solver stage helps depth.** `full` beats `rules_only` by 6 points at top 50 and 16 at top 100.
- **The lookup wins the very top.** Without the bonus, `popularity_country` has twice `full`'s top-5 recall; with it, `full` still trails at top 5 (12.5% against 16.1%) but matches or passes the lookup from top 10 on. The lookup stops at 29%: it cannot find an investor with no other deal in that country. Split by investor frequency (09, Test 1), for the 218 deals whose investor has 1 to 3 recorded deals `full` finds 36.7% in the top 50 against 5.5% for the lookup.
- **LLM judge (first run, 24 deals):** 16.7% at top 5 against 4.2% for `full`; 29.2% against 54.2% at top 50. Twenty-four deals is too few to call the top-5 gap a result.
- **The 300-provider cut is cheap:** `abl_no_shortlist` is within 2 points at every k up to 100.
- **`abl_trust_unvalidated` equals `full`:** the 60 checkable restrictions almost never touch these deals.

![Missing-data ablation](img/chart_missing_policy.png)

*Figure 3. Share of true investors (among those the solver judged) that came out ineligible. With the missing-data policy: 0. Without: 86 of 266 (first run) and 82 of 265 (second run).*

#### 8.2.1 The deal-count bonus

The first run showed `full` was weak for occasional investors because it treated one recorded deal in the country like eight. The bonus (section 5.4) was added and tuned with a dev/test protocol: the 329 deals were split by a hash into a dev half (161) and a test half (168); weights 0.05 to 3.2 were tried on dev only; 1.6 was chosen (dev recall at 10, 20, 50 and 100 is the same at 1.6 and 3.2) and run once on the test half.

| Test half, n = 168 | top 5 | top 10 | top 20 | top 50 | top 100 |
|---|---|---|---|---|---|
| `popularity_country` | **14.9%** | 21.4% | 25.6% | 27.4% | 27.4% |
| `rules_only` | 9.5% | 16.7% | 25.6% | 43.5% | 53.6% |
| `full`, no bonus | 9.5% | 13.7% | 25.0% | **50.6%** | **72.0%** |
| `full`, bonus 1.6 | 13.7% | **22.0%** | **26.8%** | 48.8% | **72.0%** |

![Deal-count bonus](img/chart_dealcount.png)

*Figure 2. Left: recall on the dev half as the weight grows (0 = no bonus). Right: the untouched test half.*

On test, the bonus raises top-10 recall by 8.3 points to the level of the lookup, costs 1.8 points at top 50, and leaves top 100 unchanged. It does nothing for investors with no remaining deals, by construction.

#### 8.2.2 Before and after web enrichment

![Before and after enrichment](img/chart_enrichment.png)

*Figure 8. Held-out recall in the two runs (same 329 deals, no bonus). Pale: first run.*

**Recall got worse after enrichment, at every cut-off and for both systems** (for `full`: top 20 from 30.7% to 26.1%, top 50 from 55.9% to 52.0%). The cause is clear when deals are split by whether the true investor was enriched: for the 73 deals whose investor was among the 127 enriched institutions, `full`'s median rank improved from 14 to 11; for the other 256, it fell from 54 to 67, and 198 of them got worse. Enrichment documented the large DFIs, development banks and guarantors, and the ranking, which rewards documented fit, pushed everyone else down. This is problem 1.2(1) in action, caused by the project's own enrichment order. It argues for enriching evenly, or for a ranking that does not reward documentation volume as such.

### 8.3 Restriction stress test

**Question.** When a deal breaks a recorded restriction, does each system reject it, and does it leave a compliant deal alone?

**Method.** For each checkable restriction: a control deal that satisfies all of the provider's restrictions, and violating deals that differ from it in exactly one fact. Restrictions treated as correct for the test. The LLM judge answered each deal three times. Second run: 42 restrictions at 34 providers, 42 control and 65 violating deals; 17 restrictions at 5 providers were left out because several different limits on one field are read as alternatives, so no single one can be violated in isolation.

| Second run | Z3 solver | SQL pass | LLM judge (3 answers each) |
|---|---|---|---|
| Violating deals rejected | 65 / 65 | 65 / 65 | 177 / 195 (10 eligible, 8 inconclusive) |
| Controls accepted | 42 / 42 | 42 / 42 | 123 / 126 |
| Pivotal condition names the changed fact | 65 / 65 | n/a | n/a |
| Same answer three times | deterministic | deterministic | 103 / 107 deals |

![Restriction stress test](img/chart_restrictions.png)

*Figure 4. Share of violating deals rejected and controls accepted.*

The solver is exact, and its pivotal condition named the changed fact every time: the counterfactual faithfulness check. The first run (18 restrictions, 29 violating deals) gave the same picture: 29 of 29, and 90.8% for the judge. The judge's misses are mostly defensible readings: it accepted an electric two-wheeler deal for a lender recorded as "motorcycle finance (any drivetrain)" only, and a USD 2.5M loan for LandBank's "maximum of US$2 million per eligible borrower", arguing the cap applies to one programme. In both cases the typed clause may be the thing that is wrong. The solver's advantage here is exactness and repeatability, not a large accuracy gap.

### 8.4 Consistency

**Question.** Does the answer change when the deal does not?

**Method.** Three data-room briefs, first two slots each; rerun the same parsed deal, and paraphrase the brief twice (Claude Sonnet 5.5) and re-read it.

| Second run | `full` | `llm_judge` |
|---|---|---|
| Rerun: top-10 overlap (Jaccard) | 1.00 | 0.80 |
| Rerun: same verdict per provider | 100% | 95.0% |
| Paraphrase: top-10 overlap | 0.82 | 0.77 |
| Paraphrase: same verdict per provider | 99.96% | 93.1% |

![Consistency](img/chart_consistency.png)

*Figure 5. Consistency under rerun and paraphrase.*

Everything after the intake is deterministic, so all of `full`'s paraphrase variation comes from the intake reading different facts (fact overlap 0.89; one BasiGo wording yielded two slots and the others one).

### 8.5 Data-room case studies, blind-graded

**Question.** On real briefs, are the top 10 plausible?

**Method.** Seven data rooms condensed into briefs, 11 slots. All six systems got the same parsed deal. Each system's top 10 per slot was pooled (192 pairs) and graded 0 to 3 by Claude Sonnet 5.5, blind to which system proposed which provider.

| Second run | Mean grade | Precision@10 (grade ≥ 2) | nDCG@10 | Grade 3 (of 110) |
|---|---|---|---|---|
| `llm_judge` | **2.05** | **0.81** | **0.79** | **27** |
| `abl_no_missing_policy` | 1.91 | 0.75 | 0.69 | 22 |
| `full` (bonus 1.6) | 1.87 | 0.75 | 0.67 | 19 |
| `rules_only` | 1.83 | 0.70 | 0.66 | 17 |

![Case studies](img/chart_casestudy.png)

*Figure 6. Precision@10 and nDCG@10 per system, first run (pale) and second run (solid), n = 11 slots.*

The LLM judge leads in both runs. nDCG fell for every system between runs (each run graded its own pool); the grader gave the same grade in 77 of the 95 pairs graded in both runs, so the drop is within noise, but it is not an improvement. Of 14 funders that the data rooms name and that resolve to the database, `full` ranks 4 in its top 10, 6 in its top 20 and 9 in its top 50.

### 8.6 Grounding of rationales

**Question.** Is every claim in a written rationale supported by the evidence its writer was given?

**Method.** The top 8 rationales per slot (88 per system); Claude Sonnet 5.5 split each into claims and checked them against the solver trace (`full`) or the mandate record (`llm_judge`).

| Second run | `full` | `llm_judge` |
|---|---|---|
| Claims supported | 600 / 622 (96.5%) | 598 / 643 (93.0%) |
| Rationales fully supported | 66 / 88 | 51 / 88 |
| Claims contradicted | 0 | 2 |

![Grounding](img/chart_grounding.png)

*Figure 7. Grounding in both runs. The first run's figures are the corrected re-grade (an earlier grading truncated the evidence and unfairly penalised the judge).*

### 8.7 Speed

Without the intake, `full` took 0.7 seconds per one-slot held-out deal and `rules_only` 1.2 seconds (second run); the LLM judge took 75 seconds per deal (first run, 24 deals). The intake took 23 seconds on the example brief.

---

## 9. Discussion

### 9.1 Where the formal machinery earns its complexity

- **Recall guarantee.** The SQL pass never dropped a true investor in 329 deals, and cannot by construction until a person validates a restriction. An analyst can trust that absence from the list means "ruled out by a sentence someone checked", not "the model did not think of it".
- **Exact, repeatable restriction handling.** 65 of 65 violations rejected, 42 of 42 controls accepted, identical on every run. An LLM judge is good (91%) but not exact, and gives different answers to the same question.
- **Faithful pivotal conditions.** The "what would change the verdict" statement is computed, not written, so it is correct whenever the clause is (65 of 65). This is VERDICT's main promise, and it holds.
- **The missing-data result.** The single largest effect in the evaluation: a strict reading rejects about 31% of true investors. Making "unknown" an explicit, displayed assumption is the most useful idea in the project, and it needs the observed / imputed / unresolved structure to work.
- **Speed and cost.** Sub-second per slot for the whole pipeline after the intake, against tens of LLM calls per slot for a judge; the solver can look at 300 providers per slot, the judge at 20.
- **Provenance.** Every chip in the web page links to a clause with a quote, a source kind and a date, and grounding is somewhat better (96.5% against 93.0%).

### 9.2 Where it does not

- **Ranking the very top.** The pipeline's top 5 is worse than a lookup of who has done the most deals in the country, even after the deal-count bonus (13.7% against 14.9% on the test half), and its top 10 is less plausible than the LLM judge's under blind grading in both runs (nDCG 0.67 against 0.79). The ranking is a hand-weighted count of documented fit, and documentation is not appetite.
- **Sensitivity to uneven data.** Enriching the head of the list made recall worse for the rest. A solver is only as good as the clauses it is given, and the ranking amplifies whatever unevenness the clauses have.
- **Typed clauses lose context.** Some of the judge's "errors" in the stress test were better readings of the source than the clause. Validation by a person is the intended fix; none has happened yet, so no real deal has produced an `ineligible` verdict.

### 9.3 The design this points to

A hybrid. Keep the SQL pass and the solver for what they are good at: deciding membership, applying validated limits exactly, listing assumptions, and producing pivotal conditions. Hand the ordering of the eligible top, say the first 20 to 50 per slot, to a component that can weigh soft signals: an LLM judge given the solver's trace and evidence (so its rationale stays grounded), or a ranker learned from deal history. The evaluation shows the parts are complementary: the solver is best below rank 20, the judge and the lookup above it. The deal-count bonus is a small, transparent step in that direction, and it is exposed so an analyst can turn it off.

---

## 10. Limitations, cost, reproduction and future work

### 10.1 Limitations and threats to validity

- **Silver labels.** Held-out deals have one known investor each; other good candidates count as misses. 296 of the 329 come from GAIA dossiers and 33 from DFI disclosures, and the systems do much better on the DFI deals (`full` top 10: 81.8% against 5.4%).
- **Leakage.** Clauses extracted by the LLM from dossier and research text, and the web clauses, were not rebuilt for the held-out copy and may mention held-out deals.
- **Tuning on the test set.** The deal-count weight was chosen on the dev half; only test-half numbers for it are clean.
- **Model graders.** Case studies and grounding are graded by Claude Sonnet 5.5, which shares a model family with the judge; no person has graded anything. The grader agreed with itself on 81% of re-graded pairs.
- **Small samples.** 24 deals for the held-out LLM judge, 11 slots for case studies, 3 briefs for consistency.
- **Restrictions are unvalidated.** The stress test assumes they are right; several web-extracted ones are visibly over-broad (a one-year tenor from a trade-finance product; a USD 10M minimum taken from one JICA country office's page).
- **Data quality.** Unmerged duplicates remain (two VPBank rows in figure B); ticket size, tenor and currency are empty for most providers; the vocabulary misses some distinctions (motorcycle finance against electric two-wheelers).
- **Operations.** The local Postgres container crashed several times under evaluation load, cause unknown; runs were completed with retries.

### 10.2 Cost

| Item | Model | Tokens or cost |
|---|---|---|
| Bulk mandate extraction (939 providers, 3,418 clauses) | Claude Sonnet 5.5 | about USD 12 |
| Web enrichment (162 institutions, 670 clauses) | Claude Sonnet 5.5 with web search | about USD 46 at list prices |
| Evaluation, first run (logged) | Opus 5.5 / Sonnet 5.5 | 5.35M / 1.76M input tokens; 0.32M / 0.18M output; 1,786 calls |
| Evaluation, second run | Opus 5.5 / Sonnet 5.5 | 4.31M / 1.45M input tokens; 0.26M / 0.11M output; 1,351 calls |

The first run's logged usage leaves out runs repeated after crashes. Dollar figures for the evaluation are not given because Opus 5.5 prices were not verified. At query time the pipeline costs one intake call and, optionally, one rationale call per slot.

### 10.3 Reproduction

```bash
docker compose up -d
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp -n .env.example .env
.venv/bin/python scripts/export_snapshot.py
./scripts/build_all.sh
.venv/bin/python -m pytest tests -q
.venv/bin/python -m uvicorn capstack.app:app --port 8000
.venv/bin/python eval/charts.py
```

In order: start Postgres; create the environment; create `.env` (fill in `SUPABASE_DB_URL` and `ANTHROPIC_API_KEY`); export a new snapshot (read-only, only when needed); rebuild the database (no API calls: LLM and web clauses are restored from the snapshot); run the 13 solver tests; start the web app; redraw the figures from the result CSVs (no database, no API). The full evaluation sequence, including which scripts call the API, is in [09_evaluation.md](09_evaluation.md#reproducing). The data-room briefs, interviews and the GAIA snapshot are private and not in the repository.

### 10.4 Future work

1. **Human blinded preference test**: analysts compare the pipeline's and the judge's top 10 on real briefs, without labels.
2. **Validate the 60 checkable restrictions**, starting with the over-broad web extractions; only then can the solver return `ineligible` on a real deal.
3. **Even enrichment** of the remaining focus cohort, then a re-run of the held-out test.
4. **The hybrid ranker** of section 9.3, evaluated on a fresh held-out split.
5. **More of the vocabulary**: common free-text exclusions (coal, fossil fuels, minimum ratings) as terms the solver can check, and a fix for the motorcycle-finance mapping.
6. **Partial participation**: a provider whose maximum ticket is below the slot could still join a syndicate; today that is read as not fitting.
7. **Write-back** of validated clauses, merges and aliases to the source database, through an audited path.
