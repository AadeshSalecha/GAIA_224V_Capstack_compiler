# 08 — As built (updated 2026-11-13)

What exists after the implementation pass, the web enrichment and two evaluation runs, how to run it, where it differs from the plan, and what is not verified. Read this before changing code.

## How to run

Day to day: `./scripts/run.sh` (starts Docker and the database if needed, then the web app; rebuilds nothing). The block below is first-time setup.

```bash
docker compose up -d
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp -n .env.example .env
.venv/bin/python scripts/export_snapshot.py
./scripts/build_all.sh
.venv/bin/python -m uvicorn capstack.app:app --port 8000
```

What each line does (kept out of the block so it can be pasted into zsh, which does not treat `#` as a comment):

1. Starts Postgres 16 on `127.0.0.1:5433`.
2. Creates the Python environment.
3. Creates `.env` from the template only if there is none (`-n` never overwrites). Fill in `SUPABASE_DB_URL` and `ANTHROPIC_API_KEY`.
4. Read-only export from Supabase into `data/snapshot/<date>/`. Only needed for a new snapshot.
5. Rebuilds the local database from the latest snapshot. Only needed after a new snapshot or a curation change.
6. Starts the web app; open http://localhost:8000. If the data is already loaded, lines 1 and 6 are all you need.

A fresh database needs `db/schema.sql` applied once (`docker exec -i gaia224v-db psql -U gaia -d gaia224v < db/schema.sql`). `build_all.sh` truncates and reloads everything, so it is safe to re-run. It makes no API calls: LLM-extracted clauses are restored from `data/snapshot/<date>/llm_clauses.csv`.

Two inputs are not fetched by `export_snapshot.py` and must be copied into `data/snapshot/<date>/extra/` from the private `GAIA_TARA` repository: `dfi_transactions_tara.csv` (branch `main`, `data/dfi_dashboard/`) and `category_priors.csv`, `regulatory_mandate_map.csv` (branch `claude/charming-pasteur-yr9qor`, `data/enrichment/`).

Command line, without the web page:

```bash
.venv/bin/python -m capstack.pipeline --brief-file examples/brief_vietnam_e2w.txt
.venv/bin/python -m capstack.pipeline --deal-json examples/deal_pakistan_solar.json --no-llm-explain
.venv/bin/python -m pytest tests
```

## Code map

| Path | What it does |
|---|---|
| `scripts/export_snapshot.py`, `scripts/sb.py` | Read-only export from Supabase. Every connection sets `default_transaction_read_only=on`. Contact and decision-maker columns are never selected. |
| `scripts/load_gaia.py` | Scope, review categories, backfill, merges, aliases, new providers, labels, evidence, dossiers, vocabulary. Writes `data/snapshot/<date>/import_log.md`. |
| `scripts/load_deals.py` | `gaia.deal_history` from dossier transactions and the DFI file, with the date floor and the sanity cap. |
| `scripts/build_clauses.py` | Clauses from the regulatory map, deal history, GAIA fields and tags; then category priors. |
| `scripts/load_interviews.py` | Interview clauses from `data/private/interviews/*.csv` (git-ignored). |
| `scripts/extract_mandates.py` | LLM extraction for the focus cohort. Costs API money; run by hand. |
| `scripts/llm_clauses_io.py` | Save and restore LLM clauses (including web clauses) so a rebuild does not pay again. |
| `scripts/enrich_web.py` | Web enrichment: Claude Sonnet 5.5 with web search finds published eligibility rules (URL plus verbatim quote) for DFIs, development banks, guarantors and other priority providers; every quote is checked mechanically against the page text, then turned into clauses with the same extraction prompt. Costs API money (about USD 46 for 162 institutions); run by hand. Log: `data/snapshot/<date>/web_enrichment.jsonl`. |
| `scripts/validations.py` | Keeps human validations across rebuilds in `data/curation/validations.csv`, keyed by what the clause says; `build_all.sh` re-applies them. |
| `scripts/list_restrictions.py` | Lists every restriction with its evidence for a person to validate; writes `data/private/restrictions_to_validate.csv`. |
| `scripts/orphan_candidates.py` | Builds the orphan-name list for the check in [01_import.md](01_import.md). |
| `scripts/make_screenshots.sh` | Saves one run of the example brief and takes the web-page screenshots in `docs/img/` with headless Chrome. Needs the web app running. |
| `capstack/intake.py` | Brief → deal facts (LLM, structured output, every fact needs a span of the brief). |
| `capstack/shortlist.py` | The SQL pass: eliminate only on validated restrictions, rank the rest. |
| `capstack/verdict.py` | Z3 MaxSMT per provider and slot: verdict, assumptions, pivotal conditions, ranking. |
| `capstack/explain.py` | Template rationale for every result; LLM rationale for the top 8 per slot. |
| `capstack/pipeline.py` | Orchestration, baselines, ablations, CLI. Writes `run.*`. |
| `capstack/app.py`, `web/index.html` | Local web app. |
| `eval/` | Evaluation scripts (`prepare_heldout.py`, `heldout.py`, `report_heldout.py`, `restrictions.py`, `consistency.py`, `casestudy.py`, shared helpers in `evaldb.py` and `llm.py`) and `charts.py`, which draws `docs/img/chart_*.png` from the result CSVs. Results: `eval/results/` (second run) and `eval/results_v1_before_enrichment/` (first run); see [09_evaluation.md](09_evaluation.md). Runs against a separate copy of the database (`gaia224v_eval`). |

## What is in the database

| Item | Count |
|---|---|
| Providers (`gaia.provider`) | 4,668 (4,740 in scope − 101 merged away + 29 new); 4,667 are capital providers |
| Focus cohort | 942 |
| Merged duplicate groups | 93; 82 more ids that GAIA had merged upstream also resolve through `gaia.provider_id_map` |
| Aliases | 1,156 |
| Deal history | 1,453 deals (117 dated before 2000 dropped; 9 flagged `amount_suspect`) |
| Mandate clauses, current | 30,864: 11,606 imputed category defaults; 19,258 observed (30,383 before the web enrichment) |
| Web-enriched clauses | 670 for 127 institutions (283 from the provider's own site, `stated_mandate`, high confidence; 387 from other sites, `desk_research`, medium) |
| Providers with at least one observed clause | 4,488 |
| Restrictions (`only` / `excludes`, observed) | 154 (48 before the web enrichment): 60 on fields the solver checks, at 39 providers (19 before), and 94 free-text exclusions; none validated yet |

Observed clauses by source: GAIA fields 7,164; GAIA model tags 6,422; desk research (dossier and research text read by the LLM, web pages not on the provider's own site, and a few interview files that are really desk research) 2,859; regulatory rule 1,821; deal history 598; stated mandate (the provider's own website) 283; interviews 76; providers' own decks 35. By extractor: import 26,646; LLM extraction from GAIA text 3,418; web enrichment 670; interview subagents 130.

## How the verdict works

- A deal has whole-deal facts (country, sectors) and per-slot facts (instrument, ticket, tenor, currency). A fact the brief does not state is unresolved and constrains nothing.
- **Shortlist (SQL).** A provider is removed only when a restriction that is `only`/`excludes`, `observed` and human-validated contradicts a stated deal fact. Everything else is kept and ranked.
- **Verdict (Z3).** For the 300 best-ranked providers per slot: restrictions are hard constraints, deal facts are soft, and MaxSMT finds the fewest deal facts that must change. Result: `eligible`; `ineligible` (a validated restriction is violated); or `inconclusive` (only an unvalidated restriction is violated). The violated facts become the pivotal conditions, for example "fits if the geography were within ASEAN+3".
- **Rank.** Eligible first, then by rank burden, then evidence strength. Burden: each stated deal field costs a weight (geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5) times how unproven the fit is (1 for nothing known, 0.85 for a category default, 0.65 / 0.4 / 0.2 for low / medium / high confidence evidence, 0 for a validated clause), minus a deal-count bonus of 1.6 × log2(1 + the provider's recorded deals in the deal's country with a compatible instrument). The field weights are a first guess; the bonus weight was chosen on half of the held-out deals and tested once on the other half ([09_evaluation.md](09_evaluation.md), Test 1b). The bonus favours incumbents; the web page's "Past deals (bonus)" weight can be set to 0.
- **Several limits on one field.** When a provider has more than one `only` range on ticket or tenor (for example per product), the SQL pass and the solver both read them as alternatives: the deal has to fit one. The verdict lists this as an assumption.
- **Free-text exclusions** cannot be checked by the solver. They are listed under "things to check" and never eliminate.
- Since no restriction is validated yet, no provider can come out `ineligible` today. The web page has a "Mark as validated" button on each restriction; `POST /api/validate` does the same.

## For the evaluator

`run.match_run.system` and config flags (pass with `--system` and `--config`, or `pipeline.run(...)`):

| System / flag | Meaning |
|---|---|
| `satir_verdict` | The full pipeline (default). |
| `rules_only` | SQL shortlist ranking only; no solver, no LLM. |
| `llm_judge` | An LLM judges the top `judge_top` (default 20) shortlisted providers from their mandate JSON. |
| `{"no_missing_policy": true}` | Ablation: a field with no observed support makes the provider ineligible. |
| `{"no_shortlist": true}` | Ablation: the solver runs on every provider, not the top 300. |
| `{"trust_unvalidated": true}` | Unvalidated restrictions eliminate too. |
| `{"weights": {"tenor_years": 2}}` | Override ranking weights (fields: `geography`, `instrument`, `sector`, `ticket_usd`, `tenor_years`, `currency`, and `deal_count` for the bonus). The web page has a "Ranking weights" panel that does the same and re-ranks in the browser. |

Use `--deal-json` (shape in `capstack/pipeline.py: deal_from_json`) to run a deal without the LLM intake. Every run writes all shortlist survivors to `run.match_result` (`stage = 'shortlist'`) and upgrades the judged ones to `stage = 'verdict'`. The `llm_judge` baseline was run in the evaluation ([09_evaluation.md](09_evaluation.md)).

## Where the build differs from the plan

- **Regulatory map.** [04_mandate_layer.md](04_mandate_layer.md) describes it as rules for 32 institutions. The file is 32 rows of country × licence class. A binding or comply-or-explain green-finance rule becomes a `sector: allows climate assets` clause for every provider GAIA files in that country with that licence class (1,821 providers), excluding international DFIs and MDBs. It supports a fit; it never restricts.
- **Category priors.** The file only carries a currency prior. Instrument defaults per category and an emerging-markets geography default for DFIs and MDBs were added in `scripts/build_clauses.py` (`INSTRUMENT_PRIOR`, `GEO_PRIOR`). They are this project's defaults, stored as `imputed`, low confidence.
- **Models.** Intake, explanation and the judge baseline use `claude-opus-5-5`. Bulk mandate extraction used `claude-sonnet-5-5` to keep cost down: 939 providers, 3,418 clauses kept, 48 rejected because the quote was not found in the source text, about USD 12. Web enrichment also used `claude-sonnet-5-5` (`ENRICH_MODEL`): 162 institutions, 1,110 findings, 1,040 with a mechanically verified quote, 670 clauses kept, about USD 46. Set `EXTRACT_MODEL`, `INTAKE_MODEL`, `EXPLAIN_MODEL` or `JUDGE_MODEL` to change them.
- **Interviews.** All 29 files were read by subagents: 138 clauses for 22 institutions. Alterra's 8 clauses are loaded as `quarantined` because its GAIA row is name-only and unconfirmed. Standard Chartered's clauses sit on its Indonesia subsidiary. MAS / FAST-P and Ecofy have documents but no provider. Several files turned out to be tracker rows or decks, not interviews, and are typed `desk_research` or `pitchbook`.
- **Review duplicates.** Six duplicate pairs flagged in `review_categories.csv` were appended to `merge_map.csv` at medium confidence (groups prefixed `RV-`, plus `Norfand` into the Norfund group).
- **Upstream merges.** Ids that GAIA itself had merged away are also written to `gaia.provider_id_map` (`merge_cause = 'gaia_upstream'`), so old ids in the warm-intro tables will resolve.
- **Orphan names.** Of the six institutions GAIA's de-duplication may have lost, the owner kept one as a thin provider (MBK Guarantee, `G224-00042`, unverified) and three as aliases on the same bank's other Vietnam branch; two ambiguous Japanese names were left out.
- **Validations survive rebuilds.** Marking a restriction as validated also writes `data/curation/validations.csv`; `build_all.sh` re-applies it at the end (`scripts/validations.py`).
- **`kb.extraction_log`** was added to `db/schema.sql`.
- **A country beats global** on merge, as planned, so some international DFIs carry a `home_market` (BII is filed under Vietnam). This only affects the low-confidence "GAIA files this institution under X" clause.

## Not verified

- Nothing has been checked against expert shortlists or by a person. Two automated evaluation runs are in [09_evaluation.md](09_evaluation.md); they find the ranking of the top 5 to 10 is the weak part, and that the web enrichment, by documenting only the largest institutions, lowered held-out recall.
- Interview, LLM-extracted and web quotes were checked mechanically (LLM and web quotes must appear in the source or page text; interview quotes were only length-checked). No human has read them. Some web restrictions are visibly over-broad (a one-year tenor from a trade-finance product, a USD 10M minimum from one JICA country office's page) and need validation before they are trusted.
- The merge map, the review categories, the new providers and the orphan-name matches are subagent output without human review.
- The Supabase connection string in `.env` logs in as `postgres`, which can write. The scripts open read-only sessions and run only `SELECT`, but a dedicated read-only role would be safer.
