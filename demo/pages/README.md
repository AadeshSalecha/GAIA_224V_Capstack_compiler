# Pages routes and the internal workspace

| Audience | URL | Backend | Data |
|---|---|---|---|
| CS224V public | https://gaia-224v.pages.dev/ | `gaia-224v-demo` |36 institutions,246 published mandate clauses |
| Internal | https://gaia-capital-stack.pages.dev/ | `gaia-capital-stack-internal` | Full evaluated snapshot:4,668 provider records,31,410 clause rows; prior matching requests/results omitted |

`https://gaia-224v.pages.dev/internal` redirects to the internal site. Pages is a service-binding front door, following the pattern in `GAIA_Portfolio_Monitor/pages/public/_worker.js`. Both production and preview Pages deployments bind only to the backend for their audience. They fail closed. The original public workers.dev address remains a public-subset compatibility URL.

## Login and isolation

The internal hostname and `*.gaia-capital-stack.pages.dev` deployment aliases are covered by Access application `632a4e85-62ed-4138-bbcf-8ec5174d155c`. It has its own audience and two new reusable allow policies:

- `@hyfin.earth`, through the account's existing Google identity provider;24-hour policy session.
- Exact owner address `aadeshsalecha@gmail.com`, through the existing email-code provider;2-hour policy session.

The IFC demo policy is not attached. No Portfolio Monitor, Warm app, identity provider, or existing policy was modified.

Pages refuses requests without the Access assertion. The internal backend independently verifies its RS256 signature, issuer, this application's audience, required claims and expiry, and allowed email. The backend gates HTML, JavaScript and API requests before starting a container or exposing data. There is no local/dev auth bypass. Signing-key caches contain public keys only. The auth pattern is adapted from `GAIA_Portfolio_Monitor/app/src/worker/auth.ts`, with an explicit owner exception for this app and no external-user redirect/grant.

Internal Worker workers.dev and preview URLs are disabled. Its namespace, container application, image and named instance are separate from the public demo. It uses a private Cloudflare registry image. The public Pages front door has no binding to the internal backend. Private responses have no-store/noindex headers; the internal UI includes Sign out. No session identity or email is displayed in matching outputs.

## Private database

The internal image is based on the public runtime but replaces its database with the evaluated dump at `data/db/gaia224v.sql.gz`. The dump is a build-only bind mount: it is not copied into a layer. The initialized private database remains in the private image. `restore.py` omits all prior `run.*` COPY data, and the bootstrap clears runtime tables. No private database files or seed records are served as static assets.

The build runs a real300-provider SQL/Z3 matching check and asserts zero saved deal rows. Runtime matches use `commit=False`; validation, writes and raw exports have no API routes. The database is available only on container loopback. This is the full evaluated snapshot, not the separate extended-GAIA branch; course results and report text are unchanged. Structured input remains in use, without a model API key.

Build from the repository root:

```sh
docker build -f demo/internal/Dockerfile -t gaia-capital-stack-internal:v3 .
```

Never reuse this private image or its metadata for the public demo. Push only to the account's private registry. When releasing another image, update its digest in `internal/worker-metadata.json` and use a new named internal instance revision in `internal/worker.mjs`.

## Reproduce deployment

Resource IDs, audiences and target bindings are in `config.json`, `../internal/worker-metadata.json` and `../deployment.json`; these are not secrets. No credentials are committed.

```sh
npm --prefix demo ci
npm --prefix demo run build:internal
npm --prefix demo run test:auth
# With CLOUDFLARE_API_TOKEN already configured:
node demo/internal/deploy.mjs
node demo/pages/deploy.mjs public
node demo/pages/deploy.mjs internal
```

The private deployment script verifies its Access audience, waits for image preparation, builds the Worker, uploads it and explicitly disables workers.dev/previews. The Pages deployment script verifies service bindings and fail-closed settings; the internal target additionally verifies hostname and alias coverage. New credentials or identity providers are not created by these scripts.

Rollback by deploying the previous Worker/image metadata and a prior Pages deployment. Do not disable Access to troubleshoot. Public and internal deployments are independent; leave the public service bound only to its public image.

## Verification and limits

- 13 existing solver tests passed.
- 18 JWT and Pages guard tests passed (valid staff/owner; missing, forged, expired, wrong-audience/issuer, and disallowed identities; unsigned assets/API requests).
-The public Pages URL passed live API checks and browser flows for all three examples, including source links and mobile layout.
-Internal root, APIs, scripts and deployment alias redirect anonymous/forged requests to Access. Browser login shows Google and email-code options, without private app assets.
-The private image build checked all4,668 provider records and31,410 clause rows, returned300 ranked results, and verified rollback.
-A successful interactive Google/email-code login has not been performed by the agent; the owner must complete their own identity challenge. No OTP was requested or email sent during testing.
