# GAIA 224V: capital-stack compiler

Matches climate-asset deals to capital providers from Hyfin's GAIA database. A deal brief goes in; for each slot of the capital stack, a ranked list of providers comes out, each with a verdict (eligible, inconclusive or ineligible), the evidence, what was assumed, and the one fact that would change the verdict. Built on constraint solving (Z3 MaxSMT) over each provider's mandate. CS224V final project (Stanford, Fall 2026), also used at Hyfin.

**Status (2026-11-16).** The database, the matching pipeline and the local web page run end to end, and the CS224V evaluation is complete, including blind grading by a GPT model ([docs/09_evaluation.md](docs/09_evaluation.md)). The course report is [docs/REPORT_224V.md](docs/REPORT_224V.md); [docs/REPORT.md](docs/REPORT.md) is the comprehensive version. The database here is the one the course evaluation ran on; an extended GAIA database (East African and other Asian DFI deals, retried web research, a research-attempt log) lives on branch `gaia/dfi-deals-and-research-log`, to be merged after the report is final ([docs/GAIA_EXTENSION.md](https://github.com/AadeshSalecha/GAIA_224V_Capstack_compiler/blob/gaia/dfi-deals-and-research-log/docs/GAIA_EXTENSION.md)). An agent has audited the restrictions: 21 of 60 were wrong and are quarantined; a person still has to validate the rest. What is left: [docs/HANDOFF.md](docs/HANDOFF.md).

**Private repository.** The data is committed on purpose: the GAIA snapshot (`data/snapshot/`), the database dump (`data/db/`), interview material, grading tasks and evaluation outputs (`data/private/`). Keep it private. Do not copy these folders elsewhere or make the repository public.

## Quick start

With Docker (a laptop):

```bash
./scripts/run.sh
```

This starts the database and the web app at <http://localhost:8000>. Load the example brief and press "Find providers". The database keeps its data between runs.

Without Docker (a cloud session):

```bash
./scripts/cloud_setup.sh
.venv/bin/python -m uvicorn capstack.app:app --port 8000
```

The setup installs Postgres on 127.0.0.1:5433, restores `data/db/gaia224v.sql.gz`, installs the Python packages into `.venv`, runs the tests and builds the evaluation copy. It needs no API key. An Anthropic key (`ANTHROPIC_API_KEY`, or `.env`) is needed only for LLM steps: the intake, the optional rationales and the LLM baselines.

Tests: `.venv/bin/python -m pytest -q tests` (13 solver tests).

To rebuild the database from scratch after a new snapshot or a curation change, see [docs/08_as_built.md](docs/08_as_built.md) ("How to run").

## Use it from the command line

```bash
.venv/bin/python -m capstack.pipeline --brief-file examples/brief_vietnam_e2w.txt
.venv/bin/python -m capstack.pipeline --deal-json examples/deal_pakistan_solar.json --no-llm-explain
```

## What is where

| Path | Contents |
|---|---|
| [AGENTS.md](AGENTS.md) | Rules and commands for coding agents. |
| [PLAN.md](PLAN.md), [ROADMAP.md](ROADMAP.md) | The plan and the phases; what is out of scope on purpose. |
| [docs/](docs/) | One doc per phase (`01`–`07`), how it is built and run (`08`), the evaluation (`09`), data coverage (`10`), the project report (`REPORT.md`), and the handoff (`HANDOFF.md`). |
| `capstack/`, `web/` | The matching pipeline (intake, SQL shortlist, Z3 verdict, explanation) and the web page. |
| `scripts/` | Export from Supabase, load and build the database, restriction review, environment setup. |
| `db/schema.sql` | The local Postgres schema. |
| `eval/` | Evaluation: held-out deals, restriction stress test, consistency, case studies, grounding, coverage; the offline harness for LLM steps; results in `eval/results/`. |
| `data/curation/` | Human-curated inputs: duplicate merge map, name lookups, review categories, deal direction, restriction decisions. |
| `data/snapshot/`, `data/db/`, `data/private/` | GAIA export, database dump, and private working data (interviews, grading, evaluation outputs). |
| `examples/` | Example briefs and deals. |
| `tests/` | The solver tests. |

## How the pipeline decides

1. **Intake (LLM).** The brief becomes typed deal facts; each fact must point to words in the brief. A fact the brief does not state is `unresolved` and constrains nothing.
2. **SQL pass.** Per slot, one query keeps every provider that no *validated* restriction rules out, and orders them by supporting evidence. Recall is total by construction: missing data never eliminates.
3. **Z3 verdict.** The top 300 per slot are judged: eligible, inconclusive or ineligible, with the assumptions made and the pivotal facts.
4. **Ranking and explanation.** Verdict first, then unproven fit, then a small bonus for recorded deals in the country. Each result carries the clauses behind it, each with its quote, source and date.

[docs/06_pipeline.md](docs/06_pipeline.md) and [docs/REPORT.md](docs/REPORT.md) explain why.

## Evaluation

Five tests, none needing an expert shortlist: held-out past deals, a restriction stress test, consistency under rerun and paraphrase, data-room case studies (blind-graded), and grounding of written rationales. On 161 held-out deals the full pipeline puts the true investor in the top 10 for 41% of deals, against 29% for the SQL pass alone and 36% for a deal-count lookup, and missing data treated as a rejection would throw out a third of true investors. The solver is exact on restrictions, but an audit found a third of them wrong. Graded blind by a GPT model, the pipeline's rationales are the best grounded (94% of claims supported), while an LLM judge and an LLM agent produce more plausible top 10s. Full numbers, method and limits: [docs/09_evaluation.md](docs/09_evaluation.md).

To reproduce, see the list in [docs/09_evaluation.md](docs/09_evaluation.md#reproducing). Figures come from the result CSVs without any model: `.venv/bin/python eval/charts.py`.

## Data rules

These change what the data says, so they are stated here as well as in the docs.

- **Scope.** About 4,700 of GAIA's 12,265 institutions are imported. Rural and community banks, MFIs, money lenders and digital lenders are left out unless they have research evidence or another signal. Details: [docs/01_import.md](docs/01_import.md).
- **Merged duplicates.** Rows describing the same institution are merged, keeping all text; their names become aliases. `gaia.provider_id_map` records every merge. Details: [docs/02_merge_and_aliases.md](docs/02_merge_and_aliases.md).
- **Deal history.** Deals before 2000 are dropped. Amounts above USD 1 billion are kept but flagged and excluded from ticket statistics. Dossier transactions often list the provider as the recipient rather than the investor; `data/curation/deal_direction.csv` records the corrected direction, and only deals where the provider invested count as its history. Details: [docs/03_deal_history.md](docs/03_deal_history.md).
- **Dates and confidence.** Every mandate fact carries a confidence level and a source kind. Where GAIA gives no date, `as_of` stays empty; it is never back-filled from an import timestamp.
- **Restrictions need a person.** A clause that restricts a provider ("ASEAN+3 only", "no equity") can rule it out only after a person has validated it. Until then it makes the verdict inconclusive. An agent's audit is recorded but does not count as validation. Review sheet: `scripts/review_restrictions.py`.
- **Mandates read by a model.** About 940 focus institutions had GAIA text turned into typed clauses; 677 institutions were researched on the web. Every LLM or web quote was checked against its source text, and each web clause keeps its URL. Details: [docs/04_mandate_layer.md](docs/04_mandate_layer.md), [docs/08_as_built.md](docs/08_as_built.md).
- **No personal data.** Contact columns, decision-maker names and the warm-intro tables are not imported.

## Sources

- GAIA on Supabase (project `mpraefffesshegofgfbr`), read-only.
- `AadeshSalecha/GAIA_TARA`: DFI deal file on `main`; schema notes on `retain-gaia-db`; regulatory mandate map and category priors on `claude/charming-pasteur-yr9qor`.
- Investor interviews in Hyfin's Drive.
- Method: SatIR (<https://arxiv.org/abs/2604.08849>) and VERDICT (<https://arxiv.org/abs/2609.03366>).
