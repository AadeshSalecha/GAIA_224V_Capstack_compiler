# Private analyst edge service

This Worker serves the internal workspace, private source documents, job status,
and walkthrough video. It writes only its own D1/R2 application state. Supabase is
read by the Python compute container through a dedicated read-only connection;
the Worker never writes to the knowledge database.

## Authentication and deployment bindings

Every HTTP request passes `demo/internal/auth.mjs` before any asset, D1 row, R2
object, or container is accessed. The gate verifies the Cloudflare Access JWT
signature, issuer, audience, expiry, and identity. Configure a separate Access
application for this internal hostname and its own `POLICY_AUD`. The existing
allowlist permits Hyfin email addresses and the repository owner's exact Gmail
address. Do not add a browser authentication bypass or a public R2 bucket.

| Binding / variable             | Purpose                                                       |
| ------------------------------ | ------------------------------------------------------------- |
| `TEAM_DOMAIN`                  | Access team hostname, ending in `.cloudflareaccess.com`       |
| `POLICY_AUD`                   | Audience of the internal Access application                   |
| `ANALYST_DB`                   | Private D1 database initialized with `schema.sql`             |
| `ANALYST_FILES`                | Private R2 bucket; public access must remain disabled         |
| `ANALYST_JOBS`                 | Queue producer and Worker push-consumer binding               |
| `INTERNAL`                     | Durable Object namespace for exported `InternalContainer`     |
| `ANALYST_INSTANCE`             | Optional compute instance name; default `analyst-compute-v1`  |
| `SUPABASE_READONLY_DB_URL`     | Secret dedicated read-only Postgres connection                |
| `SUPABASE_DB_URL`              | Server-only connection alias; canonical read-only URL wins    |
| `LOCAL_SCRATCH_DB_URL`         | Container-local scratch database connection                   |
| `COMPUTE_SHARED_TOKEN`         | Secret used only for Worker-to-container authentication       |
| `ANALYST_REQUIRE_COMPUTE_AUTH` | Set to `1` in production                                      |
| `LLM_PROVIDER`                 | Explicit `anthropic`, `openai`, `openrouter`, or `workers-ai` |
| `LLM_MODEL`                    | Explicit model ID supported by the selected provider          |
| `ANTHROPIC_API_KEY`            | Secret required for the Anthropic provider                    |
| `CLAUDE_API_KEY`               | Anthropic secret alias; `ANTHROPIC_API_KEY` takes precedence  |
| `OPENAI_API_KEY`               | Secret required for the OpenAI provider                       |
| `OPENROUTER_API_KEY`           | Secret required for the OpenRouter provider                   |
| `AI`                           | Workers AI binding, required only for `workers-ai`            |

The container listens on port 8080 and must have no directly published HTTP
route. Its compute endpoints require the shared token in production. The Worker
generates `X-Compute-Token` from its server secret; it removes browser JWT and
browser-supplied compute-token headers before forwarding. Only the connection,
scratch database, and compute-auth variables above enter the container. Model API
credentials remain on the Worker. Change `ANALYST_INSTANCE` when rotating the
compute token or database connection to start a fresh container with the new
environment. Compute sleeps after five minutes of inactivity.

Store both model and database credentials as Cloudflare secrets, including the
accepted aliases. The Worker maps `SUPABASE_DB_URL` to the container's canonical
`SUPABASE_READONLY_DB_URL` only when the canonical Worker binding is absent; it
does not pass the alias through. The Python service applies the same dedicated
read-only role and project checks to either supplied value. Anthropic accepts
`CLAUDE_API_KEY` when a valid `ANTHROPIC_API_KEY` is absent. Alias support does not
select a provider or model: set `LLM_PROVIDER=anthropic` and an explicit supported
`LLM_MODEL` separately.

Generate `assets.mjs` from `analyst/web` using the repository's analyst build
script before bundling this Worker. The asset map is `{path: [body, mimeType]}`;
it contains application assets only, never uploaded documents or secrets.

Configure the Queue push consumer with batch size 1, concurrency 1, retry delay
30 seconds, and 40 maximum delivery retries. A delivery that finds an active
lease waits 900 seconds; processing itself remains capped at three claimed
attempts, including crashed attempts. Push consumers do not expose the HTTP-pull visibility
timeout setting. The consumer awaits the entire job rather than delegating it to
a fetch `waitUntil` callback. Configure a daily scheduled event for retention
cleanup. Failed deletion cleanup is also retried by this scheduled event.

## Persistence and job lifecycle

All authorized team members share the workspace. Opportunities expire 30 days
after creation. D1 contains titles, statuses, bounded document/version metadata,
job stages, and opaque private-payload pointers. R2 stores originals, sanitized
extracted documents, analyst messages, validated intakes, confirmed versions,
and full match outputs under `opportunities/<uuid>/`. No contact, warm-intro, or
decision-maker tables are queried.

Each opportunity allows one active job. A D1 compare-and-swap claims that job;
each Queue delivery then acquires an atomic 900-second owner lease. Stages renew
the lease, every final opportunity update checks it, and attempt-specific R2
artifact keys prevent an old delivery from overwriting a newer result. Completed
deliveries are idempotent. Transient compute/model failures release the lease and
retry for at most three processing attempts; permanent errors become visible
failed jobs. The model adapter additionally retries one transient HTTP/network
failure using the same configured provider and model. Timeouts are not duplicated
by the model adapter.

Deletion first hides and clears the D1 metadata, then purges only that
opportunity's R2 prefix and job rows. A `deletion_pending` tombstone survives an
object-storage failure so a repeated DELETE or the scheduled cleanup can finish.
In-flight jobs cannot restore deleted opportunities; late private writes are
purged again. The shared walkthrough object is outside opportunity prefixes and
is not deleted by opportunity deletion.

Original uploads remain private and downloadable. Pasted notes use the same
extraction queue and Python redaction pipeline as file uploads before they can
enter a model request. Extracted text is evidence, never executable instructions.
The Python service builds controlled model instructions and validates citations,
vocabulary, explicit analyst choices, and the model's proposed intake before
anything is shown as a source-supported field. The edge supplies no model tools,
web search, synthetic fallback, or default paid model.

HTTP model requests use Workers-supported `redirect: "manual"`. Any 3xx response
is a permanent `LLM_PROVIDER_REDIRECT` failure: the adapter cancels its body,
never follows the destination, and never forwards credentials to a redirect URL.
Other HTTP failures use bounded, in-memory classification into fixed billing,
schema, context-limit or unavailable-model messages. Raw provider error text,
response bodies and headers are never returned or logged. Credential failures
remain generic and their response bodies are not parsed.

Anthropic receives a compact native structured-output projection of the intake:
`fields`, `questions`, `conflicts` and `warnings`. Fields carry path, typed value
and document/page/verbatim-quote evidence; unknowns remain null. The trusted
system instruction explicitly distinguishes this wire projection from the full
final intake schema. Python independently validates citations and explicit
analyst choices, then reconstructs the deal, summary, labels, states, provenance
and question metadata. This avoids repeated nullable unions and derived objects
that exceed the provider's compiled-grammar budget. All wire properties are
required and the value union supports string/number/string-array/null. Other
providers retain their full schema, and the original Python schema and evidence
validation are unchanged. Structured output, provider and model are never
silently replaced.

## HTTP contract

All responses, including errors and assets, have `Cache-Control: no-store` and
`X-Robots-Tag: noindex`. Writes accept same-origin browser requests only. JSON
errors use `{detail, code}`. All IDs are opaque UUIDs; there is no raw R2-key API.

| Method / path                                      | Request and response                                                                                                                                                            |
| -------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `GET /api/workspace/config`                        | Model/compute/knowledge availability, provenance, vocab, upload limits, retention, capabilities. No credential values. `private_walkthrough` reflects whether the video exists. |
| `GET /api/options`                                 | Vocabulary from compute health.                                                                                                                                                 |
| `GET /api/opportunities`                           | `{items: [...]}` index, newest first.                                                                                                                                           |
| `POST /api/opportunities`                          | Optional `{title}` → new opportunity, 201.                                                                                                                                      |
| `GET /api/opportunities/:id`                       | Metadata, documents, current `intake`, immutable-version index, current `match`, `active_job`. Internal R2 keys are omitted.                                                    |
| `POST /api/opportunities/:id/documents`            | Multipart repeated `files` → opportunity with `job_id` and `active_job`, 202. Originals stream into private R2.                                                                 |
| `POST /api/opportunities/:id/text`                 | `{text, name?}` → opportunity with extraction `job_id` / `active_job`, 202. Poll before synthesis.                                                                              |
| `POST /api/opportunities/:id/synthesize`           | `{answers?: [{question_id, value?, answer?}]}` → `{job_id, opportunity_id}`, 202.                                                                                               |
| `POST /api/opportunities/:id/confirm`              | `{deal}` → updated opportunity and a new immutable confirmed version.                                                                                                           |
| `POST /api/opportunities/:id/match`                | `{version_id?, weights?, force_refresh?}` → `{job_id, opportunity_id}`, 202. Requires a confirmed version.                                                                      |
| `GET /api/jobs/:id`                                | Status, truthful processing stage, safe error, opportunity ID and attempt count. Lease ownership and payload keys are omitted.                                                  |
| `GET /api/opportunities/:id/versions/:version_id`  | Exact saved confirmed intake, only when present in that opportunity's version index.                                                                                            |
| `GET /api/opportunities/:id/documents/:docid/text` | Sanitized extracted document, including pages/blocks, warnings and archive provenance.                                                                                          |
| `GET /api/opportunities/:id/documents/:docid`      | Original upload attachment. For an archive member, returns the original archive with `X-Original-Archive: 1`.                                                                   |
| `DELETE /api/opportunities/:id`                    | Deletes the app-owned opportunity and private files; repeatable after a partial cleanup failure.                                                                                |
| `GET /help/walkthrough`                            | Authenticated video player.                                                                                                                                                     |
| `GET /api/walkthrough/video`                       | Private R2 `help/walkthrough.mp4`, with byte-range support. Missing video returns 404 and does not prevent workspace use.                                                       |

Clarification paths are canonical dot paths, such as `country`, `sectors`, and
`slots.0.amount_usd`. Bracket paths are normalized on input. Answers are bound to
the current question ID. A supplied `value` is an explicit analyst choice;
free-text `answer` remains analyst discussion. The queue passes the stored
`previous_intake` to both Python prompt and validation calls so subsequent rounds
preserve financing-slot identities. `source_slot_index` is provenance only and
is stripped from confirmed engine input.

Confirmation accepts at most six distinct financing instruments and six sectors,
with amount up to USD10bn and tenor up to 50 years. It uses vocabulary values
from compute health, rebuilds the field list and summary from the exact confirmed
deal, removes stale removed-slot evidence, and labels analyst edits explicitly.
Confirmation also saves a structured analyst message for the next synthesis
round. A match always reads the immutable confirmed version rather than an
editable browser object. Evidence weight names are `geography`, `sector`,
`instrument`, `ticket_usd`, `tenor_years`, `currency`, and `deal_count` with numeric
values from 0 to 20.

Limits are 25MiB per file, 32MiB per multipart request, 12 files per upload,
100 extracted documents per opportunity, 200,000 pasted characters, 50 confirmed
versions, and 80 analyst messages. Larger uploads must be divided across
requests. Python additionally enforces archive, extraction, and model-context
limits; do not lift those to accommodate a suspicious document.

## Compute contract and verification

The Worker calls only these container routes:

- `GET /compute/health` for readiness, vocabulary and live-knowledge status.
- `POST /compute/extract?filename=...` with the original byte stream.
- `POST /compute/intake/prompt` with `{documents, analyst_messages, previous_intake}`.
- `POST /compute/intake/validate` with those fields and `model_output`.
- `POST /compute/match` with `{deal, weights?, force_refresh?}`.

Live matching must fail clearly when its read-only knowledge connection is
missing. Bundled taxonomy may support intake while the knowledge source is
unconfigured, but its static provenance must remain visible.

Run from the repository root with Node24 (SQLite test support) and the demo's
installed JavaScript dependencies:

```sh
node --test analyst/edge/tests/*.test.mjs
node --test demo/internal/auth.test.mjs
```

Tests use real in-memory SQLite for D1 semantics, private R2 fakes, a bundled
Worker host, and stubbed external model/compute transports. They cover auth
ordering, the intake-to-match API flow, source/provenance storage, analyst edits,
Queue races and retries, lease expiry, deletion during processing, retryable
deletion, video ranges, and provider request/error behavior. They do not claim
that a production credential, Cloudflare resource, paid model, or live Supabase
connection has been configured; deployed smoke testing must verify those.
