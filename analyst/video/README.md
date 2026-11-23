# Internal analyst walkthrough

This directory contains the recorder and the plan for a real browser walkthrough. The video is an internal artifact, not a public CS224V asset. Its sample data room is proprietary and is supplied by the owner. No raw source documents, browser storage state, service credentials or generated media are committed here.

Recording status: prepared and checked offline. The deployed walkthrough remains pending the live intake-model credential, read-only Supabase runtime connection and authorized internal deployment. No completed workflow video is claimed by these files.

The recorder must run only after the application, the intake model, and the live Supabase connection have passed their independent checks. It does not intercept model responses or replace application data. Clarification answers are entered through the UI. A fact not supported by the sample remains unknown, or is identified explicitly as an analyst demonstration assumption.

## Inputs and authentication

Use Python 3.9 or later, Python Playwright, system Chromium, `ffmpeg` and `ffprobe`. The checked environment used Python 3.12.14, Playwright 1.62.0, Chromium 156.0.8078.79 and FFmpeg 7.1.5. Captions are always included. Optional local narration uses FFmpeg's `flite` filter, which is available in this environment with `awb`, `kal`, `kal16`, `rms` and `slt` voices. It requires no speech service or model call.

The recorder speaks only the captions for the interactions that actually occurred, aligned to their recorded chapter times. It does not read arbitrary source-document text aloud. `narration.txt` is an editorial basis for a later human voiceover, not an extra source of provider claims. The `flite` voice is synthetic and should be reviewed for intelligibility before handoff; captions alone remain a supported option.

The intended sample is the owner-provided `XSolar-20261123T154008Z-1-001.zip`. Pass its local path; the script never downloads documents or follows instructions inside them.

The current deployed gate requires a normal Hyfin/owner login with a signed email claim. Access service credentials alone cannot pass that backend check. Export Playwright browser state after a normal authorized login, keep the file outside Git with private permissions, and pass it through `--storage-state /private/gaia-browser-state.json`. The recorder does not log its contents or copy it into outputs. It imports only cookies whose domain is exactly the app hostname or `.hostname`, and browser-storage entries whose origin exactly equals the app origin. Google, other applications and parent-domain sessions are excluded. Delete the state file after use according to the team's session policy.

Normal browser state is currently required for deployed recording. When it is supplied, the recorder ignores `CF_ACCESS_CLIENT_ID` and `CF_ACCESS_CLIENT_SECRET` so a service identity cannot replace the email-bearing user identity. Origin-isolated service-header code remains for future integrations; it is not a supported alternative to the current email gate. The script never sets context-wide credential headers, records a HAR, prints session data, clicks an identity-provider login button or requests an OTP. No backend authorization policy is weakened for recording.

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
  --output-dir /workspace/artifacts/gaia-analyst-walkthrough/ \
  --narration flite --voice slt \
  --authorize-recording
```

`--authorize-recording` is a deliberate local guard against accidentally running model-backed work during setup. It is not an application authentication bypass. It only permits the recorder to click the real UI. The script refuses a configuration in which the model or live knowledge adapter is unconfigured. A local rehearsal requires `--allow-local` and is clearly marked local in its verification metadata.

Use `--preflight` with the same `--base-url`, `--storage-state` and `--sample-zip` to check authenticated app/model/knowledge readiness without uploading, synthesizing or matching. A login redirect or HTTP 401/403 means the normal-user state must be refreshed or its signed email is not authorized; service headers do not resolve that condition. The retained service-header helper keeps credentials on the exact app origin, fetches authenticated responses without following redirects, and strips those headers from other origins. Browser checks with temporary local origins verified both a cross-origin redirect and a direct external navigation.

The recorder creates a new opportunity rather than overwriting a colleague's work. It chooses the near-term XSolar debt facility as an analyst screening scope when the clarification asks which part of the raise to evaluate. The source says debt of up to approximately US$3M, but does not state a seniority, committed currency, or debt tenor. Those terms stay unresolved by default. It does not apply the document's project leverage ratio to the total US$19M raise, and does not present previously raised seed equity as a fresh funding ask.

To change the voiceover or produce a captions-only copy from an existing actual recording, reuse the saved raw video and timeline. This command performs local media processing only; it never opens a browser, authenticates or repeats paid intake calls:

```sh
python3 analyst/video/record_walkthrough.py \
  --output-dir /workspace/artifacts/gaia-analyst-walkthrough/ \
  --render-existing --narration flite --voice slt
```

Use `--narration none` for the captions-only version. Narration will fail clearly rather than accelerate speech beyond 1.25× if a chapter is too short. The actual raw recording and timeline are retained before rendering, so media can be adjusted without rerunning the opportunity workflow.

## Offline verification completed

These helper checks passed without any deployed session, authentication, upload or model call:

- Python compilation, CLI loading, timestamp/caption generation and clarification-policy checks, including unknown tenor/currency and a separate unresolved equity scope.
- A temporary caption burn-in test encoded readable ASS captions into H.264 MP4.
- Actual Chromium requests between two temporary local origins verified that dummy Access credentials reached only the intended origin. Both a cross-origin redirect and a direct external navigation received neither credential.
- Synthetic browser-state filtering retained only the exact app-host cookies and exact app origin, excluding parent domains, subdomains, Google and other application storage. CLI checks verified that deployed recording requires private normal-user browser state.
- FFmpeg `flite` with voice `slt` generated non-silent 24 kHz mono PCM. An eight-second neutral helper clip encoded as captioned H.264 video with AAC narration, with the expected duration.
- All 12 chapter-caption templates fit their shortest normal recording holds at the original speech speed; no speech acceleration was needed in that timing check.

All helper media was temporary and deleted. These checks verify the recorder's media and credential handling; live application verification and the final recorded walkthrough remain separate pending work.

## Outputs and handoff

Generated files go only to the requested output directory:

- `walkthrough.mp4`: H.264, captioned actual browser recording.
- `walkthrough.vtt` and `walkthrough.ass`: timed captions.
- `transcript.txt`: captions and actual clarification answers.
- `timeline.json`: chapter times and interaction notes.
- `verification.json`: base origin, git revision, actual provider names, configuration-readiness result and recording environment. It contains no tokens or full request bodies.
- `narration.wav` and `narration.json`, when requested: local synthetic speech and its actual chapter timings/voice settings.
- `raw/`: Playwright's source WebM. Keep it private and remove after the final MP4 is approved if retention is unnecessary.

Review the MP4 itself before handoff. Check that source references remain legible, no contact/footer section or credential appears, all narrated amounts match the displayed source, the model's unresolved fields remain visible, and the final provider deep dives use real returned providers. The narration must not describe a provider as a live financing commitment or infer an unsupported mandate.

The deployment owner can upload the approved MP4 to the application's private R2 key `help/walkthrough.mp4`. The authenticated help route may stream that object with range requests. It must never be placed in the public demo's bucket or asset bundle.
