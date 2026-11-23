# Status and next steps (2026-11-23)

Read this to pick up the work. It says what is true now and what comes next, in order. Update it in the same change as the work it describes.

## Branches

- `main` is the living line: the code, the current database and the evaluation harness.
- `archive/cs224v` is the CS224V course project as submitted: both reports, the full five-test evaluation on the database at `1f0c669` (1,252 deals), the blind GPT grading and the paper figures. Nothing on it is maintained.

## What is true now

- **Internal analyst application** ([analyst/README.md](../analyst/README.md), branch `codex-analyst-workspace`).
  - Implemented private document extraction (PDF, DOCX, XLSX, text, ZIP and image OCR), evidence-validated model intake, analyst clarification and confirmation, intake versions, and provider evidence drawers.
  - Uses the existing Pages/Access internal front door. Application state is designed for separate private R2/D1 resources and background Queues; SQL/Z3 runs in a service-authenticated container with a disposable local Postgres database.
  - Live knowledge uses a dedicated SELECT-only connection to Supabase `gaia`/`kb`, a bounded five-minute snapshot cache, recorded provenance, and rollback of all local matching writes. No production database change has been made for this application.
  - Local verification includes the actual XSolar ZIP extraction and Postgres/Z3 rollback tests. Cloudflare authentication and the existing Access/Pages gate are verified; private R2, D1 and a paused Queue are provisioned ([verification record](../analyst/VERIFICATION.md)). Live deployment, model/Supabase end-to-end verification and the final walkthrough recording remain pending runtime credentials. The public CS224V demo is unchanged.

- **Database** (`data/db/gaia224v.sql.gz`):
  - 4,668 providers, 4,667 of them capital providers;
  - 3,918 deals: 319 from dossiers and 3,599 public DFI disclosures in 26 countries, covering the six Asian markets, East Africa and the rest of South, South-East and East Asia;
  - 31,735 current mandate clauses, including 1,804 from web research on 448 of 677 researched institutions;
  - 1,756 research attempts in `kb.extraction_log`, 586 of which kept nothing.
- **Restrictions.**
  - There are 245 observed restrictions; 59 are on fields the solver checks. No person has validated any of them, so no provider can come out `ineligible` yet.
  - An agent's audit quarantined 21 that were wrong.
  - The review sheet `data/private/restriction_review.xlsx` has 80 rows.
- **Evaluation.**
  - The held-out benchmark (Test 1) was re-run on this database for the systems that need no model ([evaluation.md](evaluation.md)).
  - The LLM baselines and Tests 2 to 5 were not re-run.
- **Machines.**
  - **Cloud session:** the environment's setup script runs `scripts/cloud_setup.sh`, which restores the database and builds the evaluation copy, and the SessionStart hook restarts Postgres on resume.
  - **Laptop:** keeps no database; it restores one on demand. `./scripts/run.sh` restores `gaia224v` from the dump on first start (empty `pgdata/`), then starts the web app. Build the evaluation copy with `./scripts/make_eval_db.sh` when the benchmark is needed.
  - **API key:** the cloud environment has no `ANTHROPIC_API_KEY`, so LLM steps go through the offline harness.
- **Supabase** ([07_sync_back.md](07_sync_back.md)).
  - Cut over on 2026-11-18. It serves `gaia` and `kb` as loaded from this database, downstream of the local build; the build still imports from the committed snapshot `data/snapshot/2026-11-12/`. The old GAIA tables and views are gone, and three read-only compatibility views keep the warm-intro app running unchanged.
  - How the warm-intro app depends on the shared objects, and the target layout for unifying the schema: [warm_unification.md](warm_unification.md). `scripts/warm_probe.py` is its smoke test.
  - A full backup of the state before the cut-over is on the owner's laptop and Drive.
  - `run.*` stays local.
- **Archive.** One-off scripts that no longer run (the snapshot export, the cut-over, the deal-direction pass, the orphan check) are in [`archive/`](../archive/README.md).

## Next, in order

1. **Warm mapping pass and warm-app unification** ([07_sync_back.md](07_sync_back.md#warm-introductions-the-mapping-pass-next), [warm_unification.md](warm_unification.md)).
   1. Map every warm institution onto `gaia.provider`.
   2. The owner reviews the result.
   3. Write the `canonical_id` values.
   4. Move the warm tables into `warm_private` and repoint the warm functions to `gaia.*`.
   5. Drop `public.runs`, `public.audit_log` and the compatibility views.
2. **Re-sync script** for pushing a newer local database to Supabase without dropping `gaia`/`kb`.
3. **Re-evaluate the repository's shape with the owner.** Now that Supabase serves the knowledge layer, decide what leaves this repository (snapshot, dump, private working data) and where intake, solver and engines are hosted. Hyfin's other tools use Cloudflare Workers and R2.
4. **A person reviews the restrictions.**
   1. Open `data/private/restriction_review.xlsx`.
   2. Confirm or overrule the agent's verdicts.
   3. Run `scripts/review_restrictions.py apply --by <initials>`.

   The 19 partly-right restrictions need corrected values.
5. **Later** ([ROADMAP.md](../ROADMAP.md)):
   - an LLM reranking engine, which changes only the backend;
   - the Convergence deal database;
   - wider enrichment.

## Decision for the owner

- **Supabase plan: stay on Pro or move to Free.** The org is on Pro. The project's database is 193 MB: 140 MB of warm-app data (72 MB of it `warm_private.audit_log`) and 34 MB of `gaia` and `kb`, within the Free plan's 500 MB. Moving to Free means no automatic backups (take a `pg_dump` yourself), a pause after a week of inactivity, and shared CPU with 500 MB RAM.
