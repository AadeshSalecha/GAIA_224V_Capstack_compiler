# Verification record — 2026-11-27

The internal analyst application, including its separate post-verdict AI review, is **deployed and functionally verified** on `codex-analyst-workspace`. On November 26, a fresh normal Queue job completed real Supabase/SQL/Z3 matching and Anthropic review; its actual server result passed the local UI contract check, and its isolated QA state was purged. The full November 24 sample-room workflow also passed intake, clarification, source review, confirmation, matching, FMO/IFC deep dives, downloads, resume and deletion. The approved [6m29s sharing video](https://gaia-capital-stack.pages.dev/help/walkthrough) covers that earlier workflow and predates AI review. Human-only authentication is restored, recording access is revoked, and post-deployment native/CURL gate checks pass. The user is using the authenticated workspace as of November 26; the exact Google/owner-OTP method has not been separately retested by the agent.

## Installed deployment

| Resource | Identifier or setting | Verified state |
|---|---|---|
| Internal Pages front door | <https://gaia-capital-stack.pages.dev/> | Unsigned GET redirects to Cloudflare Access with HTTP 302 |
| Public course demo | <https://gaia-224v.pages.dev/> | HTTP 200; unchanged by this internal rollout |
| Internal Worker | `gaia-capital-stack-internal` | Analyst UI/API and private storage/Queue bindings deployed; workers.dev and preview URLs disabled |
| Immutable compute image | `registry.cloudflare.com/901763c0a6f9e041084fd13ce3dacf69/gaia-capital-stack-internal@sha256:c526779bd1a856df5b22c05def3ffd51f1b15d276c10bfc05708551e298493bf` | Private image prepared and used for hosted extraction; empty local matching scratch, no baked private knowledge dump |
| Current Worker version | `28e4d78a-7402-4b65-b8d8-086a68e24044` | Three-way preference review deployed 2026-11-27 at 13:49 UTC; compute image/instance, matching, resources, secrets and authentication preserved. [Review verification](../human_review/VERIFICATION.md) |
| Current deployment event | `714ac65a-357d-4535-821b-b611fb66e5f7` | Native deployment list confirms 100% traffic on the Worker version above |
| R2 | `gaia-capital-stack-analyst-files` | Private; public r2.dev access disabled; no custom domains; holds the verified sample extraction |
| D1 | `c7c2ec31-6b54-465d-9d16-cd257952920c` (`gaia-capital-stack-analyst-state`) | Application schema, opportunity metadata, jobs and leases installed |
| Queue | `545b556a9f674d9482a02a3c0d94fee2` (`gaia-capital-stack-analyst-jobs`) | Active; one-day message retention |
| Queue consumer | `05d675575d384f86977c8023179f93b9` | Batch 1, concurrency 1, 40 delivery retries, 30-second retry delay; processing capped at three claims with a 900-second lease |
| Retention schedule | `19 2 * * *` UTC | Daily scheduled handler configured; expiry behavior unit-tested. A 30-day real-clock expiry has not been observed |
| Intake model | `anthropic` / `claude-sonnet-5-5` | Uses the `CLAUDE_API_KEY` secret alias; genuine hosted synthesis succeeded in one claimed job attempt |
| Permanent runtime secrets | `CLAUDE_API_KEY`, `COMPUTE_SHARED_TOKEN`, `SUPABASE_READONLY_DB_URL` | Encrypted Worker secrets; original plain `SUPABASE_DB_URL` variable removed |

Intake requests use structured JSON with an 8,192-token output budget and a 180-second timeout, with one transient transport retry. Temperature and reasoning settings are not explicitly supplied. The model has no tools or web-search access. The successful intake contract contains only `fields`, `questions`, `conflicts` and `warnings`; the full derived intake exceeded the provider's compiled-grammar budget. The authoritative Python evidence validator remains unchanged and rebuilds the derived deal, summary and provenance from the accepted fields. The separate AI review uses the same configured model/key with its own bounded ranking contract and at most 90 seconds per transport attempt.

Operator verification/recording used an app-scoped signed Access service identity with bounded expiry. Its identifiers and credentials remain outside Git and recording outputs. The temporary policy and token are deleted through the native API; all recording bindings and temporary upload/diagnostic code are removed. The original two reusable human Access policies and normal verifier source/tests are restored. Final unsigned/revoked-credential probes passed. The local recording-identity file was deleted, the administrator credential file is absent, and transient credential stores were cleared. November 26 user feedback establishes authenticated workspace use; it does not identify a separately agent-tested Google/owner-OTP sign-in method.

## Hosted evidence and production access

| Check | Result and scope |
|---|---|
| Actual hosted sample extraction | Owner-provided 17,862,433-byte XSolar ZIP: extraction job completed and all **11 documents** were present |
| Source provenance | Original archive SHA-256, upload size, document count and terminal extraction status recorded in the private `/workspace/artifacts/gaia-analyst-walkthrough/source-verification.json`; source bodies and job/opportunity identifiers are not copied here |
| Real model intake | Saved 11-document case produced **11 fields**, **six evidence-backed fields**, **five clarification questions** and **two proposed financing slots**, in one claimed job attempt |
| Clarification, source review and confirmation | **Passed**: source quotation opened with HTTP 200 before explicit analyst confirmation of **US$3M debt for Vietnam C&I solar**; currency and financing tenor remain unknown |
| Dedicated database reader | `gaia_analyst_ro` created with restricted SELECT access and nine role-scoped SELECT policies; no superuser, BYPASSRLS or fact-write privileges. Production recheck found zero inherited role memberships and no remaining temporary credential helper |
| November 24 knowledge baseline | Production recheck recorded **4,668 providers** and **31,735 current clauses** after the access-only change; no investor facts, mandates or human validations changed by that provisioning. The fresh November 26 runtime count is recorded separately below |
| Hosted reader connectivity | **Passed**: Container connected with the dedicated read-only role over direct IPv6; no pooler switch needed. Transient operator credential material cleared; encrypted runtime connection retained |
| Hosted matching | **Passed**: real Supabase snapshot plus SQL/Z3 job completed on its first attempt with no error. Z3 judged **300 shortlisted providers** from the 4,668 available records, returning **296 eligible** and **four inconclusive** verdicts |
| Actual snapshot provenance | `source=supabase`; SHA-256 `b42531897734182f78c856eaf76b8f10d52358f3722d33c0884c995a522cb790`; fetched `2026-11-24T11:10:51.578376+00:00`; 4,668 providers and 31,735 current clauses. `fresh_at_match_start=true`, `stale=false`; reported snapshot age 23.4 seconds |
| Provider deep dives | **Passed**: actual FMO and IFC sources, assumptions and solver traces inspected; no browser JavaScript errors during the recorded workflow |
| Original source download | **Passed**: authenticated original archive returned HTTP 200, matching SHA-256/byte count and `X-Original-Archive: 1` |
| Origin and unsigned-request protection | Foreign-Origin POST returned **403** and created zero opportunities; unsigned API/source requests redirected to Access with **302**. Final post-cleanup probes also passed as recorded below |
| Hosted refresh/resume | **Passed** on a separate QA opportunity: real ZIP upload queued with visible progress; HTTP 200 reload resumed the same job, saved/rendered all 11 documents, then cleared the active job. Zero JavaScript errors and no model calls |
| Hosted explicit deletion | **Passed**: DELETE returned **200**, then opportunity/job GET returned **404**. Native checks found its R2 prefix empty and D1 tombstone `deleted=1` with zero job rows. Successful recorded opportunity retained |
| Final UI copy and layout | **Passed** against the actual hosted app at desktop and 390px mobile widths: Dataset market label correct, no horizontal overflow and zero JavaScript errors. FMO drawer displayed 62 evidence entries; screenshots independently reviewed |
| Approved sharing video | **389.2 seconds (6m29s)**, H.264 1440×900 at 20fps with mono AAC narration; **9,582,363 bytes**, SHA-256 `f204a07aa139a0ebe1b35a0e2dee6478b8f0f95c86814f82ff88bcf8469a9b00`. Independently reviewed. Combines the actual upload capture and the same saved opportunity's 559.6-second continuation; shortened waits disclosed |
| Private video publication | **Passed**: PUT **201**; server hash/size verified for private R2 `help/walkthrough.mp4`; full GET **200** returned exactly 9,582,363 bytes with matching SHA-256; Range GET **206** returned valid MP4 bytes. Workspace walkthrough capability is enabled |
| Actual browser player | **Passed before recording-access cleanup**: help page **200**, media **206**, 1440×900 video duration **389.2s**, `readyState=4`, playback advanced to 1.026s, no media error and zero page errors. Private proof: `video-playback-verification.json` |
| Final access checks after cleanup | **Passed at 2026-11-24 11:35:54 UTC**: unsigned root/API/valid-source/private-guide/private-video requests all returned **302**; revoked recording identity returned **401**; public 224V demo returned **200** |
| Final native configuration | Zero recording bindings, zero plain DB variables; exactly the three encrypted runtime secrets listed above; workers.dev/previews disabled; original two human policies unchanged; recording policy/token deleted; R2 public managed domain disabled, custom domains empty and diagnostic objects removed |
| November 26 UI publication | **Passed at 13:22 UTC**: native deployed script contains the centered modal, blur and full-card dialog action, with no recording hooks. The same compute instance, three encrypted secrets, two human policies, disabled workers.dev/previews and retention cron were retained. Unsigned root/static JavaScript/API/private-video GETs returned **302**; the public 224V demo returned **200**. These are deployment/configuration/gate checks, separate from the synthetic browser checks below |
| Rollback evidence | Local real-Postgres/Z3 integration proves rollback behavior and code retains that boundary; independent inspection of hosted scratch state is not claimed |

The actual match metadata is retained privately in `/workspace/artifacts/gaia-analyst-walkthrough/matching-proof.json`. Its fetch timestamp records snapshot capture; each clause retains its own evidence date and validation state.

The reader change's prerequisite backup covers role configuration, memberships, relation/schema ACLs and RLS policies. It is **not** a new full database backup or data-restore test. Its private artifact is `/workspace/private-backups/gaia-analyst/privileges-before-reader-2026-11-24.json`, SHA-256 `d13429ac4124bc2f1dadc1d078cf80de6f278fbc629d308fb229199e58ef41c7`. The planned access-only SQL and rollback procedure are in `bootstrap_reader.sql` and `../docs/07_sync_back.md`; passwords and raw backup contents remain outside Git.

## November 26 AI review verification

| Check | Result and scope |
|---|---|
| Normal deployed processing | A clearly labeled, isolated QA opportunity copied only an existing immutable confirmed deal and its confirmation timestamp. Its new normal `match` job used `force_refresh=true`, the existing Queue and runtime credentials; it completed on its first claimed attempt at **14:04:13 UTC**. No source-room files or prior match output were copied, and no Access exception or new key was created |
| Fresh live knowledge | Dedicated read-only Supabase source: **4,665 provider rows**, **31,735 current clauses**, hash `sha256:1abaf14b5c0e04a79af4b4474bbf62fee0e2263de89b7634b59c4a7925c01e27`, fetched **14:03:07 UTC**. `fresh_at_match_start=true`, `stale=false`. These are November 26 runtime counts; the earlier 4,668-provider figure describes the November 24/local-dump baseline. QA made no source fact writes |
| Core result retained | **300** provider rows, **296 eligible** and **four inconclusive**, with the original rank sequence intact. AI reviewed the first 50 eligible candidates; the remaining **246 eligible** stayed outside its window |
| Genuine model result | `anthropic` / `claude-sonnet-5-5`, prompt `provider-rerank-v1`: **one complete slot**, zero failed/skipped slots, no storage-budget fallback. All **50** candidate IDs formed the exact original-window permutation; every reference resolved to that provider's packed evidence, evidence-bearing providers cited it, and every reason stayed within 20 words. Slot input SHA-256: `94bab54fd0ae0a16472a57fe16300721fb51ab2b1435b5f7e5ce16fb727d299c` |
| Institutional spot check | The actual top three reasons and cited institutional excerpts were inspected without additional research. This confirms the requested processing and traceability; it is not a ranking-quality benchmark or a new validation of mandates |
| Actual server → UI contract | **10 checks passed** against a bounded projection of that actual result, rendered locally with remote requests blocked: strict client validation, default AI order, correct original-row identity, actual note/own citations, original order and trace, four Needs review rows, mobile width and keyboard activation. Zero JavaScript errors, API mutations or live model/database/production requests. This is a local rendering check, not an authenticated production-browser session |
| Source case and QA cleanup | QA issued no writes to the original case row or prefix; a post-run metadata comparison matched the preseed state. Cleanup deleted **three QA R2 objects** and all QA jobs; native verification found **zero remaining objects**, **zero jobs** and a minimal deleted tombstone. The private projection/proof artifacts remain outside Git |
| Current release protection | Native deployed-code/configuration checks preserve the same compute instance/image, three encrypted secrets, two human policies and disabled workers.dev/previews; no recording hooks, plain DB bindings or public R2 domains. At **14:09 UTC**, unsigned CURL root/static JavaScript/API/video requests returned **302**, and the public 224V demo returned **200** |

Private proof artifacts are under `/workspace/artifacts/gaia-analyst-ui/ai-ranking-qa/`: `live-seed-proof.json`, `live-matching-rerank-proof.json`, `live-source-case-check.json`, `live-purge-proof.json`, `actual-local-verification.json`, `postdeploy-native.json` and `postdeploy-gates.json`. The actual server projection is `live-result-projection.json` (mode 0600, SHA-256 `8e8797149ae3b97fec6deefba087ad821a0af8de6dbf549e7900c9ea9ec2d9da`); it preserves exact AI/knowledge/version metadata and all 300 result identities/orders/verdicts, with detailed original traces only for the audited providers. It omits raw provider dossiers and company documents. No evaluation reports, grading files or benchmark metrics were changed.

## Automated checks

The current AI review source passed **96 Python checks** with local Postgres/Z3 scratch enabled and no skips, and **109 Node checks**: 91 edge tests and 18 standard JWT/Pages tests. Browser fixtures cover **35 high-level checks**: 15 AI-view checks and the 20 existing progress/card checks. Temporary service-authentication tests are excluded.

The original live sample workflow was recorded on November 24. The November 26 AI release reruns the full Python suite with local scratch, the Node checks, JavaScript syntax and Worker build, and adds the AI browser matrix below. The core matcher and compute image are unchanged. The fresh normal Queue job and real model outcome, actual-result UI check and QA-only cleanup are recorded above.

| Check | Result and scope |
|---|---|
| Python application and compiler tests | **96 passed**, rerun for the AI release with local Postgres/Z3 scratch enabled; no skips. The earlier November 24 full run and separate scratch run also covered these 96 unique checks |
| Explicit local Postgres/Z3 matching module | **10 passed** with `ANALYST_TEST_SCRATCH_DB_URL` pointing to a separate loopback `gaia_analyst_scratch` database; includes the previously skipped integration case |
| Edge storage, jobs, API, model adapters and AI review | **91 passed**, using synthetic storage/model/compute fixtures, including original-result immutability, exact-window/citation validation, visible model failure, active/deleted-job handling and UTF-8 result-storage overflow fallback |
| Existing JWT verifier and Pages front doors | **18 passed**, including wrong audience/issuer, expired/forged assertions and unsigned internal requests |
| Worker build | `node analyst/build.mjs` succeeds on AI review source; bundle 213.4 KB and JavaScript syntax passed. Generated assets and bundle are ignored by Git |
| Real local Postgres/Z3 | A fixture knowledge snapshot runs through the existing SQL/Z3 engine; validated restrictions differ from unvalidated ones, and knowledge/run writes are rolled back |
| Actual sample room extraction | Complete owner-provided XSolar ZIP processed through the packaged HTTP compute service: **11 documents**, **210,848 extracted characters**; 5 XLSX, 1 DOCX, 1 PDF and 4 images |
| Compute authentication | Missing service token returns **401**; valid service token returns **200** health; missing live source is reported truthfully |
| Actual sample prompt preparation | Current extracted room and real bundled vocabulary produce **222,309 message characters**, below the 330,000-character application budget and 350,000-character transport budget |
| Context omissions | Whole source blocks are retained; primary briefs come first. The sample selects 847 blocks and omits 481 financial-model blocks with a compact notice. Validated output adds a deterministic omission warning even if the model does not |
| Browser UI | Synthetic intercepted transport exercised upload/polling, synthesis, explicit answers, citations/archive labels, intake editing, confirmation, result search and all provider sections; zero browser JavaScript errors; 390px mobile layout has no horizontal overflow |
| November 26 UI regression | **20 passed** with intercepted synthetic transport at 1440×950 and 390×844: centered modal/blur, inert background and scroll lock, Escape/backdrop/Tab handling, reported stages and upload bytes, duplicate submission prevention, visible/focused failures, same-job resume, success scroll/focus, full-card pointer and Enter/Space activation, drawer focus return, text selection and independent links. Zero browser JavaScript errors, production requests, model calls or database calls |
| AI ranking browser matrix | **15 high-level checks passed**, including 18 malformed metadata cases, missing authoritative versions, a D1-only storage-budget notice, top-50 ordering and remaining eligible order, visible mixed/unknown verdicts, original global order, correct drawer identity, separate notes/citations/provenance, independent slot preferences, search/pagination and mobile layout. Zero JavaScript errors, mutations, production/model/database requests; the prior 20 UI checks also passed |
| Actual-result local UI contract | **10 passed** against the real hosted QA result projection; exact metadata accepted and correct AI/original rows, citations and mobile keyboard behavior verified with remote requests blocked |
| Deployment helper | Syntax, seven mocked safety/preflight checks, three mocked Queue provisioning regressions and nine isolated credential-alias regressions passed; all remote calls in those regressions were mocked |
| Recorder helpers | CLI, caption timing, H.264/AAC encoding, local flite narration and exact-origin credential isolation checked with temporary helper media; helper media deleted |

Reported Python commands:

```sh
.venv/bin/python -m pytest -q analyst/tests tests
ANALYST_TEST_SCRATCH_DB_URL="$LOCAL_SCRATCH_DB_URL" .venv/bin/python -m pytest -q analyst/tests/test_matching.py
```

Set `LOCAL_SCRATCH_DB_URL` privately to a new local scratch database before running that command. It must never name production, the evaluation database or a demo knowledge database.

Node commands:

```sh
node --test analyst/edge/tests/*.test.mjs
npm --prefix demo run test:auth
node analyst/build.mjs
```

UI previews and their fixture-only metadata are outside Git at `/workspace/artifacts/gaia-analyst-ui/`. The sample archive and extracted bodies remain outside Git. The local fixture checks made no production fact writes or paid model calls. The hosted attempt and access-only production provisioning are recorded separately above. Connector access does not substitute for testing the application's runtime reader.

November 26 UI evidence is at `/workspace/artifacts/gaia-analyst-ui/loading-card-qa/verification.json`, alongside its reproducible synthetic browser script and labeled desktop/mobile screenshots; desktop/mobile loading and provider-focus screenshots were independently reviewed. HTTP gate results are in `postdeploy-gates.json` in the same private artifact directory. Read-only native checks confirmed that the running `analyst-release-20261124-verified` instance still uses the immutable compute image listed above. The UI rollout preserves that instance and the existing bindings, secrets, resources and gates.

## Release checks and verification limits

| Item | Verification state |
|---|---|
| Final automated checks and Worker version | **96 Python and 109 Node checks passed**; AI Worker version `f4e94ec6-390b-40f2-8d7b-04ffcef506b4` deployed at 14:01 UTC |
| Successful real Anthropic intake | **Passed** with the compact native contract and Python evidence validation; keep source omissions and unresolved terms visible during analyst review |
| Clarification and confirmation | **Passed** through the actual UI and authenticated source view; the screening scope and unresolved terms are recorded above |
| Live Supabase matching | **Passed**; actual hash, fetch timestamp, row counts and verdict counts recorded above |
| Provider deep dives | **Passed** for FMO and IFC; final sharing copy independently reviewed |
| Source downloads and origin protection | **Passed** for original-archive hash/size/header, cross-origin rejection and unsigned API/source redirects |
| Resume and deletion | **Passed**: real reload resumed the same extraction job to 11 saved/rendered documents; separate-case deletion and R2/D1 purge verified |
| Completed walkthrough | **Passed** for approved capture/edit/private publication, full/range HTTP+hash checks and actual browser playback |
| Recording-access cleanup | **Passed**: policy/token deleted, recording bindings and temporary upload/diagnostic code removed, local/transient credentials cleared and final unsigned/revoked-identity probes passed |
| Normal human team access | User-reported authenticated workspace use on November 26. The exact Google/owner-OTP sign-in method has not been separately retested by the agent |
| November 26 UI release | Twenty local desktop/mobile browser checks passed; native publication completed at 13:21 UTC and configuration/deployed-code/HTTP gate checks passed at 13:22 UTC |
| AI review release | Deployed with 35 high-level browser fixture checks and 10 actual-result local contract checks. Real read-only matching plus model review passed; QA-only purge verified zero objects/jobs, and current native/CURL gate checks passed |

Supply runtime credentials only through encrypted Worker secrets or private process environments, never chat, deployment JSON or Git. A passing fixture test, configured credential, prepared recorder, partial recording or deployed image does not complete any pending live-workflow check.


## 224V human rationale review

The separate `/review` feature presents the 23-comparison preference study, using the unchanged internal authentication and private R2 storage; earlier source-review state remains separately downloadable. Its frozen sample, local test coverage, poster checks and hosted release are recorded in [human_review/VERIFICATION.md](../human_review/VERIFICATION.md). It makes no model/database calls and changes no matching behavior. Human outcomes remain pending until the actual reviewer completes and locks all ratings.
