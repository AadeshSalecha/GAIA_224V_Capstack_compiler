# Status and next steps (2026-11-26)

Read this to pick up the work. It says what is true now and what comes next, in order. Update it in the same change as the work it describes.

## Branches

- `main` is the living line: the code, the current database and the evaluation harness.
- `archive/cs224v` is the CS224V course project as submitted: both reports, the full five-test evaluation on the database at `1f0c669` (1,252 deals), the blind GPT grading and the paper figures. Nothing on it is maintained.

## What is true now

- **Internal analyst application** ([analyst/README.md](../analyst/README.md), branch `codex-analyst-workspace`).
  - Implemented private document extraction (PDF, DOCX, XLSX, text, ZIP and image OCR), evidence-validated model intake, analyst clarification and confirmation, intake versions, and provider evidence drawers.
  - The November 26 UI update is deployed: active actions use a centered progress modal with a blurred, blocked background, and the whole provider card is clickable and keyboard-operable. Twenty desktop/mobile browser checks passed using synthetic transport, with zero JavaScript errors or production/model/database requests; 73 Node checks, JavaScript syntax and the Worker build also passed. The existing compute instance, immutable image, runtime settings, resources, secrets and gates were preserved. Post-deployment native/configuration checks passed at 13:22 UTC; unsigned internal root/static/API/video requests redirected to Access (302), and the public demo returned 200. Matching behavior is unchanged; the full live workflow and video evidence below were recorded on November 24.
  - Deployed at <https://gaia-capital-stack.pages.dev/> through the existing Pages/Access front door. Private R2/D1 and the active background Queue are bound to the internal Worker; service-authenticated compute runs with disposable local Postgres. Unsigned requests redirect to Access. The public CS224V demo remains unchanged and returns HTTP 200.
  - Production access provisioning created the dedicated `gaia_analyst_ro` reader and nine role-scoped SELECT policies. The runtime allowlist, five-minute snapshot cache, provenance and local rollback boundary are implemented. Provider and current-clause baselines remain 4,668 and 31,735; no investor facts, mandates or human validations were changed. Hosted compute connected directly over IPv6 and completed a real Supabase/SQL/Z3 job on its first attempt: 300 shortlisted providers, 296 eligible and four inconclusive. Actual snapshot hash/fetch time/freshness are in the verification record. Rollback has been checked by local integration tests; independent hosted scratch-state inspection is not claimed.
  - The actual XSolar room passed hosted extraction, genuine Anthropic intake, clarification, source-quote review and analyst confirmation: 11 documents; initial intake of 11 fields including six with evidence, five questions and two proposed slots. The confirmed match screens US$3M of debt for Vietnam C&I solar, leaving currency and financing tenor unknown. Anthropic uses `claude-sonnet-5-5` and the `CLAUDE_API_KEY` secret alias with a compact native contract; Python rebuilds and validates the derived intake. FMO/IFC deep dives, original-archive hash/size, cross-origin protection, same-job resume and separate-case deletion/purge passed with zero browser JavaScript errors. The approved [6m29s walkthrough](https://gaia-capital-stack.pages.dev/help/walkthrough) passed full/range HTTP, hash and actual browser-playback checks. The current UI deployment is `6741406fdfa740c289be6ed3fc02b389`, published November 26 at 13:21 UTC. [Verification record](../analyst/VERIFICATION.md) separates local fixtures from hosted evidence.
  - Temporary recording policy/token and local credentials are deleted; recording bindings and temporary upload/diagnostic code are gone. Original human-only authentication and the two existing human Access policies are restored. Final unsigned UI/API/source/guide/video requests return Access redirects (302); the revoked recording identity receives 401, and the public demo still returns 200. The user is using the authenticated workspace as of November 26; the agent has not separately retested the exact Google/owner-OTP sign-in method.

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
  - **API key:** the local cloud environment has no `ANTHROPIC_API_KEY`, so local evaluation steps use the offline harness. The deployed internal Worker separately uses an Anthropic secret alias; its actual intake call is verified above.
- **Supabase** ([07_sync_back.md](07_sync_back.md)).
  - Cut over on 2026-11-18. It serves `gaia` and `kb` as loaded from this database, downstream of the local build; the build still imports from the committed snapshot `data/snapshot/2026-11-12/`. The old GAIA tables and views are gone, and three read-only compatibility views keep the warm-intro app running unchanged.
  - How the warm-intro app depends on the shared objects, and the target layout for unifying the schema: [warm_unification.md](warm_unification.md). `scripts/warm_probe.py` is its smoke test.
  - Historical cut-over backup details remain in [07_sync_back.md](07_sync_back.md). This analyst access change captured role, ACL and RLS configuration outside Git; that capture is not a new full database backup.
  - `run.*` stays local.
- **Archive.** One-off scripts that no longer run (the snapshot export, the cut-over, the deal-direction pass, the orphan check) are in [`archive/`](../archive/README.md).

## Next, in order

The remaining app check is the user's manual Google/owner-OTP login. Normal deployment, recording-access revocation and post-cleanup gate probes are complete. The live workflow, provider deep dives, published video, source/resume/delete checks, 96 unique Python checks and 73 normal Node checks have passed.

1. **Warm mapping pass and warm-app unification** ([07_sync_back.md](07_sync_back.md#warm-introductions-the-mapping-pass-next), [warm_unification.md](warm_unification.md)).
   1. Map every warm institution onto `gaia.provider`.
   2. The owner reviews the result.
   3. Write the `canonical_id` values.
   4. Move the warm tables into `warm_private` and repoint the warm functions to `gaia.*`.
   5. Drop `public.runs`, `public.audit_log` and the compatibility views.
2. **Re-sync script** for pushing a newer local database to Supabase without dropping `gaia`/`kb`.
3. **Re-evaluate the repository's shape with the owner.** Now that Supabase serves the knowledge layer and the internal application is hosted on Cloudflare, decide what leaves this repository (snapshot, dump and private working data). The local build remains the curation source; application state belongs to private R2/D1.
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
