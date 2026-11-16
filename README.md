# GAIA 224V: capital-stack compiler

Matches climate-asset deals to capital providers from Hyfin's GAIA database, using constraint solving over each provider's mandate. CS224V final project (Stanford, Fall 2026).

Status (2026-11-16): the database, the mandate layer, web research on 677 institutions, the matching pipeline and a local web page are built and run end to end, and the automated evaluation is done except for the blind grading by a GPT model ([docs/09_evaluation.md](docs/09_evaluation.md)). An agent has audited the restrictions; nothing has been checked against expert shortlists or by a person yet. What is left: [docs/HANDOFF.md](docs/HANDOFF.md). The project report is [docs/REPORT.md](docs/REPORT.md). Start at [PLAN.md](PLAN.md); run instructions are in [docs/08_as_built.md](docs/08_as_built.md).

## Quick start

```bash
./scripts/run.sh
```

This starts Docker Desktop and the database if they are not running, then the web app at <http://localhost:8000>. Load the example brief and press "Find providers". The database keeps its data between runs, so nothing is rebuilt.

On a machine without Docker (a cloud session), `./scripts/cloud_setup.sh` installs Postgres and restores the database from `data/db/gaia224v.sql.gz`.

First-time setup, or after a new snapshot or a curation change, is in [docs/08_as_built.md](docs/08_as_built.md) ("How to run"). `./scripts/build_all.sh` reloads the whole database and needs Docker running first.

## Layout

| Path | Contents |
|---|---|
| [PLAN.md](PLAN.md) | Phases and pointers. Read first. |
| [db/schema.sql](db/schema.sql) | The local Postgres schema. |
| `scripts/` | Export from Supabase, load, build mandate clauses. |
| `capstack/`, `web/` | The matching pipeline (intake, SQL shortlist, Z3 verdict, explanation) and the web page. |
| `examples/`, `tests/` | Example deals and the 13 solver tests. |
| `eval/` | Evaluation scripts, baselines, the offline harness for LLM stages, results, and `charts.py`. |
| [docs/](docs/) | One reference doc per phase, the evaluation and the project report ([docs/REPORT.md](docs/REPORT.md)). |
| [ROADMAP.md](ROADMAP.md) | What is deliberately out of scope. |
| `data/curation/` | Duplicate merge map, name-to-id lookups, review categories, new providers. |
| `data/snapshot/`, `data/private/`, `data/db/` | Exported GAIA data, interview and evaluation material, and the database dump. Proprietary: this repository must stay private. |

## Data rules applied on import

These change what the data says, so they are stated here as well as in the docs.

- **Scope.** About 4,700 of GAIA's 12,265 institutions are imported. Rural and community banks, MFIs, money lenders and digital lenders are left out unless they have research evidence or another signal (energy flag, Hyfin tier, a check size, DFI funding). The global layer is imported in full, after its uncategorised rows were given a category. Details: [docs/01_import.md](docs/01_import.md).
- **Merged duplicates.** Rows that describe the same institution are merged into one, keeping all text, and their names are stored as aliases. `gaia.provider_id_map` records every merge. Details: [docs/02_merge_and_aliases.md](docs/02_merge_and_aliases.md).
- **Deals before 2000 are dropped.** They do not describe an investor's mandate today.
- **Deal amount sanity cap.** A deal amount above USD 1 billion, or a programme-level total, is kept but flagged `amount_suspect` and excluded from every ticket-size statistic. An amount of zero is treated as missing. Details: [docs/03_deal_history.md](docs/03_deal_history.md).
- **Dates and confidence.** Every mandate fact carries the date it was true (`as_of`), the date it was collected (`captured_at`), a confidence level and a source kind. GAIA records fact dates only for sector tags and their evidence, so `as_of` is empty for most imported fields; it is never back-filled from an import timestamp.
- **Restrictions need a human.** A clause that restricts a provider ("ASEAN+3 only", "no equity") can rule it out only after a person has validated it. Until then it makes the verdict inconclusive, not ineligible.
- **Mandates read by a model.** For about 940 researched institutions, a language model turned GAIA's text into typed clauses. Each clause keeps a verbatim quote, and clauses whose quote was not found in the source text were discarded.
- **Mandates found on the web.** For 677 institutions (DFIs, development banks and guarantors first, then the investors in the evaluation and thinly documented focus providers), a model with web search found published eligibility rules. Every quote was checked against the page text, and each clause keeps its URL. A page on the provider's own site is stored as a stated mandate (high confidence), anything else as desk research (medium).
- **Dossier deal direction.** Many GAIA dossier transactions list the provider as the recipient of money, not the investor. `data/curation/deal_direction.csv` records the direction of each, and only deals where the provider invested count as its deal history.
- **Audited restrictions.** An agent checked 60 solver-checkable restrictions against the institutions' current documents; the 21 it found wrong are quarantined (`data/curation/restriction_decisions.csv`). This is not a person's validation.
- **No personal data.** Contact columns, decision-maker names and the warm-intro tables are not imported.

## Sources

- GAIA on Supabase (project `mpraefffesshegofgfbr`), read-only.
- `AadeshSalecha/GAIA_TARA`: DFI deal file on `main`; schema notes on `retain-gaia-db`; regulatory mandate map and category priors on `claude/charming-pasteur-yr9qor`.
- Investor interviews in Hyfin's Drive (private).
- Method: SatIR (<https://arxiv.org/abs/2604.08849>) and VERDICT (<https://arxiv.org/abs/2609.03366>).
