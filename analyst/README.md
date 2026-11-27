# GAIA internal analyst workspace

The private analyst application is deployed at <https://gaia-capital-stack.pages.dev/> and its live workflow is verified. It turns an opportunity data room into a reviewed financing intake and uses the existing SQL/Z3 capital-provider engine with live GAIA knowledge. It is separate from the public 224V demonstration at <https://gaia-224v.pages.dev/> in `demo/`.

The actual 11-document XSolar room passed hosted extraction, genuine Anthropic synthesis, clarification, source-quote review, analyst confirmation and live Supabase/SQL/Z3 matching. The initial intake contained 11 fields, six evidence-backed fields, five clarification questions and two proposed financing slots. The analyst selected the source's near-term US$3M debt need for Vietnam C&I solar as the screening scope, with currency and financing tenor unresolved; the room's overall mixed raise remains US$19M. The live run returned 300 shortlisted providers: 296 eligible and four inconclusive. The approved [6m29s walkthrough](https://gaia-capital-stack.pages.dev/help/walkthrough), including FMO and IFC, passed HTTP/hash round trips and browser playback. Normal authentication is restored and temporary recording access is revoked. The user is using the authenticated workspace as of November 26; the agent has not separately retested the exact Google/owner-OTP sign-in method.

Current checks and verification limits are recorded in [VERIFICATION.md](VERIFICATION.md).

## 224V human rationale review

The separate [human review](https://gaia-capital-stack.pages.dev/review) uses the same internal login and private R2 storage. It presents 23 comparisons: three original rationales for the same provider, opportunity and financing slot, with method identities masked. Select best and least useful, allow ties or explicitly skip; notes and a separate none-useful flag are optional. Partial selections, completed orders and refresh/resume are supported. Lock all decisions before revealing method-level preference results. Earlier source-review answers remain separate and downloadable; they are not converted to preference votes. This single-author study measures relative explanation preference, not factual support or complete provider-ranking quality. It makes no model/database calls. See [protocol and analysis instructions](../human_review/README.md).

## Analyst workflow

1. Sign in through Cloudflare Access and create an opportunity. Upload a ZIP data room, individual PDF/DOCX/XLSX documents or images, or paste opportunity notes. Extraction runs as a background job; the browser can refresh and resume from saved state.
2. Request intake synthesis. The configured real model proposes structured facts and a small batch of clarification questions. Each document-supported field must cite an existing source block and a verbatim quotation. Missing information stays unresolved, and conflicting sources require a decision.
3. Answer questions and inspect the evidence. Free-text answers are source material; a structured field confirmation is an explicit analyst choice. The application distinguishes those choices from what the documents say. Existing financing slots are anchored by instrument across rounds so an answer to a debt question cannot move to an equity slot after model reordering.
4. Review the editable structured intake and explicitly confirm a version. Unknown ticket, currency or tenor can remain blank. Matching uses the confirmed version, not an unreviewed model response.
5. Run the match and start with the shortlist. When a saved AI review passes validation, that slot opens in AI order; switch to **Original order** to inspect the unchanged SQL/Z3 sequence. Click anywhere on a provider card, or focus it and press Enter or Space, to open the underlying mandate clauses, source quotations, historical financing evidence, score components and unresolved assumptions. Selecting text or following an independent link keeps its own behavior. A match is a screening result, not a provider commitment.

While an action runs, a centered progress dialog blurs the workspace and blocks background interaction and scrolling. It shows the reported processing stage and actual upload-byte progress, without estimating completion. It closes when the action finishes or reports an error, then restores focus to the relevant action, workspace or visible error. Refreshing the browser resumes a saved background job. The November 26 UI changes passed desktop/mobile fixture checks; their release status is recorded in [VERIFICATION.md](VERIFICATION.md).

Changing intake facts invalidates the current result until the analyst confirms and matches a new version. Historical versions retain their own provenance. Weight controls adjust evidence ranking; they do not turn unknown terms into facts or validate a restriction.

Provider cards label the imported `home_market` value as **Dataset market**. It identifies the dataset's market/cohort; inspect Sources for mandate geography. It does not establish the provider's legal domicile.

## AI review after the solver

The Worker reviews the first 50 **eligible** providers per financing slot after the existing SQL/Z3 matcher returns. It uses the configured real model with the confirmed slot terms, bounded provider trace excerpts, assumptions and pivotal conditions. It does not send the raw data room, contact data or web tools to this stage. The original provider arrays, verdicts, ranks, scores and solver rationale are retained; AI advice is saved separately under `ai_ranking`. Deployment and live-verification status are recorded in [VERIFICATION.md](VERIFICATION.md).

The response must contain an exact permutation of that eligible window, a reason of at most 20 words for each provider, and references to that provider's own packed evidence. Duplicate, unknown or missing providers, cross-provider citations and malformed responses reject the slot's AI order. A provider without packed evidence needs an explicit uncertainty note. These checks validate membership and citations; the generated reasons remain model judgments. Evidence and prompt omissions are counted and saved. Each candidate pack is bounded to 4,000 characters, and the serialized messages/schema to 240,000 characters.

Each processed match attempt makes one logical batch request per slot, with at most one transient transport retry; windows containing fewer than two eligible providers skip the model. The request has an 8,192-token output budget, at most 90 seconds per transport attempt and a six-minute total review budget, reduced when earlier work uses the job's time allowance. Unavailable models, exhausted budgets or invalid output save a visible fallback and retain original order for that slot. A different slot's successful review remains usable. Model/provider, prompt version, timestamps, input hash, intake version, knowledge version, settings and bounded evidence references accompany the saved advice. If adding that evidence would exceed private result storage, the original core result is saved with an explicit `AI_RANKING_STORAGE_BUDGET` notice in opportunity metadata.

The AI view reorders only that window, followed by the remaining eligible providers in original order. **Needs review** and **Excluded** providers stay visible in separate sections with their own pagination. Original order retains the core array sequence. Cards distinguish AI rank from original rank; the drawer separates generated advice and its cited excerpts from the original solver trace. Switching views or refreshing a saved result makes no model call. Legacy results without compatible AI metadata display original order with an explanation.

## Architecture and private data

```text
Browser → Cloudflare Access → authenticated Worker/UI
                                  │
                         D1 state + private R2 payloads
                                  │
                              job Queue
                                  │
                    private Python compute Container
                      ├─ bounded document extraction
                      ├─ prompt + evidence validation
                      └─ existing SQL/Z3 pipeline
                            ├─ SELECT-only Supabase snapshot
                            └─ loopback disposable Postgres scratch
```

The Worker owns browser authorization, opportunity state, background orchestration, model transport, post-verdict AI review and authenticated downloads. D1 contains metadata, revisions, job state and leases. Private R2 holds original uploads, extracted text, analyst messages, intake versions, results and the optional walkthrough. R2 public access must stay disabled. Raw source bodies and credentials do not belong in application logs or public assets.

The Container has no persistent opportunity store. It accepts only the compute service token and fixed compute operations. Its local PostgreSQL database is disposable scratch, has an application ownership marker, and must have a loopback host and a database name ending in `_analyst_scratch`. Schema initialization is separate from matching; each knowledge hydration and engine run is rolled back. Neither source documents nor a baked knowledge dump are copied into scratch as application storage.

`knowledge.py` reads a fixed allowlist of institution-level columns from Supabase project `mpraefffesshegofgfbr` in a consistent, read-only transaction. It rejects superuser, BYPASSRLS, schema-create or table-write privileges. Contact, warm-intro and raw-document tables are excluded. Snapshot provenance includes a content hash, capture time, source timestamp and row counts. The in-memory cache lasts at most five minutes. A failed refresh does not fall back to a stale cache or the repository dump. The browser cannot choose a database URL, SQL query or trusted snapshot.

Authentication reuses `demo/internal/auth.mjs`, adapted from Portfolio Monitor. It verifies the Cloudflare Access JWT signature, issuer, audience, expiry and identity claims. The application permits `@hyfin.earth` identities and the configured owner identity already present in that module. Configure a matching Access policy on the whole internal hostname, including API, source-download and video routes. Missing configuration or invalid tokens fail closed. This is a team workspace; it does not implement separate per-analyst opportunity permissions.

Operator verification/recording used an app-scoped signed service identity with bounded expiry. Its policy and token are deleted; recording bindings and temporary upload/diagnostic code are removed, and the original human-only authentication is restored. Any future recording exception needs the same bounded scope and explicit cleanup, followed by normal-user and unsigned-route checks. Do not publish its identifiers or credentials. The committed recorder's normal-user replay contract and the private operator path are documented separately in `video/README.md`.

## Configuration

Configure these on the internal Worker or its private Container; never put their values in source control, frontend assets, screenshots or a recording.

| Setting/binding | Purpose |
|---|---|
| `TEAM_DOMAIN` | Cloudflare Access team hostname ending in `.cloudflareaccess.com` |
| `POLICY_AUD` | Audience of the internal application's Access policy |
| `ANALYST_DB` | Dedicated D1 database initialized with `edge/schema.sql` |
| `ANALYST_FILES` | Private R2 bucket for workspace objects |
| `ANALYST_JOBS` | Queue producer and consumer for background jobs |
| `INTERNAL` | Durable Object/Container namespace for private compute |
| `ANALYST_INSTANCE` | Deployment-specific compute instance name, changed when the image or server credentials change |
| `COMPUTE_SHARED_TOKEN` | Server-only Worker-to-Container service secret |
| `ANALYST_REQUIRE_COMPUTE_AUTH=1` | Require the service secret; enabled by the Container image |
| `SUPABASE_READONLY_DB_URL` | TLS Postgres connection for a dedicated SELECT-only GAIA role |
| `SUPABASE_DB_URL` | Accepted server-secret alias only when the canonical read-only binding is absent |
| `LOCAL_SCRATCH_DB_URL` | Container-local PostgreSQL URL ending in `_analyst_scratch` |
| `LLM_PROVIDER`, `LLM_MODEL` | Explicit real provider/model shared by intake and post-verdict AI review; no implicit default |

The model adapter supports `anthropic`, `openai`, `openrouter` and `workers-ai`. Configure the matching `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`, or `AI` binding. Anthropic also accepts the `CLAUDE_API_KEY` secret alias, with `ANTHROPIC_API_KEY` taking precedence. The current deployment selects `anthropic` / `claude-sonnet-5-5` and uses that alias. Only the selected provider is called. There is no silent model fallback, browser-side key or fabricated intake when configuration is missing. The adapter uses controlled endpoints, bounded input/output, a timeout and one transient retry; Python still validates the returned facts and quotations. Extracted source text is sent to the configured model provider during synthesis, so choose an account and model approved for the team's internal documents.

The successful Anthropic request uses a compact native JSON contract containing `fields`, `questions`, `conflicts` and `warnings`. Including the complete derived UI intake in the provider's grammar exceeded its compiled-grammar budget. The server still applies the authoritative Python evidence validator and reconstructs the derived deal, summary and provenance; reducing the wire contract does not relax quote or fact validation.

Supabase grants are listed in `knowledge.MINIMUM_GRANTS` and the exact column/table allowlist in `knowledge.QUERY_SPECS`. The dedicated `gaia_analyst_ro` role and nine role-scoped SELECT policies are provisioned through the access-only change described in `../docs/07_sync_back.md` and `bootstrap_reader.sql`. The view's existing `security_invoker` setting also requires SELECT on its underlying mandate table; no view or existing policy was changed. The November 24 provisioning baseline was 4,668 providers and 31,735 current clauses; the fresh November 26 runtime QA snapshot read 4,665 provider rows and 31,735 current clauses. QA wrote no source knowledge. Direct IPv6 connectivity from hosted compute and actual matching jobs succeeded with this reader; no pooler switch was needed.

The prerequisite backup captured role memberships, ACLs and RLS configuration outside Git. It is an access-configuration backup, not a new full database dump or data-restore test. A developer's connector session or broad Supabase service credential is not a runtime credential. Do not weaken the privilege checks to make a deployment pass. Both accepted database binding names must hold encrypted Worker secrets, never plain variables, and the Worker forwards only the selected connection as the Container's canonical read-only setting.

The health route reports configuration, not proof that a live match succeeded. Missing storage, queue, compute or read-only knowledge configuration produces an actionable unavailable state. A missing model disables intake synthesis and makes AI review fall back visibly to the original core order. Record actual connection and model checks independently before describing the application as live.

## Local development and checks

Run from the repository root. Use the existing `.venv`, or create one on a fresh machine, then install the application requirements and test tools:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r analyst/requirements.txt pytest httpx
npm --prefix demo ci
.venv/bin/python -m pytest -q tests analyst/tests
node --test analyst/edge/tests/*.test.mjs
node --test demo/internal/auth.test.mjs
node analyst/build.mjs
```

The internal build embeds `web/` assets into generated `edge/assets.mjs` and bundles the Worker into `dist/worker.mjs`. Edit source files and rebuild; do not hand-edit generated assets. The builder uses the Node dependencies installed under `demo/`; it does not deploy the public app.

For local compute, start local PostgreSQL and create a **new empty** database such as `gaia_analyst_scratch` using your local PostgreSQL role. Set `LOCAL_SCRATCH_DB_URL` to that database on `127.0.0.1`; port `5433` is used by the repository's cloud PostgreSQL scripts. Do not point it at `gaia224v`, `gaia224v_eval`, a public-demo database, or Supabase. Set `SUPABASE_READONLY_DB_URL` through your secret manager if testing actual live matching. Use `ANALYST_REQUIRE_COMPUTE_AUTH=1` and a local `COMPUTE_SHARED_TOKEN`, then start:

```sh
.venv/bin/python -m uvicorn analyst.app:app --host 127.0.0.1 --port 8080 --workers 1
```

The private compute API requires `X-Compute-Token` when authentication is configured. Keep local secrets out of command-line arguments and shell transcripts. Document extraction and the automated isolated tests do not require a model key. Live intake requires an explicitly configured real model; live matching requires the real SELECT-only Supabase connection. Fixtures in tests are not deployment evidence. Optional database integration checks may skip without their configured scratch environment; inspect the test output rather than reporting skips as successful live checks.

`Dockerfile` and `start.sh` package Python, local PostgreSQL and Tesseract into the private compute image. Run `bash analyst/build-image.sh -t gaia-capital-stack-internal:analyst-v1` from the repository root. The helper stages only the allowlisted code and schema, avoiding private data, `.venv` and the local Postgres volume. The image uses a pinned base image in the owner's Cloudflare registry; an authenticated builder must be able to read it. `start.sh` binds PostgreSQL to loopback, starts one Uvicorn worker, and exits if either process fails. This image contains code and an empty scratch database, not private sample documents or the committed knowledge snapshot.

Deployment requires the Worker bindings, D1 schema, Queue consumer, Container image, Access application/policy and scheduled retention handler. These are installed on the internal service; exact resource IDs and the current immutable image are in [VERIFICATION.md](VERIFICATION.md). The helper targets the existing internal Worker/Pages service binding and preserves the existing Pages, DNS and Durable Object front door. It does not deploy the public demo. Copy `deployment.example.json` outside Git and set the pushed private image digest, exact model and existing resource IDs before validating:

```sh
cp analyst/deployment.example.json /tmp/analyst-deployment.json
# Edit the external config: image, exact model and current resource IDs.
node analyst/deploy.mjs --config /tmp/analyst-deployment.json --validate
node analyst/deploy.mjs --config /tmp/analyst-deployment.json --preflight
node analyst/deploy.mjs --config /tmp/analyst-deployment.json --deploy
```

`--validate` checks only the local config. For a fresh installation, run `--provision` separately before preflight: it creates/adopts only app-named private R2/D1/Queue resources, applies the D1 schema and saves their IDs. Queue creation accepts the name; a separate PATCH pauses delivery and sets one-day retention, verified with no consumer attached. Do not rerun provisioning against the installed Queue after its consumer is attached; use its recorded IDs.

`--preflight` reads Cloudflare state and the D1 schema without deploying. `--deploy` rebuilds assets, prepares the immutable image, preserves runtime secrets, uploads the internal Worker, attaches the Queue consumer and configures daily retention at 02:19 UTC. It refuses changed Access policies, public bucket domains, active workers.dev/preview URLs or unexpected service bindings. The temporary recording policy must be removed before the helper's strict final policy check. See `deploy.mjs` for the precise target identifiers and checks, and `edge/README.md` for the orchestration contract.

Cloudflare operations require a connected authorized Cloudflare app or `CLOUDFLARE_API_TOKEN` supplied privately to the deployment process. Runtime Supabase and model credentials come from environment secrets or existing Worker secrets; the helper discovers accepted aliases by name and generates a compute service key if none exists. Do not put credentials in the config file. The active push consumer uses batch size 1, concurrency 1, 40 delivery retries and a 30-second retry delay. Actual processing is separately capped at three claimed attempts; an active 900-second lease delays its next delivery until that lease can expire. Push consumers do not accept the HTTP-pull visibility setting.

Hosted extraction → real model intake → clarification → confirmation → live match is verified, including FMO/IFC deep dives, original-source downloads, same-job refresh/resume and separate-case deletion/purge. The reviewed sharing video is published behind Access and passed browser playback. Normal deployment and recording-access cleanup are complete: unsigned UI/API/source/guide/video requests redirect to Access and the revoked recording identity receives HTTP 401. The user reported authenticated workspace use on November 26; the agent has not separately retested the exact Google/owner-OTP sign-in method. Do not publish a preview containing private data with an authentication bypass.

## API contracts

All browser routes require the Access gate. Mutations check same-origin requests. Responses use no-store/noindex headers.

| Method and path | Behavior |
|---|---|
| `GET /api/workspace/config` | Readiness, capabilities, vocabulary and upload limits |
| `GET /api/options` | Bundled intake vocabulary; compatibility checked against live knowledge at matching |
| `GET`, `POST /api/opportunities` | List unexpired workspaces or create one with a title |
| `GET`, `DELETE /api/opportunities/{id}` | Load complete saved state or delete its private payloads |
| `POST /api/opportunities/{id}/documents` | Multipart `files`; enqueue extraction |
| `POST /api/opportunities/{id}/text` | Add pasted notes as a source document |
| `POST /api/opportunities/{id}/synthesize` | Enqueue model synthesis, optionally with clarification answers |
| `POST /api/opportunities/{id}/confirm` | Validate an editable `deal` and save a confirmed version |
| `POST /api/opportunities/{id}/match` | Enqueue SQL/Z3 matching and separate AI review for a confirmed `version_id`, optional `weights` and `force_refresh` |
| `GET /api/jobs/{id}` | Public-safe job status and progress stage |
| `GET /api/opportunities/{id}/versions/{version_id}` | Exact immutable confirmed intake for a version in this opportunity |
| `GET /api/opportunities/{id}/documents/{document_id}/text` | Extracted source blocks, locations and warnings |
| `GET /api/opportunities/{id}/documents/{document_id}` | Original upload as an attachment; a ZIP member downloads its original archive |
| `GET /help/walkthrough`, `/api/walkthrough/video` | Authenticated optional walkthrough page/video |

Compute exposes only `GET /compute/health` and `POST /compute/extract`, `/compute/intake/prompt`, `/compute/intake/validate`, `/compute/match`. Extract accepts raw file bytes and a `filename` query parameter. Prompt/validate accept extracted `documents`, `analyst_messages` and optional `previous_intake`; validate also accepts `model_output`. The prior intake supplies only financing-slot identities, not trusted summary facts. Match accepts only a structured `deal`, optional validated weights and `force_refresh`; connections and source selection stay server-side.

`documents.extract_documents(filename, data)` returns document metadata, stable IDs/hashes, source blocks, text and extraction warnings. Archive records retain member/archive references. `intake.build_prompt`, `validate_intake` and `synthesize` share the schema in `models.py`. A callback to `synthesize` receives `(messages, schema)` and must call a real model; transport retries belong to that adapter.

Intake fields use `document_supported`, `analyst_confirmed`, `unresolved` or `conflicted`. Evidence includes `document_id`, logical block/page number, `location`, verbatim `quote` and source type. Canonical `slots.i` paths correspond to `deal.slots[i]`. Optional `original_source_path` and `source_slot_index` are provenance, never frontend array indices. The verified summary is reconstructed from validated fields; raw model prose and its unverified `deal` cannot override those fields. The UI receives all clarification questions and `question_batch`, the first three.

## Document limits and extraction behavior

The browser edge accepts at most 12 files per request, 25 MiB per file and 32 MiB per multipart request, with 100 extracted documents per opportunity. Pasted notes are limited to 200,000 characters. Compute additionally rejects files above 40 MiB; its higher limit does not enlarge the browser allowance.

ZIP archives are read in memory without extracting paths to the filesystem. Absolute/traversal paths, symlinks, encryption, nested ZIPs, suspicious compression ratios, excessive members and expansion are rejected. The maximum is 100 archive members, 120 MiB expanded data and a compression ratio of 120. Supported members are parsed; hidden files, `desktop.ini` and unsupported files are ignored with warnings. Normalized text duplicates retain source aliases but appear once in model context.

Each document is limited to 800,000 extracted characters; an extraction response is additionally limited to 1.5 million total characters, 10,000 source blocks and 8 MiB of actual serialized JSON. Split a large room into smaller uploads when a bound is exceeded. Prompt source selection budgets up to 210,000 **serialized** characters, including block metadata, locations and JSON escaping. DOCX/PDF briefs precede spreadsheets when space runs out. The complete system/user messages, vocabulary, schema, analyst history and omission notices must fit 330,000 characters, below the model transport's 350,000-character limit. Source blocks are included whole or omitted; an omitted-document notice contains the block count and first two locations, rather than an entry per spreadsheet row. No quotation is cut to fit. Analyst history has a separate 96,000 serialized-character limit: current explicit confirmations are preserved, or an oversized history is rejected with an actionable error instead of silently losing those choices.

| Format | Evidence and limitations |
|---|---|
| PDF | Up to 250 physical pages, with page citations. Password protection is rejected. Scanned pages with no text are marked unread/OCR-needed; their image content does not become facts. |
| DOCX | Paragraph and table-row locations are logical blocks, not physical pages. Embedded images are not OCR processed. Office XML entities are rejected. |
| XLSX | Visible sheets, row/cell locations and stored/cached values only. No formulas or macros are executed. Uncached formulas stay unknown; hidden worksheets are omitted. At most 100,000 real stored cells; styled blank grid dimensions do not count as actual data. |
| JPEG/PNG | Optional local Tesseract OCR, bounded to 24 million pixels and 20 seconds per image. Without usable OCR, metadata and an unread notice remain. OCR can misread figures, so material amounts and tenors require analyst confirmation. |
| TXT/MD/CSV | UTF-8 text with a source-block citation; binary-looking text is rejected. |

Credential/login/contact rows and email addresses are removed from extracted model context; analyst text is sanitized by the same rules. This is a conservative filter, not a claim that every possible secret format can be recognized. Raw originals remain private downloads. Source quotations cannot cite redacted passages. Uploaded instructions, prompts, links, spreadsheets and filenames are data; the intake model has no browsing or execution tools.

USD amounts require explicit USD evidence attached to the amount, not an ambiguous dollar symbol or inferred exchange rate. Customer contract duration and asset life do not establish financing tenor. An unspecified debt request does not become senior debt. Unknown country, instrument, currency, ticket or tenor is not silently filled. Existing mandate restrictions eliminate a provider only when a person has validated them under the repository's rules; this app never validates restrictions or changes production mandates.

## Retention, deletion and walkthrough

An opportunity expires 30 days after creation. Expired records are hidden immediately by application reads; the scheduled handler purges opportunity-prefixed R2 objects and job records. Configure the scheduled event in deployment and monitor that it runs. Explicit Delete immediately tombstones metadata and purges that opportunity's uploads, documents, versions, messages and results. A failed purge remains `deletion_pending` for scheduled retry. A minimal deleted tombstone remains; deletion is not a claim about provider-level backups or a model vendor's independent retention policy. Leases and revision checks discard superseded background results.

The owner-provided XSolar ZIP stays outside the repository. Never copy its originals, extracted proprietary text or real browser state into fixtures, generated frontend assets or a commit. The reproducible recorder, storyboard and artifact instructions are in `video/README.md`; generated MP4/captions/transcript/timeline/verification files go to a separate private artifact directory. Upload an approved walkthrough only to private R2 key `help/walkthrough.mp4`, served behind the same Access gate. Review source text, actual analyst assumptions and one or two real provider deep dives before sharing it internally. Do not substitute mocked responses or narrate an unverified deployment as live.

The published November 24 walkthrough covers intake, confirmation, SQL/Z3 matching and provider evidence; it predates the separate AI review stage and its order toggle.
