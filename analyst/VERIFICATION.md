# Verification record — 2026-11-26

The internal analyst application is **deployed and its live workflow is verified** on `codex-analyst-workspace`. On November 24, the actual sample room passed hosted extraction, genuine Anthropic intake, clarification, source-quote review, analyst confirmation, live Supabase/SQL/Z3 matching, FMO/IFC deep dives, source downloads, refresh/resume and deletion. The approved [6m29s sharing video](https://gaia-capital-stack.pages.dev/help/walkthrough) passed full/range HTTP, hash round trips and actual browser playback. Human-only authentication is restored; recording-access revocation and post-cleanup gate probes passed. The user is using the authenticated workspace as of November 26; the agent has not separately retested the exact Google/owner-OTP sign-in method. The November 26 UI update is deployed, with its fixture checks and successful post-deployment gate checks recorded separately below.

## Installed deployment

| Resource | Identifier or setting | Verified state |
|---|---|---|
| Internal Pages front door | <https://gaia-capital-stack.pages.dev/> | Unsigned GET redirects to Cloudflare Access with HTTP 302 |
| Public course demo | <https://gaia-224v.pages.dev/> | HTTP 200; unchanged by this internal rollout |
| Internal Worker | `gaia-capital-stack-internal` | Analyst UI/API and private storage/Queue bindings deployed; workers.dev and preview URLs disabled |
| Immutable compute image | `registry.cloudflare.com/901763c0a6f9e041084fd13ce3dacf69/gaia-capital-stack-internal@sha256:c526779bd1a856df5b22c05def3ffd51f1b15d276c10bfc05708551e298493bf` | Private image prepared and used for hosted extraction; empty local matching scratch, no baked private knowledge dump |
| Current Worker deployment ID | `6741406fdfa740c289be6ed3fc02b389` | UI-only update deployed 2026-11-26 at 13:21 UTC: centered progress modal and full-card provider navigation. Existing compute instance/image, settings, resources, secrets and authentication preserved |
| R2 | `gaia-capital-stack-analyst-files` | Private; public r2.dev access disabled; no custom domains; holds the verified sample extraction |
| D1 | `c7c2ec31-6b54-465d-9d16-cd257952920c` (`gaia-capital-stack-analyst-state`) | Application schema, opportunity metadata, jobs and leases installed |
| Queue | `545b556a9f674d9482a02a3c0d94fee2` (`gaia-capital-stack-analyst-jobs`) | Active; one-day message retention |
| Queue consumer | `05d675575d384f86977c8023179f93b9` | Batch 1, concurrency 1, 40 delivery retries, 30-second retry delay; processing capped at three claims with a 900-second lease |
| Retention schedule | `19 2 * * *` UTC | Daily scheduled handler configured; expiry behavior unit-tested. A 30-day real-clock expiry has not been observed |
| Intake model | `anthropic` / `claude-sonnet-5-5` | Uses the `CLAUDE_API_KEY` secret alias; genuine hosted synthesis succeeded in one claimed job attempt |
| Permanent runtime secrets | `CLAUDE_API_KEY`, `COMPUTE_SHARED_TOKEN`, `SUPABASE_READONLY_DB_URL` | Encrypted Worker secrets; original plain `SUPABASE_DB_URL` variable removed |

The model adapter requests structured JSON with an 8,192-token output budget and a 180-second timeout, with one transient transport retry. Temperature and reasoning settings are not explicitly supplied. The model has no tools or web-search access. Its successful native contract contains only `fields`, `questions`, `conflicts` and `warnings`; the full derived intake exceeded the provider's compiled-grammar budget. The authoritative Python evidence validator remains unchanged and rebuilds the derived deal, summary and provenance from the accepted fields.

Operator verification/recording used an app-scoped signed Access service identity with bounded expiry. Its identifiers and credentials remain outside Git and recording outputs. The temporary policy and token are deleted through the native API; all recording bindings and temporary upload/diagnostic code are removed. The original two reusable human Access policies and normal verifier source/tests are restored. Final unsigned/revoked-credential probes passed. The local recording-identity file was deleted, the administrator credential file is absent, and transient credential stores were cleared. November 26 user feedback establishes authenticated workspace use; it does not identify a separately agent-tested Google/owner-OTP sign-in method.

## Hosted evidence and production access

| Check | Result and scope |
|---|---|
| Actual hosted sample extraction | Owner-provided 17,862,433-byte XSolar ZIP: extraction job completed and all **11 documents** were present |
| Source provenance | Original archive SHA-256, upload size, document count and terminal extraction status recorded in the private `/workspace/artifacts/gaia-analyst-walkthrough/source-verification.json`; source bodies and job/opportunity identifiers are not copied here |
| Real model intake | Saved 11-document case produced **11 fields**, **six evidence-backed fields**, **five clarification questions** and **two proposed financing slots**, in one claimed job attempt |
| Clarification, source review and confirmation | **Passed**: source quotation opened with HTTP 200 before explicit analyst confirmation of **US$3M debt for Vietnam C&I solar**; currency and financing tenor remain unknown |
| Dedicated database reader | `gaia_analyst_ro` created with restricted SELECT access and nine role-scoped SELECT policies; no superuser, BYPASSRLS or fact-write privileges. Production recheck found zero inherited role memberships and no remaining temporary credential helper |
| Knowledge baseline | Production recheck confirms **4,668 providers** and **31,735 current clauses** after the access-only change; no investor facts, mandates or human validations changed by this application provisioning |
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

## Automated checks

All **96 unique Python checks** are verified across the November 24 full-suite run and targeted Postgres integration run. The normal local source passed **73 Node checks**, rerun on November 26: 55 edge tests and 18 standard JWT/Pages tests. Temporary service-authentication tests are excluded from that final count.

The Python/Postgres checks and live sample workflow were recorded on November 24. The November 26 UI update reruns the Node checks, JavaScript syntax and Worker build, and adds the separate browser checks below. Intake, ranking, the SQL/Z3 pipeline and runtime credentials are unchanged; no full Python, paid model or database workflow was rerun for this UI release.

| Check | Result and scope |
|---|---|
| Python application and compiler tests | **96 unique checks verified**: full suite reported 95 passed and 1 optional skip; the skipped integration case then passed in the explicit Postgres matching run below |
| Explicit local Postgres/Z3 matching module | **10 passed** with `ANALYST_TEST_SCRATCH_DB_URL` pointing to a separate loopback `gaia_analyst_scratch` database; includes the previously skipped integration case |
| Edge storage, jobs, API and model adapters | **55 passed**, using synthetic storage/model/compute fixtures, including the Anthropic wire contract and full/range video HTTP behavior |
| Existing JWT verifier and Pages front doors | **18 passed**, including wrong audience/issuer, expired/forged assertions and unsigned internal requests |
| Worker build | `node analyst/build.mjs` succeeds on November 26 source; bundle 186.1 KB and JavaScript syntax passed. Generated assets and bundle are ignored by Git |
| Real local Postgres/Z3 | A fixture knowledge snapshot runs through the existing SQL/Z3 engine; validated restrictions differ from unvalidated ones, and knowledge/run writes are rolled back |
| Actual sample room extraction | Complete owner-provided XSolar ZIP processed through the packaged HTTP compute service: **11 documents**, **210,848 extracted characters**; 5 XLSX, 1 DOCX, 1 PDF and 4 images |
| Compute authentication | Missing service token returns **401**; valid service token returns **200** health; missing live source is reported truthfully |
| Actual sample prompt preparation | Current extracted room and real bundled vocabulary produce **222,309 message characters**, below the 330,000-character application budget and 350,000-character transport budget |
| Context omissions | Whole source blocks are retained; primary briefs come first. The sample selects 847 blocks and omits 481 financial-model blocks with a compact notice. Validated output adds a deterministic omission warning even if the model does not |
| Browser UI | Synthetic intercepted transport exercised upload/polling, synthesis, explicit answers, citations/archive labels, intake editing, confirmation, result search and all provider sections; zero browser JavaScript errors; 390px mobile layout has no horizontal overflow |
| November 26 UI regression | **20 passed** with intercepted synthetic transport at 1440×950 and 390×844: centered modal/blur, inert background and scroll lock, Escape/backdrop/Tab handling, reported stages and upload bytes, duplicate submission prevention, visible/focused failures, same-job resume, success scroll/focus, full-card pointer and Enter/Space activation, drawer focus return, text selection and independent links. Zero browser JavaScript errors, production requests, model calls or database calls |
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
| Final Node tests and Worker deployment | **73 normal Node checks passed** on November 26; deployment `6741406fdfa740c289be6ed3fc02b389` complete |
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

Supply runtime credentials only through encrypted Worker secrets or private process environments, never chat, deployment JSON or Git. A passing fixture test, configured credential, prepared recorder, partial recording or deployed image does not complete any pending live-workflow check.
