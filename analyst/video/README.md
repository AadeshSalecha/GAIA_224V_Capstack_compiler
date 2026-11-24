# Internal analyst walkthrough

This directory contains the recorder and the plan for a real browser walkthrough. The video is an internal artifact, not a public CS224V asset. Its sample data room is proprietary and is supplied by the owner. No raw source documents, browser storage state, service credentials or generated media are committed here.

Recording status: the real deployed workflow was recorded on 24 November 2026, from the 11-document XSolar room through Anthropic intake, analyst clarifications, confirmed SQL/Z3 matching against read-only Supabase, and FMO/IFC deep dives. The reviewed sharing video runs 6 minutes 29 seconds with local narration and captions. It combines actual captures of the same saved opportunity and clearly discloses shortened processing pauses. Additional unresolved review rounds are omitted from the edited tutorial; the raw captures and unabridged audit files are retained privately.

The saved matching snapshot contains 4,668 providers and 31,735 current mandate clauses, with 300 returned candidates. These are screening verdicts with inspectable assumptions, not financing commitments. Dataset-market labels are imported cohort tags, not verified domicile or mandate geography. The video explicitly selects US$3M as the analyst's screen at the disclosed upper end, while leaving loan denomination and financing tenor unknown.

The recorder must run only after the application, the intake model, and the live Supabase connection have passed their independent checks. It does not intercept model responses or replace application data. Clarification answers are entered through the UI. A fact not supported by the sample remains unknown, or is identified explicitly as an analyst demonstration assumption.

## Inputs and authentication

Use Python 3.9 or later, Python Playwright, system Chromium, `ffmpeg` and `ffprobe`. The checked environment used Python 3.12.14, Playwright 1.62.0, Chromium 156.0.8078.79 and FFmpeg 7.1.5. Captions are always included. Optional local narration uses FFmpeg's `flite` filter, which is available in this environment with `awb`, `kal`, `kal16`, `rms` and `slt` voices. It requires no speech service or model call.

Playwright also needs its own small recording helper, installed with `python3 -m playwright install ffmpeg`; system FFmpeg alone is insufficient for `record_video_dir`. The recorder honors an existing managed `HTTPS_PROXY` for browser/API traffic. It does not print proxy credentials, request headers or Playwright exception call logs.

The recorder speaks only the captions for the interactions that actually occurred, aligned to their recorded chapter times. It does not read arbitrary source-document text aloud. `narration.txt` is an editorial basis for a later human voiceover, not an extra source of provider claims. The `flite` voice is synthetic and should be reviewed for intelligibility before handoff; captions alone remain a supported option.

The intended sample is the owner-provided `XSolar-20261123T154008Z-1-001.zip`. Pass its local path; the script never downloads documents or follows instructions inside them.

The normal production gate requires a Hyfin/owner login with a signed email claim. This repository's recorder uses that normal-user flow: export Playwright browser state after an authorized login, keep the file outside Git with private permissions, and pass it through `--storage-state /private/gaia-browser-state.json`. The recorder does not log its contents or copy it into outputs. It imports only cookies whose domain is exactly the app hostname or `.hostname`, and browser-storage entries whose origin exactly equals the app origin. Google, other applications and parent-domain sessions are excluded. Delete the state file after use according to the team's session policy.

Normal browser state is required by the repository recorder. When it is supplied, the recorder ignores `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` so a service identity cannot replace the email-bearing user identity. Service headers alone are not a supported alternative to the normal email gate. The script never sets context-wide credential headers, records a HAR, prints session data, clicks an identity-provider login button or requests an OTP.

The recorded operator verification used a separate private recorder with an expiring, exact-identity Cloudflare-signed service JWT. Its policy and token have been deleted, the credential file and transient buffers removed, and the normal email gate restored. The recording-only authentication code, bindings, diagnostics and video-upload route are absent from the final deployment. The revoked identity returns HTTP 401; unsigned workspace, source and video requests redirect to Access. Ordinary replay uses the normal-user command below. Credential values, identity identifiers and the private recorder remain outside Git.

Before replaying the workflow, the deployment owner must supply the internal HTTPS origin, enable the intake provider, configure the compute service's read-only `SUPABASE_READONLY_DB_URL`, and finish integration checks for document extraction and matching. The authenticated `/api/workspace/config` must return HTTP 200 with both `llm_configured` and `knowledge_configured` equal to `true`. Use the UI version with the selectors documented in the recorder: fresh `#new-opportunity`, auto-upload `#file-input`, structured question controls, typed intake editor, matching action, provider tabs and citation dialog. The sample ZIP must exist locally. Normal access gates remain active; a Pages URL alone is insufficient.

## Commands

First inspect the available arguments:

```sh
python3 analyst/video/record_walkthrough.py --help
```

A deployed run, after a normal authorized user has exported private browser state:

```sh
python3 analyst/video/record_walkthrough.py \
  --base-url https://INTERNAL-APP-HOST/ \
  --storage-state /private/gaia-browser-state.json \
  --sample-zip /absolute/path/XSolar-20261123T154008Z-1-001.zip \
  --output-dir /workspace/artifacts/gaia-analyst-walkthrough/replay/ \
  --narration flite --voice slt \
  --authorize-recording
```

`--authorize-recording` is a deliberate local guard against accidentally running model-backed work during setup. It is not an application authentication bypass. It only permits the recorder to click the real UI. The script refuses a configuration in which the model or live knowledge adapter is unconfigured. A local rehearsal requires `--allow-local` and is clearly marked local in its verification metadata.

Use `--preflight` with the same `--base-url`, `--storage-state` and `--sample-zip` to check authenticated app/model/knowledge readiness without uploading, synthesizing or matching. A login redirect or HTTP 401/403 means the normal-user state must be refreshed or its signed email is not authorized; service headers do not resolve that condition. The retained service-header helper keeps credentials on the exact app origin, fetches authenticated responses without following redirects, and strips those headers from other origins. Browser checks with temporary local origins verified both a cross-origin redirect and a direct external navigation.

The recorder creates a new opportunity rather than overwriting a colleague's work. It chooses the near-term XSolar debt facility as an analyst screening scope when the clarification asks which part of the raise to evaluate. The source says debt of up to approximately US$3M, but does not state a seniority, committed currency, or debt tenor. Those terms stay unresolved by default. It does not apply the document's project leverage ratio to the total US$19M raise, and does not present previously raised seed equity as a fresh funding ask.

Before synthesis it waits for the new-case action to finish, verifies the accepted extraction job reached a successful terminal state, and requires all 11 expected document rows. Ordinary visible upload errors stop the recording too. `--expected-documents` changes that count for an explicitly reviewed alternative source set; changing it does not change this script's XSolar-specific analyst answer policy.

To change the voiceover or produce a captions-only copy from an existing actual recording, reuse the saved raw video and timeline. This command performs local media processing only; it never opens a browser, authenticates or repeats paid intake calls:

```sh
python3 analyst/video/record_walkthrough.py \
  --output-dir /workspace/artifacts/gaia-analyst-walkthrough/replay/ \
  --render-existing --narration flite --voice slt
```

Use `--narration none` for the captions-only version. Narration will fail clearly rather than accelerate speech beyond 1.25× if a chapter is too short. The actual raw recording and timeline are retained before rendering, so media can be adjusted without rerunning the opportunity workflow.

The shipped edited tutorial uses multiple real captures and an edit manifest; `--render-existing` operates on a single unabridged recorder export. The retained continuation can be re-rendered from `/workspace/artifacts/gaia-analyst-walkthrough/unabridged/`. Use the separate `replay/` directory for a new recording so the reviewed sharing artifact stays intact.

## Offline verification completed

These helper checks passed without any deployed session, authentication, upload or model call:

- Python compilation, CLI loading, timestamp/caption generation and clarification-policy checks, including unknown tenor/currency and a separate unresolved equity scope.
- A temporary caption burn-in test encoded readable ASS captions into H.264 MP4.
- Actual Chromium requests between two temporary local origins verified that dummy Access credentials reached only the intended origin. Both a cross-origin redirect and a direct external navigation received neither credential.
- Synthetic browser-state filtering retained only the exact app-host cookies and exact app origin, excluding parent domains, subdomains, Google and other application storage. CLI checks verified that deployed recording requires private normal-user browser state.
- FFmpeg `flite` with voice `slt` generated non-silent 24 kHz mono PCM. An eight-second neutral helper clip encoded as captioned H.264 video with AAC narration, with the expected duration.
- All 12 chapter-caption templates fit their shortest normal recording holds at the original speech speed; no speech acceleration was needed in that timing check.

Live verification also passed: actual document extraction, native Anthropic `claude-sonnet-5-5` synthesis, clarification jobs, confirmed matching through the production read-only knowledge connection, and both provider drawers. Independent review checked 14 raw frames and eight encoded frames for privacy, source amounts, unknown financing terms, real tab content and readability. Narrated captions clear after speech so the reading pause leaves the app unobscured.

All helper media was temporary and deleted. The live walkthrough and its separate verification artifacts retain the actual successful workflow evidence.

## Outputs and handoff

Generated files go only to the requested output directory:

- `walkthrough.mp4`: H.264, captioned actual browser recording.
- `walkthrough-master.mp4`: the reviewed local master; `unabridged/` retains the original continuation and its audit files.
- `walkthrough.vtt` and `walkthrough.ass`: timed captions.
- `transcript.txt`: captions and actual clarification answers.
- `timeline.json`: chapter times and interaction notes.
- `network-events.json`: safe API paths, HTTP statuses, opportunity/job identifiers and job stages. No request headers, credentials or source bodies are written.
- `edits.json`, `matching-proof.json`, `source-verification.json`: actual edit intervals, saved knowledge-snapshot counts/hash, and original archive verification.
- `verification.json`: base origin, git revision, actual provider names, configuration-readiness result and recording environment. It contains no tokens or full request bodies.
- `narration.wav` and `narration.json`, when requested: local synthetic speech and its actual chapter timings/voice settings.
- `raw/`: Playwright's source WebM. Keep it private and remove after the final MP4 is approved if retention is unnecessary.

Review the MP4 itself before handoff. Check that source references remain legible, no contact/footer section or credential appears, all narrated amounts match the displayed source, the model's unresolved fields remain visible, and the final provider deep dives use real returned providers. The narration must not describe a provider as a live financing commitment or infer an unsupported mandate.

The approved MP4 is published at [the private walkthrough](https://gaia-capital-stack.pages.dev/help/walkthrough), backed by private R2 key `help/walkthrough.mp4`. It is 9,582,363 bytes with SHA-256 `f204a07aa139a0ebe1b35a0e2dee6478b8f0f95c86814f82ff88bcf8469a9b00`. Full download returned HTTP 200 with an identical checksum; seeking returned HTTP 206, and the actual browser player reached ready state 4 and advanced without errors. Future replacements require private operator upload and the same review. Never place this media in the public demo's bucket or asset bundle.
