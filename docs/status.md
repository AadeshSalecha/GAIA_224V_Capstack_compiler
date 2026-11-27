# Status and next steps (2026-11-27)

Read this to pick up the work. It says what is true now and what comes next, in order. Update it in the same change as the work it describes.

## Branches

- `main` is the living line: the code, the current database and the evaluation harness.
- `archive/cs224v` is the CS224V course project as submitted: both reports, the full five-test evaluation on the database at `1f0c669` (1,252 deals), the blind GPT grading and the paper figures. Nothing on it is maintained.

## What is true now

- **224V three-way author-preference review and poster draft** ([instructions](../human_review/README.md), branch `codex-human-review-poster`). The active review at <https://gaia-capital-stack.pages.dev/review> has 23 matched comparisons (69 unchanged rationales), covering seven briefs/nine financing slots. Each screen holds provider, opportunity and slot fixed and masks the three methods as A/B/C with frozen randomized positions. Best/least selections establish a full preference order; ties, explicit skips, optional notes and a separate none-useful flag are supported. Partial first selections save without being counted as votes. Method identities remain hidden until all 23 decisions are recorded and locked. This measures author preference among shared recommendations, with prior familiarity and selection limits; it establishes neither grounding nor complete ranking quality. V1/V2 source-review definitions and actual answers remain untouched and have protected read-only downloads. No absolute grades were converted to preferences. The 36×24 editable poster shows pending preference panels; its benchmark numbers and supplied report are unchanged. Verification passed 125 Node, 95 existing Python plus 15 audit checks (one unchanged isolated scratch integration skipped), and 91 synthetic browser checks; the actual masked packet rendered read-only at phone/tablet/desktop sizes. Hosted review/export routes remain Access-gated; the public demo returns 200. [Verification](../human_review/VERIFICATION.md).

- **Internal analyst application** ([analyst/README.md](../analyst/README.md), branch `codex-analyst-workspace`).
  - Implemented private document extraction (PDF, DOCX, XLSX, text, ZIP and image OCR), evidence-validated model intake, analyst clarification and confirmation, intake versions, and provider evidence drawers.
  - The approved AI review is deployed outside the core matcher: the Worker reviews at most 50 eligible providers per slot after SQL/Z3, saves validated ordering advice separately, and keeps original verdicts, ranks and trace. The UI offers AI/original views and visible per-slot fallback, including storage-budget fallback. The release passed 96 Python checks with local Postgres/Z3 enabled, 109 Node checks, 35 high-level browser fixture checks and a 213.4 KB Worker build. A fresh real Supabase/SQL/Z3 plus Anthropic QA job completed on its first attempt: all 50 candidate IDs, own-provider citations and short reasons passed validation; the 300 core rows retained 296 eligible/four inconclusive verdicts. Its fresh snapshot contained 4,665 provider rows and 31,735 current clauses. Ten local UI checks accepted the actual server projection with zero JavaScript errors or remote requests. The isolated QA state was purged (zero objects/jobs); QA issued no original-case or source-knowledge writes. Native configuration and unsigned CURL gate checks passed, with the public demo still returning 200. The core Python image and matching semantics are unchanged; this is functional verification, not a ranking-quality benchmark.
  - Active actions use a centered progress modal with a blurred, blocked background, and the whole provider card is clickable and keyboard-operable. Its 20 desktop/mobile browser checks passed again alongside the AI-view matrix, with zero JavaScript errors or fixture production/model/database requests. The existing compute instance, immutable image, runtime settings, resources, secrets and gates were preserved. The full live workflow and video evidence below were recorded on November 24.
  - Deployed at <https://gaia-capital-stack.pages.dev/> through the existing Pages/Access front door. Private R2/D1 and the active background Queue are bound to the internal Worker; service-authenticated compute runs with disposable local Postgres. Unsigned requests redirect to Access. The public CS224V demo remains unchanged and returns HTTP 200.
  - Production access provisioning created the dedicated `gaia_analyst_ro` reader and nine role-scoped SELECT policies. The runtime allowlist, five-minute snapshot cache, provenance and local rollback boundary are implemented. The November 24 access-provisioning baseline was 4,668 providers and 31,735 current clauses; provisioning changed no investor facts, mandates or human validations. The committed local dump still records that baseline; the fresh November 26 live count is recorded above. The November 24 hosted run connected directly over IPv6 and completed real Supabase/SQL/Z3 matching on its first attempt: 300 shortlisted providers, 296 eligible and four inconclusive. Actual snapshot hash/fetch time/freshness are in the verification record. Rollback has been checked by local integration tests; independent hosted scratch-state inspection is not claimed.
  - The actual XSolar room passed hosted extraction, genuine Anthropic intake, clarification, source-quote review and analyst confirmation: 11 documents; initial intake of 11 fields including six with evidence, five questions and two proposed slots. The confirmed match screens US$3M of debt for Vietnam C&I solar, leaving currency and financing tenor unknown. Anthropic uses `claude-sonnet-5-5` and the `CLAUDE_API_KEY` secret alias with a compact native contract; Python rebuilds and validates the derived intake. FMO/IFC deep dives, original-archive hash/size, cross-origin protection, same-job resume and separate-case deletion/purge passed with zero browser JavaScript errors. The approved [6m29s walkthrough](https://gaia-capital-stack.pages.dev/help/walkthrough) passed full/range HTTP, hash and actual browser-playback checks; it predates the AI review view. The current Worker version is `28e4d78a-7402-4b65-b8d8-086a68e24044`, published November 27 at 13:49 UTC, serving the three-way preference review with unchanged compute and matching behavior. [Verification record](../analyst/VERIFICATION.md) separates local fixtures from hosted evidence.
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

The application feature verification is complete: the live intake/matching workflow, separate real AI review, actual-result UI check, QA purge and current native/CURL protection checks passed. The current release passed 96 Python and 109 Node checks, 35 high-level browser fixture checks and 10 actual-result local UI checks. The user reported authenticated workspace use on November 26; the exact Google/owner-OTP method has not been separately retested by the agent.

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
   - provider-evidence provenance, contributing-transaction drill-down and inspectable assumption inputs;
   - faithful grounding-input capture and provider-specific review packets; historical archive reconstruction/truncation limits interpretation of current source-support results;
   - the Convergence deal database;
   - wider enrichment.

## Decision for the owner

- **Supabase plan: stay on Pro or move to Free.** The org is on Pro. The project's database is 193 MB: 140 MB of warm-app data (72 MB of it `warm_private.audit_log`) and 34 MB of `gaia` and `kb`, within the Free plan's 500 MB. Moving to Free means no automatic backups (take a `pg_dump` yourself), a pause after a week of inactivity, and shared CPU with 500 MB RAM.
