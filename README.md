# Capstack compiler

Matches climate-asset deals to capital providers from Hyfin's GAIA database.

A deal brief goes in. For each slot of the capital stack, a ranked list of providers comes out. Each provider in the list has:
- a verdict: eligible, inconclusive or ineligible;
- the evidence behind it;
- what was assumed;
- the fact that would change the verdict.

The default engine checks each provider's mandate by constraint solving (SatIR shortlist, then a Z3 MaxSMT verdict). Other engines, such as an LLM reranker, can run over the same knowledge base.

Started as a CS224V project (Stanford, Fall 2026). The course report and its evaluation are on branch `archive/cs224v`. Current state and next steps: [docs/status.md](docs/status.md).

The internal analyst application is deployed at <https://gaia-capital-stack.pages.dev/> behind Cloudflare Access; the public 224V demo remains at <https://gaia-224v.pages.dev/>. The internal app adds private document uploads, cited LLM intake, analyst clarification and confirmation, saved versions, and provider evidence drawers. The actual 11-document XSolar room passed hosted extraction, genuine Anthropic intake, analyst confirmation and live Supabase/SQL/Z3 matching. Its [6m29s internal walkthrough](https://gaia-capital-stack.pages.dev/help/walkthrough) includes FMO and IFC deep dives and passed browser playback. Normal authentication is restored, temporary recording access is revoked, and final access checks passed. The remaining manual step is the user's Google/owner-OTP login; see [analyst/VERIFICATION.md](analyst/VERIFICATION.md) for the deployment and evidence.

**Private repository.** The data is committed on purpose:
- the GAIA snapshot (`data/snapshot/`);
- the database dump (`data/db/`);
- interview material and evaluation inputs (`data/private/`).

Keep the repository private, and do not copy these folders elsewhere.

## Quick start

On a laptop, with Docker:

```bash
./scripts/run.sh
```

This starts the database, restoring it from `data/db/gaia224v.sql.gz` on first start, and the web app at <http://localhost:8000>. Load the example brief and press "Find providers".

In a cloud session, without Docker:

```bash
./scripts/cloud_setup.sh
```

```bash
.venv/bin/python -m uvicorn capstack.app:app --port 8000
```

The setup does the following:
- installs Postgres on 127.0.0.1:5433;
- restores `data/db/gaia224v.sql.gz`;
- installs the Python packages into `.venv`;
- runs the tests;
- builds the evaluation copy.

LLM steps need `ANTHROPIC_API_KEY`: the intake, the optional rationales and the LLM engines.

From the command line:

```bash
.venv/bin/python -m capstack.pipeline --brief-file examples/brief_vietnam_e2w.txt
```

```bash
.venv/bin/python -m capstack.pipeline --deal-json examples/deal_pakistan_solar.json --no-llm-explain
```

Tests: `.venv/bin/python -m pytest -q tests`.

## How the default engine decides

1. **Intake (LLM).** The brief becomes typed deal facts. Each fact must point to words in the brief; a fact the brief does not state is `unresolved` and constrains nothing.
2. **Shortlist (SQL).** Per slot, one query keeps every provider that no *validated* restriction rules out, ordered by supporting evidence. Missing data never eliminates.
3. **Verdict (Z3).** The top 300 per slot are judged eligible, inconclusive or ineligible. Each verdict comes with its assumptions and the pivotal facts.
4. **Ranking and explanation.**
   - Order: verdict first, then unproven fit, then a bonus for recorded deals in the country.
   - Each result carries its clauses, each with a quote, a source and a date.

## Documentation

| Read | When |
|---|---|
| [docs/status.md](docs/status.md) | Picking up the work: what is true now, what is next |
| [docs/08_as_built.md](docs/08_as_built.md) | Changing code: how it runs, code map, database contents, ranking |
| [docs/evaluation.md](docs/evaluation.md) | Changing ranking or adding an engine: the benchmark |
| [docs/07_sync_back.md](docs/07_sync_back.md) | Anything that touches Supabase: what it serves, the cut-over, the warm-intro mapping pass |
| [docs/warm_unification.md](docs/warm_unification.md) | Reworking the warm-intro app in Supabase |
| [docs/01](docs/01_import.md)–[06](docs/06_pipeline.md) | One stage each: import, merges, deal history, mandate layer, interviews, pipeline design |
| [ROADMAP.md](ROADMAP.md) | Known gaps, left out on purpose |
| [archive/README.md](archive/README.md) | One-off scripts that no longer run (snapshot export, cut-over) |
| [AGENTS.md](AGENTS.md) | Rules and commands for coding agents |
| [analyst/README.md](analyst/README.md) | Internal analyst application, deployment, credentials, tests and walkthrough |

## Data rules

These change what the data says, so they are stated here as well as in the docs.

- **Scope.**
  - About 4,700 of GAIA's 12,265 institutions are imported.
  - Rural and community banks, MFIs, money lenders and digital lenders are left out unless they have evidence or another signal.
- **Merged duplicates.**
  - Rows describing the same institution are merged, keeping all their text.
  - The merged-away names become aliases.
  - `gaia.provider_id_map` resolves every merged-away id.
- **Deal history.**
  - Sources: GAIA dossier deals with corrected direction (`data/curation/deal_direction.csv`), plus public DFI disclosures for Hyfin's Asian and East African markets.
  - Deals before 2000 are dropped.
  - Amounts above USD 1 billion are flagged and kept out of ticket statistics.
- **Dates and confidence.**
  - Every mandate fact carries a confidence level and a source kind.
  - A missing `as_of` stays empty; it is never back-filled.
- **Restrictions need a person.**
  - A restriction can rule a provider out only after a person validates it. Until then it makes the verdict inconclusive.
  - An agent's audit is recorded but does not count as validation.
- **Mandates read by a model.**
  - Every LLM or web quote is checked against its source text, and each web clause keeps its URL.
  - Every research attempt, including those that found nothing, is recorded in `kb.extraction_log`.
- **No personal data.** Contact columns, decision-maker names and warm-intro tables are not imported.

## Sources

- **GAIA on Supabase.** Project `mpraefffesshegofgfbr`. Its original tables were exported read-only into `data/snapshot/2026-11-12/`, the input to every rebuild. Supabase now serves this project's `gaia` and `kb` schemas instead ([docs/07_sync_back.md](docs/07_sync_back.md)).
- **`AadeshSalecha/GAIA_TARA`.** The DFI deal files, the regulatory mandate map and the category priors (committed in the snapshot's `extra/` folder), and the GAIA schema notes.
- **Investor interviews.** In Hyfin's Drive.
- **Method.** SatIR (<https://arxiv.org/abs/2604.08849>) and VERDICT (<https://arxiv.org/abs/2609.03366>).
