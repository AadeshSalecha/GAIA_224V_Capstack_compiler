# 08 — As built (updated 2026-11-26)

What exists now, how to run it, where it differs from the plan, and what is not verified. Read this before changing code.

## How to run

Day to day: `./scripts/run.sh` (starts Docker and the database if needed, restores `data/db/gaia224v.sql.gz` on first start, when `pgdata/` is empty, then starts the web app; rebuilds nothing). On a machine without Docker (a cloud session): `./scripts/cloud_setup.sh` installs Postgres, restores `data/db/gaia224v.sql.gz` on 127.0.0.1:5433, installs the Python packages, runs the tests and rebuilds the evaluation copy. The block below is first-time setup on a laptop.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp -n .env.example .env
./scripts/run.sh
./scripts/make_eval_db.sh
```

What each line does (kept out of the block so it can be pasted into zsh, which does not treat `#` as a comment):

1. Creates the Python environment.
2. Creates `.env` from the template only if there is none (`-n` never overwrites). Fill in `ANTHROPIC_API_KEY`, and `SUPABASE_DB_URL` if you will query Supabase.
3. Starts Postgres 16 on `127.0.0.1:5433`, restores the database from the dump the first time, and starts the web app; open http://localhost:8000.
4. Builds the evaluation copy `gaia224v_eval` from the main database. Only needed for the benchmark ([evaluation.md](evaluation.md)).

`./scripts/build_all.sh` rebuilds the local database from the committed snapshot; it is only needed after a curation change or a load-script change. On an empty database, apply `db/schema.sql` once first (`docker exec -i gaia224v-db psql -U gaia -d gaia224v < db/schema.sql`). `build_all.sh` truncates and reloads everything, so it is safe to re-run. It makes no API calls: LLM-extracted clauses are restored from `data/snapshot/<date>/llm_clauses.csv`.

The snapshot's `extra/` folder holds the inputs that came from the private `GAIA_TARA` repository rather than from Supabase: `dfi_transactions_tara.csv` (branch `main`, `data/dfi_dashboard/`), `dfi_unified_dataset_2026-07-12.csv` (`data/registry_raw/`), and `category_priors.csv`, `regulatory_mandate_map.csv` (branch `claude/charming-pasteur-yr9qor`, `data/enrichment/`). They are committed with the snapshot; nothing needs copying.

Command line, without the web page:

```bash
.venv/bin/python -m capstack.pipeline --brief-file examples/brief_vietnam_e2w.txt
.venv/bin/python -m capstack.pipeline --deal-json examples/deal_pakistan_solar.json --no-llm-explain
.venv/bin/python -m pytest tests
```

## Code map

| Path | What it does |
|---|---|
| `scripts/sb.py` | Read-only Supabase query helper (`sb.py "<select ...>"`) for the knowledge layer and the warm tables. Every connection sets `default_transaction_read_only=on`. |
| `scripts/warm_probe.py` | Smoke test for the warm-intro app's functions in Supabase or a restored copy: calls them in rolled-back transactions and saves only a fingerprint of each result ([warm_unification.md](warm_unification.md)). |
| `scripts/load_gaia.py` | Scope, review categories, backfill, merges, aliases, new providers, labels, evidence, dossiers, vocabulary. Writes `data/snapshot/<date>/import_log.md`. |
| `scripts/load_deals.py` | `gaia.deal_history` from dossier transactions and the DFI file, with the date floor and the sanity cap. |
| `scripts/build_clauses.py` | Clauses from the regulatory map, deal history, GAIA fields and tags; then category priors. |
| `scripts/load_interviews.py` | Interview clauses from `data/private/interviews/*.csv` (git-ignored). |
| `scripts/extract_mandates.py` | LLM extraction for the focus cohort. Costs API money; run by hand. |
| `scripts/llm_clauses_io.py` | Save and restore LLM clauses (including web clauses) so a rebuild does not pay again. |
| `scripts/enrich_web.py` | Web enrichment: Claude Sonnet 5.5 with web search finds published eligibility rules (URL plus verbatim quote) for DFIs, development banks, guarantors and other priority providers; every quote is checked mechanically against the page text, then turned into clauses with the same extraction prompt. Costs API money (about USD 46 for 162 institutions); run by hand. Log: `data/snapshot/<date>/web_enrichment.jsonl`. |
| `scripts/validations.py` | Keeps human validations across rebuilds in `data/curation/validations.csv`, keyed by what the clause says; `build_all.sh` re-applies them. |
| `scripts/review_restrictions.py` | Review sheet for the restrictions the solver can check (`make`), and applying a review (`apply`): `wrong` quarantines a clause, `right` validates it when the reviewer is a person (`--no-validate` for an agent's audit, which only records it). Decisions are kept in `data/curation/restriction_decisions.csv` and re-applied on rebuild. |
| `scripts/cloud_setup.sh`, `scripts/pg_up.sh`, `scripts/make_eval_db.sh` | Set up a machine without Docker from the database dump; start its Postgres; rebuild the evaluation copy. |
| `scripts/list_restrictions.py` | Lists every restriction with its evidence for a person to validate; writes `data/private/restrictions_to_validate.csv`. |
| `archive/` | One-off scripts that no longer run: the snapshot export, the 2026-11-18 cut-over ([07_sync_back.md](07_sync_back.md)), the deal-direction pass and the orphan check ([archive/README.md](../archive/README.md)). |
| `capstack/intake.py` | Brief → deal facts (LLM, structured output, every fact needs a span of the brief). |
| `capstack/shortlist.py` | The SQL pass: eliminate only on validated restrictions, rank the rest. |
| `capstack/verdict.py` | Z3 MaxSMT per provider and slot: verdict, assumptions, pivotal conditions, ranking. |
| `capstack/explain.py` | Template rationale for every result; LLM rationale for the top 8 per slot. |
| `capstack/pipeline.py` | Orchestration, baselines, ablations, CLI. Writes `run.*`. |
| `capstack/app.py`, `web/index.html` | Local web app. |
| `analyst/` | Deployed internal document/intake workspace: Access-authenticated Worker, private R2/D1 state and Queue, Python extraction/validation, dedicated Supabase reader, rollback-only local SQL/Z3 compute and recording source. See [verification record](../analyst/VERIFICATION.md) for the distinction between deployed features and completed live checks. |
| `eval/` | Evaluation scripts (`prepare_heldout.py`, `heldout.py`, `report_heldout.py`, `restrictions.py`, `consistency.py`, `casestudy.py`, shared helpers in `evaldb.py` and `llm.py`) and `charts.py`, which draws `eval/results/img/chart_*.png` from the result CSVs. Also the LLM baselines (`baselines.py`: RAG, web search, agent), the offline harness that runs every LLM stage without an API key (`offline.py`, `batch.py`, `sql_ro.py`), the GPT grading hand-off (`gpt_grading.py`) and the coverage analysis (`coverage.py`). Results: `eval/results/`; see [evaluation.md](evaluation.md). Runs against a separate copy of the database (`gaia224v_eval`). |

## What is in the database

| Item | Count |
|---|---|
| Providers (`gaia.provider`) | 4,668 (4,740 in scope − 101 merged away + 29 new); 4,667 are capital providers |
| Focus cohort | 942 |
| Merged duplicate groups | 93; 82 more ids that GAIA had merged upstream also resolve through `gaia.provider_id_map` |
| Aliases | 1,156 |
| Deal history | 3,918 deals from 68 investors: 319 dossier deals after the direction of dossier deals was corrected (`data/curation/deal_direction.csv`), and 3,599 DFI disclosures in 26 countries (the six Asian markets, East Africa and the rest of South, South-East and East Asia; [03_deal_history.md](03_deal_history.md)); 12 flagged `amount_suspect` |
| Mandate clauses, current | 31,735: 11,505 imputed category defaults; 20,230 observed |
| Web-enriched clauses | 1,804 for 448 institutions, of 677 researched (787 from the provider's own site, `stated_mandate`, high confidence; 1,017 from other sites, `desk_research`, medium) |
| Providers with at least one observed clause | 4,491 |
| Restrictions (`only` / `excludes`, observed) | 245: 59 on fields the solver checks, at 42 providers, and 186 free-text exclusions; none validated by a person. 29 are quarantined, 21 of them by the restriction audit (`data/curation/restriction_decisions.csv`) |
| Research attempts (`kb.extraction_log`) | 1,756: 939 LLM extractions over GAIA text and 817 web-research attempts; 586 kept nothing |

Observed clauses by source: GAIA fields 7,163; GAIA model tags 6,422; desk research (dossier and research text read by the LLM, web pages not on the provider's own site, and a few interview files that are really desk research) 3,488; regulatory rule 1,821; stated mandate (the provider's own website) 787; deal history 439; interviews 75; providers' own decks 35. By extractor: import 14,883; LLM extraction from GAIA text 3,414; web research 1,804; interview subagents 129.

## How the verdict works

- A deal has whole-deal facts (country, sectors) and per-slot facts (instrument, ticket, tenor, currency). A fact the brief does not state is unresolved and constrains nothing.
- **Shortlist (SQL).** A provider is removed only when a restriction that is `only`/`excludes`, `observed` and human-validated contradicts a stated deal fact. Everything else is kept and ranked.
- **Verdict (Z3).** For the 300 best-ranked providers per slot: restrictions are hard constraints, deal facts are soft, and MaxSMT finds the fewest deal facts that must change. Result: `eligible`; `ineligible` (a validated restriction is violated); or `inconclusive` (only an unvalidated restriction is violated). The violated facts become the pivotal conditions, for example "fits if the geography were within ASEAN+3".
- **Rank.** Eligible first, then by rank burden, then evidence strength. Burden: each stated deal field costs a weight (geography 2, instrument 2, sector 1.5, ticket 1, tenor 0.5, currency 0.5) times how unproven the fit is (1 for nothing known, 0.85 for a category default, 0.65 / 0.4 / 0.2 for low / medium / high confidence evidence, 0 for a validated clause), minus a deal-count bonus of 1.6 × log2(1 + the provider's recorded deals in the deal's country with a compatible instrument). The field weights are a first guess; the bonus weight was chosen on half of the held-out deals and tested once on the other half ([evaluation.md](evaluation.md)). The bonus favours incumbents; the web page's "Past deals (bonus)" weight can be set to 0.
- **Several limits on one field.** When a provider has more than one `only` range on ticket or tenor (for example per product), the SQL pass and the solver both read them as alternatives: the deal has to fit one. The verdict lists this as an assumption.
- **Free-text exclusions** cannot be checked by the solver. They are listed under "things to check" and never eliminate.
- Since no restriction is validated yet, no provider can come out `ineligible` today. The local web app has a "Mark as validated" button on each restriction; `POST /api/validate` does the same. The deployed internal analyst app has no validation control and never changes production mandates.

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

Use `--deal-json` (shape in `capstack/pipeline.py: deal_from_json`) to run a deal without the LLM intake. Every run writes all shortlist survivors to `run.match_result` (`stage = 'shortlist'`) and upgrades the judged ones to `stage = 'verdict'`. Engines and baselines are compared in [evaluation.md](evaluation.md).

## Where the build differs from the plan

- **Regulatory map.** [04_mandate_layer.md](04_mandate_layer.md) describes it as rules for 32 institutions. The file is 32 rows of country × licence class. A binding or comply-or-explain green-finance rule becomes a `sector: allows climate assets` clause for every provider GAIA files in that country with that licence class (1,821 providers), excluding international DFIs and MDBs. It supports a fit; it never restricts.
- **Category priors.** The file only carries a currency prior. Instrument defaults per category and an emerging-markets geography default for DFIs and MDBs were added in `scripts/build_clauses.py` (`INSTRUMENT_PRIOR`, `GEO_PRIOR`). They are this project's defaults, stored as `imputed`, low confidence.
- **Models.** Intake, explanation and the judge baseline use `claude-opus-5-5`. Bulk mandate extraction used `claude-sonnet-5-5` to keep cost down: 939 providers, 3,418 clauses kept, 48 rejected because the quote was not found in the source text, about USD 12. Web enrichment also used `claude-sonnet-5-5` (`ENRICH_MODEL`): 162 institutions, 1,110 findings, 1,040 with a mechanically verified quote, 670 clauses kept, about USD 46. Set `EXTRACT_MODEL`, `INTAKE_MODEL`, `EXPLAIN_MODEL` or `JUDGE_MODEL` to change them.
- **Interviews.** All 29 files were read by subagents: 138 clauses for 22 institutions. Alterra's 8 clauses are loaded as `quarantined` because its GAIA row is name-only and unconfirmed. Standard Chartered's clauses sit on its Indonesia subsidiary. MAS / FAST-P and Ecofy have documents but no provider. Several files turned out to be tracker rows or decks, not interviews, and are typed `desk_research` or `pitchbook`.
- **Review duplicates.** Six duplicate pairs flagged in `review_categories.csv` were appended to `merge_map.csv` at medium confidence (groups prefixed `RV-`, plus `Norfand` into the Norfund group).
- **Upstream merges.** Ids that GAIA itself had merged away are also written to `gaia.provider_id_map` (`merge_cause = 'gaia_upstream'`), so old ids in the warm-intro tables will resolve.
- **Orphan names.** Of the six institutions GAIA's de-duplication may have lost, the owner kept one as a thin provider (MBK Guarantee, `G224-00042`, unverified) and three as aliases on the same bank's other Vietnam branch; two ambiguous Japanese names were left out.
- **Validations survive rebuilds.** Marking a restriction as validated also writes `data/curation/validations.csv`; `build_all.sh` re-applies it at the end (`scripts/validations.py`).
- **`kb.extraction_log`** records every attempt to read mandate facts for a provider, one row per attempt: the LLM extraction over GAIA text and each web-research attempt, including those that found nothing (`n_kept = 0`, `note` = 'nothing found' or 'findings, none usable'). `fields_found` lists the fields an attempt produced clauses for, so "searched for ticket size and found none" is `n_kept` known and `'ticket_usd'` absent. Web attempts are rebuilt from `data/snapshot/<date>/web_enrichment.jsonl` on every rebuild. Check it before researching a provider again.
- **Build order.** `build_all.sh` loads interviews before deals, because interviews add aliases ("AIIB", "BRAC Bank") that deal-name resolution needs.
- **A country beats global** on merge, as planned, so some international DFIs carry a `home_market` (BII is filed under Vietnam). This only affects the low-confidence "GAIA files this institution under X" clause.

## Not verified

- Nothing has been checked against expert shortlists or by a person. The automated evaluation is described in [evaluation.md](evaluation.md); in the course run its LLM baselines were answered by subagents through the offline harness.
- Interview, LLM-extracted and web quotes were checked mechanically (LLM and web quotes must appear in the source or page text; interview quotes were only length-checked). No human has read them. An agent's audit of 60 checkable restrictions found 21 wrong and 19 only partly right, mostly one product's terms recorded as the institution's rule; the wrong ones are quarantined, the partly-right ones are listed in `data/curation/restriction_decisions.csv` for correction, and the 16 found right still need a person's validation.
- The merge map, the review categories, the new providers and the orphan-name matches are subagent output without human review.
- Operator database connections and `scripts/sb.py` remain distinct from application credentials. The internal runtime uses the dedicated `gaia_analyst_ro` role, with SELECT grants and nine role-scoped SELECT policies. Its direct IPv6 connection and real Supabase/SQL/Z3 matching have passed from hosted compute; broad operator credentials are rejected by the application.

## Internal analyst application

The private analyst interface is implemented separately in [`analyst/`](../analyst/README.md). It keeps the compiler's ranking and solver unchanged. Cloudflare Access authenticates the existing internal Pages front door, and the backend independently verifies its JWT. Private R2 holds source files, extracted text, intake versions and results; D1 holds the opportunity/job index, and Queues runs extraction, model synthesis and matching jobs. The compute container requires a shared service token.

At match time the application reads an allowlisted, consistent Supabase knowledge snapshot with a dedicated read-only database role. It hydrates only a separate loopback `*_analyst_scratch` Postgres database, calls the existing pipeline, attaches provider evidence and snapshot provenance, and rolls back the transaction. It does not sync knowledge or persist `run.*` to Supabase. Uploaded documents remain untrusted evidence; model output is validated against verbatim source spans before analyst confirmation.

After that model-free core completes, the approved Worker stage in `analyst/edge/rerank.mjs` asks the configured model to order at most the first 50 eligible providers per slot using confirmed slot terms and bounded trace evidence. It saves `ai_ranking` separately, including short reasons, mechanically checked own-provider evidence references, model/prompt/input provenance and omission counts. The original result arrays, verdicts, ranks, scores and solver rationale remain intact. Invalid or unavailable AI advice leaves a visible original-order fallback; inconclusive and ineligible providers are not promoted by this stage. The UI can switch between the saved AI and original orders without calling a model. This is application postprocessing, not a new compiler or benchmark system; see the [application verification record](../analyst/VERIFICATION.md) for release and live-check evidence.

The internal app is deployed at <https://gaia-capital-stack.pages.dev/> with private R2/D1 and an active Queue consumer. The public demo remains unchanged. Hosted extraction of the actual 11-document XSolar archive and genuine Anthropic synthesis succeeded, with source hash/size provenance recorded privately. The provider is Anthropic (`claude-sonnet-5-5`, using the `CLAUDE_API_KEY` secret alias). Its compact native contract contains `fields`, `questions`, `conflicts` and `warnings`; the unchanged Python evidence validator reconstructs the derived intake. The initial result has 11 fields, six with evidence, five questions and two proposed slots. After clarification and source-quote review, the analyst confirmed US$3M debt for Vietnam C&I solar with currency/tenor unknown. A real hosted Supabase/SQL/Z3 job completed on its first attempt. FMO/IFC deep dives, source download, origin protections, same-job resume and separate-case deletion/purge passed. The reviewed [6m29s video](https://gaia-capital-stack.pages.dev/help/walkthrough) passed HTTP/hash and browser-playback verification. Normal authentication is restored, temporary recording policy/token and bindings are removed, and the final normal deployment is recorded in `analyst/VERIFICATION.md`.

The access change created only the dedicated reader's privileges and nine SELECT policies, with a recorded November 24 baseline of 4,668 providers and 31,735 current clauses. The fresh November 26 runtime QA snapshot read 4,665 provider rows and 31,735 current clauses; the application QA made no source fact or mandate writes. The access change's prerequisite capture covers access configuration, not a new full database dump. Any future temporary verification/recording identity must remain app-scoped, expire and be revoked with its bindings removed after use. See the [application README](../analyst/README.md) and [verification record](../analyst/VERIFICATION.md) for the image, resource configuration and verification limits. The user reported authenticated workspace use on November 26; the exact Google/owner-OTP method has not been separately retested by the agent.
