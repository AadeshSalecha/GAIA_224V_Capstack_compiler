# Status and next steps (2026-11-18)

Read this to pick up the work. It says what is true now and what comes next, in order. Update it in the same change as the work it describes.

## Branches

- `main` is the living line: the code, the current database and the evaluation harness.
- `archive/cs224v` is the CS224V course project as submitted: both reports, the full five-test evaluation on the database at `1f0c669` (1,252 deals), the blind GPT grading and the paper figures. Nothing on it is maintained.

## What is true now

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
  - **Cloud session:** the environment's setup script runs `scripts/cloud_setup.sh`, and the SessionStart hook restarts Postgres on resume.
  - **Laptop:** `./scripts/run.sh`.
  - **API key:** the cloud environment has no `ANTHROPIC_API_KEY`, so LLM steps go through the offline harness.
- **Supabase** ([07_sync_back.md](07_sync_back.md)).
  - Cut over on 2026-11-18. It serves `gaia` and `kb` as loaded from this database. The old GAIA tables and views are gone, and three read-only compatibility views keep the warm-intro app running unchanged.
  - A full backup of the state before the cut-over is on the owner's laptop and Drive.
  - `run.*` stays local.

## Next, in order

1. **Warm-intro mapping pass** ([07_sync_back.md](07_sync_back.md#warm-introductions-the-mapping-pass-next)).
   1. Map every warm institution onto `gaia.provider`.
   2. The owner reviews the result.
   3. Write the `canonical_id` values.
   4. Repoint the warm functions to `gaia.*`.
   5. Drop the compatibility views.
2. **Re-sync script** for pushing a newer local database to Supabase without dropping `gaia`/`kb`.
3. **Re-evaluate the repository's shape with the owner.** Once Supabase serves the knowledge layer, decide what leaves this repository (snapshot, dump, private working data) and where intake, solver and engines are hosted. Hyfin's other tools use Cloudflare Workers and R2.
4. **A person reviews the restrictions.**
   1. Open `data/private/restriction_review.xlsx`.
   2. Confirm or overrule the agent's verdicts.
   3. Run `scripts/review_restrictions.py apply --by <initials>`.

   The 19 partly-right restrictions need corrected values.
5. **Later** ([ROADMAP.md](../ROADMAP.md)):
   - an LLM reranking engine, which changes only the backend;
   - the Convergence deal database;
   - wider enrichment.
