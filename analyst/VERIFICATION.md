# Verification record — 2026-11-23

Status: implemented and locally verified on `codex-analyst-workspace`. The new internal application has **not** been deployed or exercised with a real intake-model credential and runtime Supabase connection. The final user walkthrough has **not** been recorded.

Cloudflare authentication is working again. The existing Access/Pages/Worker guards were checked against the live account, and the private application resources below are provisioned. They are empty and are not yet bound to the deployed Worker.

| Resource | Identifier | Verified state |
|---|---|---|
| R2 | `gaia-capital-stack-analyst-files` | Public r2.dev access disabled; no custom domains |
| D1 | `c7c2ec31-6b54-465d-9d16-cd257952920c` (`gaia-capital-stack-analyst-state`) | Current application schema applied successfully |
| Queue | `545b556a9f674d9482a02a3c0d94fee2` (`gaia-capital-stack-analyst-jobs`) | Delivery paused; 86,400-second retention; no consumer |

The internal Worker still has no runtime secrets or model configuration. Its existing deployment and the public demo have not been replaced.

## Completed checks

| Check | Result and scope |
|---|---|
| Python application and compiler tests | **93 passed**, no skips, with `ANALYST_TEST_SCRATCH_DB_URL` pointing to a separate loopback `gaia_analyst_scratch` database |
| Edge storage, jobs, API and model adapters | **44 passed**, using synthetic storage/model/compute fixtures |
| Existing JWT verifier and Pages front doors | **18 passed**, including wrong audience/issuer, expired/forged assertions and unsigned internal requests |
| Worker build | `node analyst/build.mjs` succeeds; generated assets and bundle are ignored by Git |
| Real local Postgres/Z3 | A fixture knowledge snapshot runs through the existing SQL/Z3 engine; validated restrictions differ from unvalidated ones, and knowledge/run writes are rolled back |
| Actual sample room extraction | Complete owner-provided XSolar ZIP processed through the packaged HTTP compute service: **11 documents**, **210,848 extracted characters**; 5 XLSX, 1 DOCX, 1 PDF and 4 images |
| Compute authentication | Missing service token returns **401**; valid service token returns **200** health; missing live source is reported truthfully |
| Actual sample prompt preparation | Current extracted room and real bundled vocabulary produce **222,309 message characters**, below the 330,000-character application budget and 350,000-character transport budget |
| Context omissions | Whole source blocks are retained; primary briefs come first. The sample selects 847 blocks and omits 481 financial-model blocks with a compact notice. Validated output adds a deterministic omission warning even if the model does not |
| Browser UI | Synthetic intercepted transport exercised upload/polling, synthesis, explicit answers, citations/archive labels, intake editing, confirmation, result search and all provider sections; zero browser JavaScript errors; 390px mobile layout has no horizontal overflow |
| Deployment helper | Syntax and seven mocked preflight/rejection checks passed. These checks did not create resources or deploy |
| Recorder helpers | CLI, caption timing, H.264/AAC encoding, local flite narration and exact-origin credential isolation checked with temporary helper media; helper media deleted |
| Existing hosted front doors | Public Pages GET returned **200**. Internal Pages GET returned **302** to its recorded Cloudflare Access hostname. These probes concern the existing deployment, not the new application |

Python command:

```sh
ANALYST_TEST_SCRATCH_DB_URL="$LOCAL_SCRATCH_DB_URL" .venv/bin/python -m pytest -q analyst/tests tests
```

Set `LOCAL_SCRATCH_DB_URL` privately to a new local scratch database before running that command. It must never name production, the evaluation database or a demo knowledge database.

Node commands:

```sh
node --test analyst/edge/tests/*.test.mjs
npm --prefix demo run test:auth
node analyst/build.mjs
```

UI previews and their fixture-only verification metadata are outside Git at `/workspace/artifacts/gaia-analyst-ui/`. The sample archive and extracted bodies remain outside Git. No production database writes or model calls were made for these checks. Supabase schema/taxonomy inspection through the authorized connector does not substitute for testing the application's runtime credential.

## Pending release checks

The runtime needs a dedicated SELECT-only `SUPABASE_READONLY_DB_URL`, plus an explicit intake model/provider and its required credential or Workers AI binding. Supply secrets through the environment or Worker secret configuration, never chat, a deployment JSON file or Git.

After those connections are available, adopt the existing resources and preflight using `deploy.mjs`, push and prepare the immutable private image, deploy only the internal Worker, and verify normal team login and unauthorized access. Run the actual XSolar upload → model synthesis → analyst clarifications → confirmed version → live Supabase match. Inspect one or two actual providers and their evidence, then verify source downloads, refresh/resume and deletion. Record that actual workflow with the recorder, review the resulting MP4, and publish it only to private R2 `help/walkthrough.mp4` behind the same Access gate.

Update this record with actual deployment identifiers, the exact model/settings and live verification results when completed. A passing fixture test, prepared recorder or local image is not evidence of deployment or a completed walkthrough.
