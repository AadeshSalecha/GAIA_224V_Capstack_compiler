# CS224V public demo

Public submission demo: https://gaia-224v.pages.dev/

Internal workspace: https://gaia-capital-stack.pages.dev/

The original public workers.dev demo URL still works. `/internal` on the public Pages host redirects to the authenticated workspace. See [Pages and internal deployment](pages/README.md) for routing, authentication and private-image details.

Suggested submission text: **Interactive demo — configure a climate-finance deal, explore ranked capital providers, and inspect the published evidence and assumptions behind each match.**

This branch starts at `e45a696` on `claude/trusting-hamilton-n8rqf1`, the latest course-report branch when deployed. `main` is older; the extended GAIA database remains on its separate branch. The evaluated pipeline, course results and report text are unchanged.

## What runs

Cloudflare Pages forwards through a service binding to a Worker, which serves the public page and proxies the bounded matching API to one named, on-demand Cloudflare Container. The container runs the existing Python SQL/Z3 pipeline plus a local Postgres16 database. Postgres listens only on loopback; it is not publicly exposed. The `basic` container has 0.25 vCPU/1GiB memory and stops after two minutes of inactivity. Cloudflare usage is billable under the account's existing plan. No paid AI service is called.

The image includes a database initialized at build time with **36 institutions and 246 clauses** extracted from published mandate sources. The Docker context is an allowlist: pipeline code, schema, demo app, public seed and UI only. No private repository folders, original database dump, contacts, interviews, deal histories or grading tasks are included. IDs are remapped to `DEMO-...`; descriptions and private registry notes are excluded. No human validations are imported or invented.

This is a limited demonstration subset, not the evaluated full database. All input scenarios are illustrative. The page exposes structured country, asset type, financing slots, amount and tenor; missing values remain unresolved. Free-text AI intake is intentionally omitted. Original matching and template explanations run live. Each match uses `commit=False`, so visitor inputs and run rows are rolled back. The validation API is absent. Browser assets load immediately at the edge, and the page retries while the container wakes up. Initial visits can take longer than warm visits.

## Local run

From the repository root:

```sh
docker build -f demo/Dockerfile -t gaia-224v-demo .
docker run --rm -p 127.0.0.1:8080:8080 gaia-224v-demo
```

Open http://127.0.0.1:8080. In an environment with an HTTPS inspection CA, pass it as a build-only secret (never copied into the image):

```sh
docker build --secret id=proxy_ca,src=/etc/ssl/certs/ca-certificates.crt -f demo/Dockerfile -t gaia-224v-demo .
```

The fixed Postgres password is only for this isolated, loopback-only disposable demo database; it is not an external service credential. The database resets to the public seed when a new container filesystem starts. No persistent volume is required.

## Build and deploy

```sh
cd demo
npm ci
npm run build
```

`cloudflare.config.ts` records the current resource configuration. `worker-metadata.json` pins the exact deployed image digest. `deploy.mjs` uses the Cloudflare REST API's current image-map format and image-preparation endpoint; deployment here used the connected Cloudflare app, with no API token committed or written into this repository.

To redeploy with a token configured in the environment:

```sh
node demo/deploy.mjs
```

Run this from the repository root with `CLOUDFLARE_API_TOKEN` already configured. The token needs Workers Scripts and Containers write access for the recorded account. The script prepares the pinned image, uploads the Worker and UI modules, verifies namespace ownership, creates the intended container application only if missing, and enables its workers.dev URL. It never changes other applications.

For a container change, build and push a new private image to the account's Cloudflare registry, then pass the digest-pinned reference:

```sh
node demo/deploy.mjs registry.cloudflare.com/ACCOUNT/gaia-224v-demo@sha256:DIGEST
```

Update `worker-metadata.json`, `cloudflare.config.ts` and the named instance revision in `worker.mjs` when adopting a new image. The new revision starts a fresh container; the prior instance stops after its inactivity timeout. `export_public_seed.py` is an explicit regeneration step against the evaluated local database, not part of the deploy path; review regenerated public-source content before publishing it. Never substitute the full dump or export private tables into this image.

## Verification

- Existing solver suite: 13 passed.
- `python3 demo/smoke_test.py URL`: live matching, unresolved-evidence behavior, input validation, disabled validation endpoint.
- Browser QA: three illustrative deals, source quotes and links, slot tabs, desktop and 390px mobile layout; no JavaScript errors.
- Matches leave `run.deal` empty, verified directly in the local container.
- `npm run build` succeeds. Worker logs and traces are enabled; request bodies are not explicitly logged. Cloudflare access/trace metadata may be retained under the account's logging settings.

The public API applies a request-size limit, bounded slot counts and numeric values, same-origin browser POST checks, a per-IP matching rate limit, and single-match concurrency per container. Container outbound Internet access is disabled. Sources open directly in the visitor's browser.
