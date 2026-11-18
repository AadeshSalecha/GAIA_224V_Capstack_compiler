# GAIA extension: more DFI deals, retried web research, research-attempt log

This branch (`gaia/dfi-deals-and-research-log`) holds the work done on 2026-11-16 to extend the GAIA database for Hyfin's longer-term use. It is **not** part of the CS224V evaluation. The class evaluation and reports (`docs/REPORT_224V.md`, `docs/REPORT.md`, `docs/09_evaluation.md`, `docs/10_data_coverage.md`, `eval/results/`, `data/private/grading/`) stay on the evaluated database at commit `1f0c669`. This branch starts from that commit and leaves those files exactly as they are there.

## What changed

**Code**
- **`scripts/load_deals.py`:** also loads single-country deals from the full DFI dashboard download (`data/snapshot/2026-11-12/extra/dfi_unified_dataset_2026-07-12.csv`, 15,792 deals, 14 DFIs). The countries are Kenya, Tanzania, Uganda and Rwanda, and the rest of South, South-East and East Asia (India, Sri Lanka, Nepal, Bhutan, Maldives, Afghanistan, Cambodia, Myanmar, Malaysia, Singapore, Laos, Timor-Leste, China, Mongolia, South Korea, Hong Kong). The new rows are appended after the existing ones, so existing deal ids do not change.
- **`scripts/load_vocab.py`:** geography terms for those countries.
- **`db/schema.sql`:** `kb.extraction_log` now has one row per research attempt. It covers LLM extraction over GAIA text and each web-research attempt, including attempts that found nothing. Columns: `attempt_id`, `n_findings`, `n_kept`, `n_rejected`, `fields_found` and a note ('nothing found' or 'findings, none usable').
  - A field missing from `fields_found` on an attempt means it was searched for and not found.
  - Not-found facts are deliberately kept out of `kb.mandate_clause`: every query, the solver and the coverage counts read that table as evidence.
- **`scripts/llm_clauses_io.py`:** rebuilds the web attempts from `data/snapshot/2026-11-12/web_enrichment.jsonl` on every rebuild.
- **`scripts/extract_mandates.py` and `scripts/enrich_web.py`:** write attempt rows. `enrich_web.py --retry` researches the given ids again on purpose.
- **`scripts/build_all.sh`:** loads interviews before deals. Interviews add aliases ("AIIB", "BRAC Bank") that deal-name resolution needs; without this, a clean rebuild resolved five deals differently from the live database.
- **`eval/prepare_heldout.py`:** keeps the committed held-out set (`--reselect` draws a new one), so adding deals does not change the test.

**Data**
- **Deals:** 3,918, up from 1,252. 3,599 are DFI disclosures in 26 countries; 319 are dossier deals.
- **Web research retried:** the 140 institutions where a subagent had found nothing were researched again through the API with Claude Sonnet 5.5. It cost USD 34, and 66 of them yielded 222 clauses. The ids are in `data/private/coverage/retry_subagent_empty.txt`.
- **Clauses:** 31,735 current clauses; 1,804 come from web research and are kept for 448 of the 677 researched institutions. There are 245 observed restrictions, 59 of them on fields the solver checks.
- **Attempt log:** 1,756 research attempts, 586 of which kept nothing.
- **Dump and review sheet:** `data/db/gaia224v.sql.gz` is the extended database, and it includes the `run.*` history carried over from the old dump. `data/private/restriction_review.xlsx` has 80 rows; some restrictions are new and were not in the agent's audit.

**Held-out test on this database** (frozen 161 deals; systems that need no model; `eval/results_archive/gaia_dfi_deals_2026-11-16/`):

| | Class evaluation | Extended database |
|---|---|---|
| Full pipeline, top 5 / 10 / 20 | 28.0% / 41.0% / 56.5% | 26.7% / 39.8% / 58.4% |
| SQL pass alone, top 10 | 28.6% | 32.9% |
| Top 10 for investors with 1 to 3 recorded deals | 10% | 5% |
| True investors rejected without the missing-data policy | 34% | 24% |

The DFIs gained evidence and moved up; investors with little deal history moved down. The LLM baselines were not re-run on this database.

## Switching a machine between the two states

The database in `data/db/` follows the branch that is checked out. To load the database of the current checkout on a machine without Docker:

```bash
export PGHOST=127.0.0.1 PGPORT=5433 PGPASSWORD=gaia_local
```

```bash
psql -U gaia -d postgres -c "drop database if exists gaia224v_eval" -c "drop database if exists gaia224v"
```

```bash
./scripts/cloud_setup.sh
```

`cloud_setup.sh` restores the dump into `gaia224v`, then rebuilds `gaia224v_eval` and holds out the frozen test set. With Docker, restore the dump into the container the same way, then run `./scripts/make_eval_db.sh`.

- **Class evaluation state:** check out the 224V branch (`claude/trusting-hamilton-n8rqf1`, or `main` once merged); `deal_history` has 1,252 rows.
- **Extended state:** check out this branch; `deal_history` has 3,918 rows.

## Merging this branch later (after the 224V report is final)

Merge it into `main` once the CS224V report is closed. The two branches were arranged so the merge is clean:
- **Only this branch** changes the code and data listed above, plus `docs/03_deal_history.md`, `docs/08_as_built.md` and `ROADMAP.md`.
- **Only the 224V branch** changes the class-report files, README, HANDOFF and AGENTS.

After merging, update three files by hand:
- **`AGENTS.md`**, under Conventions: "Before researching a provider (web or text), check `kb.extraction_log`: it records every earlier attempt, including those that found nothing. `scripts/enrich_web.py --retry` re-researches on purpose."
- **`README.md`**, Data rules:
  - deal history now includes public DFI disclosures for Hyfin's East African markets and the rest of South, South-East and East Asia;
  - every research attempt, including those that found nothing, is recorded in `kb.extraction_log`.
- **`docs/HANDOFF.md`:** the database facts (3,918 deals, 31,735 clauses, web clauses for 448 institutions, 1,756 research attempts) and the 80-row restriction review sheet.

Two things stay as they are: the class-report files keep their `1f0c669` numbers, and new results on the extended database go to `eval/results_archive/`.
