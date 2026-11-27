import { test } from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
import { makeEnv } from "./fakes.mjs";
import { Store, prefix } from "../store.mjs";
import { processJob } from "../jobs.mjs";

const require = createRequire(
  new URL("../../../demo/package.json", import.meta.url),
);
const { build } = require("esbuild");
const output = await build({
  entryPoints: [new URL("../worker.mjs", import.meta.url).pathname],
  bundle: true,
  write: false,
  platform: "node",
  format: "esm",
  target: "node24",
  plugins: [
    {
      name: "worker-test-host",
      setup(build) {
        build.onResolve({ filter: /^cloudflare:workers$/ }, () => ({
          path: "workers",
          namespace: "test-host",
        }));
        build.onLoad({ filter: /.*/, namespace: "test-host" }, () => ({
          contents:
            "export class DurableObject {constructor(ctx,env){this.ctx=ctx;this.env=env;}}",
          loader: "js",
        }));
        build.onResolve({ filter: /^\.\/assets\.mjs$/ }, () => ({
          path: "assets",
          namespace: "test-assets",
        }));
        build.onLoad({ filter: /.*/, namespace: "test-assets" }, () => ({
          contents: "export default {}",
          loader: "js",
        }));
      },
    },
  ],
});
const edge = await import(
  "data:text/javascript;base64," +
    Buffer.from(output.outputFiles[0].text).toString("base64")
);
const handler = edge.createHandler({
  authorizeRequest: async () => true,
  assetMap: { "/": ["Private app", "text/html"] },
});
const vocab = {
  geography: [{ value: "geo:vietnam" }],
  sector: [{ value: "sector:solar" }],
  instrument: [{ value: "instr:senior_debt" }, { value: "instr:equity" }],
  currency: [{ value: "ccy:usd" }],
};
const deal = {
  name: "Solar opportunity",
  country: "geo:vietnam",
  sectors: ["sector:solar"],
  slots: [
    {
      instrument: "instr:senior_debt",
      amount_usd: 5000000,
      currency: "ccy:usd",
    },
  ],
};
function request(
  path,
  body,
  method = body === undefined ? "GET" : "POST",
  headers = {},
) {
  return new Request("https://analyst.example" + path, {
    method,
    headers: {
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
      ...headers,
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
}
function configure(env) {
  env.LLM_PROVIDER = "anthropic";
  env.LLM_MODEL = "configured-model";
  env.ANTHROPIC_API_KEY = "secret-not-for-browser";
  env.INTERNAL = {
    getByName() {
      return {
        async fetch(r) {
          assert.equal(new URL(r.url).pathname, "/compute/health");
          return Response.json({
            ready: true,
            knowledge_configured: true,
            vocab,
            taxonomy_source: "live",
            knowledge: { source: "supabase" },
          });
        },
      };
    },
  };
  return env;
}

test("default handler fails closed before touching assets, storage, objects or compute", async () => {
  let reads = 0;
  const env = new Proxy(
    {},
    {
      get() {
        reads++;
        return undefined;
      },
    },
  );
  for (const path of [
    "/",
    "/api/opportunities",
    "/api/workspace/config",
    "/api/walkthrough/video",
    "/help/walkthrough",
  ]) {
    const response = await edge.default.fetch(request(path), env);
    assert.equal(response.status, 401);
    assert.equal(response.headers.get("Cache-Control"), "no-store");
  }
  // Auth configuration is the only environment data consulted.
  assert.equal(reads, 5);
});

test("authenticated assets and all error responses are private, cross-origin writes rejected", async () => {
  const env = makeEnv();
  const app = await handler(request("/"), env);
  assert.equal(await app.text(), "Private app");
  assert.equal(app.headers.get("X-Robots-Tag"), "noindex");
  const rejected = await handler(
    request("/api/opportunities", {}, "POST", {
      Origin: "https://evil.example",
    }),
    env,
  );
  assert.equal(rejected.status, 403);
  assert.equal((await new Store(env).list()).length, 0);
  assert.equal(rejected.headers.get("Cache-Control"), "no-store");
  const unknown = await handler(request("/unknown"), env);
  assert.equal(unknown.status, 404);
  assert.equal(unknown.headers.get("Cache-Control"), "no-store");
});

test("unconfigured model and compute expose truthful capabilities without credentials", async () => {
  const response = await handler(request("/api/workspace/config"), makeEnv()),
    body = await response.json();
  assert.equal(body.llm_configured, false);
  assert.equal(body.knowledge_configured, false);
  assert.equal(body.compute_ready, false);
  assert.ok(body.compute_error);
  assert.ok(!JSON.stringify(body).includes("secret-not-for-browser"));
});

test("paste, synthesis, analyst confirmation, immutable version and match form a persistent flow", async () => {
  const env = configure(makeEnv()),
    store = new Store(env);
  let response = await handler(
      request("/api/opportunities", { title: "Private room" }),
      env,
    ),
    state = await response.json();
  assert.equal(response.status, 201);
  response = await handler(
    request(`/api/opportunities/${state.id}/text`, {
      text: "RequestUSD5m senior debt. email analyst@example.com",
    }),
    env,
  );
  state = await response.json();
  assert.equal(response.status, 202);
  assert.equal(state.documents.length, 0);
  assert.ok(state.active_job);
  await processJob(env, state.active_job, {
    store,
    compute: async (_env, path) => {
      assert.ok(path.startsWith("/compute/extract?filename="));
      return {
        documents: [
          {
            id: "source",
            name: "Notes.txt",
            kind: "text",
            text: "RequestUSD5m senior debt. [redacted]",
            pages: [
              { number: 1, text: "RequestUSD5m senior debt. [redacted]" },
            ],
            warnings: [],
          },
        ],
      };
    },
  });
  const extracted = (await store.get(state.id)).documents[0];
  assert.ok(
    (
      await store.getJson(
        prefix(state.id) + "documents/" + extracted.id + ".json",
      )
    ).text.includes("[redacted]"),
  );
  response = await handler(
    request(`/api/opportunities/${state.id}/synthesize`, {}),
    env,
  );
  const synthesis = await response.json();
  assert.equal(response.status, 202);
  const priorDeal = {
    ...deal,
    name: "Old name",
    slots: [...deal.slots, { instrument: "instr:equity", amount_usd: 1e6 }],
  };
  await processJob(env, synthesis.job_id, {
    store,
    compute: async (_env, path) =>
      path.endsWith("/prompt")
        ? {
            messages: [
              { role: "system", content: "Controlled" },
              { role: "user", content: "Source" },
            ],
            schema: { type: "object" },
          }
        : {
            summary: "Validated",
            deal: priorDeal,
            questions: [],
            fields: [
              {
                path: "name",
                value: "Old name",
                state: "document_supported",
                evidence: [{ quote: "Old name" }],
              },
              {
                path: "country",
                value: "geo:vietnam",
                state: "document_supported",
                evidence: [{ quote: "Vietnam" }],
              },
              {
                path: "slots.1.instrument",
                value: "instr:equity",
                state: "document_supported",
                evidence: [{ quote: "equity" }],
              },
            ],
            conflicts: [{ path: "name", description: "Two source titles" }],
          },
    llm: async () => ({}),
  });
  response = await handler(
    request(`/api/opportunities/${state.id}/confirm`, { deal }),
    env,
  );
  state = await response.json();
  assert.equal(response.status, 200);
  assert.equal(state.versions.length, 1);
  assert.equal(state.versions[0].key, undefined);
  assert.equal(state.intake_key, undefined);
  assert.equal(
    state.intake.fields.find((f) => f.path === "name").state,
    "analyst_confirmed",
  );
  assert.deepEqual(
    state.intake.fields.find((f) => f.path === "name").evidence,
    [],
  );
  assert.deepEqual(
    state.intake.fields.find((f) => f.path === "country").evidence,
    [{ quote: "Vietnam" }],
  );
  assert.ok(!state.intake.fields.some((f) => f.path.startsWith("slots.1.")));
  assert.equal(state.intake.conflicts.length, 0);
  response = await handler(
    request(`/api/opportunities/${state.id}/versions/${state.versions[0].id}`),
    env,
  );
  assert.deepEqual((await response.json()).deal, deal);
  response = await handler(
    request(`/api/opportunities/${state.id}/versions/${crypto.randomUUID()}`),
    env,
  );
  assert.equal(response.status, 404);
  response = await handler(
    request(`/api/opportunities/${state.id}/match`, {}),
    env,
  );
  const matching = await response.json();
  assert.equal(response.status, 202);
  await processJob(env, matching.job_id, {
    store,
    compute: async (_env, path, { body }) => {
      assert.equal(path, "/compute/match");
      assert.deepEqual(body.deal, deal);
      return {
        slots: [{ ranked: [{ name: "Provider", status: "supported" }] }],
        knowledge: { source: "supabase", hash: "live" },
      };
    },
  });
  response = await handler(request(`/api/jobs/${matching.job_id}`), env);
  const job = await response.json();
  assert.equal(job.status, "complete");
  assert.equal(job.payload_key, undefined);
  assert.equal(job.lease_owner, undefined);
  response = await handler(request(`/api/opportunities/${state.id}`), env);
  state = await response.json();
  assert.equal(state.match.knowledge.hash, "live");
  response = await handler(
    request(`/api/opportunities/${state.id}`, undefined, "DELETE"),
    env,
  );
  assert.equal(response.status, 200);
  assert.equal(
    [...env.ANALYST_FILES.values.keys()].filter((k) =>
      k.startsWith(prefix(state.id)),
    ).length,
    0,
  );
});

test("original archive download is explicit and extracted text is a separate private route", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    docId = crypto.randomUUID(),
    uploadId = crypto.randomUUID();
  await env.ANALYST_FILES.put(
    prefix(op.id) + "uploads/" + uploadId,
    "private ZIP bytes",
  );
  await store.putJson(prefix(op.id) + "documents/" + docId + ".json", {
    text: "Extracted PDF passage",
  });
  await store.update(op.id, (s) => ({
    ...s,
    documents: [
      {
        id: docId,
        name: "memo.pdf",
        archive_member: "folder/memo.pdf",
        original_upload_id: uploadId,
        original_upload_name: "room.zip",
      },
    ],
  }));
  const original = await handler(
    request(`/api/opportunities/${op.id}/documents/${docId}`),
    env,
  );
  assert.equal(original.headers.get("X-Original-Archive"), "1");
  assert.match(original.headers.get("Content-Disposition"), /room.zip/);
  assert.equal(await original.text(), "private ZIP bytes");
  const extracted = await handler(
    request(`/api/opportunities/${op.id}/documents/${docId}/text`),
    env,
  );
  assert.equal((await extracted.json()).text, "Extracted PDF passage");
});

test("walkthrough supports private byte ranges and absence does not prevent app", async () => {
  const env = makeEnv();
  assert.equal((await handler(request("/help/walkthrough"), env)).status, 200);
  assert.equal(
    (await handler(request("/api/walkthrough/video"), env)).status,
    404,
  );
  await env.ANALYST_FILES.put("help/walkthrough.mp4", "0123456789");
  const response = await handler(
    request("/api/walkthrough/video", undefined, "GET", { Range: "bytes=2-5" }),
    env,
  );
  assert.equal(response.status, 206);
  assert.equal(response.headers.get("Content-Range"), "bytes 2-5/10");
  assert.equal(await response.text(), "2345");
  assert.equal(response.headers.get("Cache-Control"), "no-store");
});

test("container compute bridge injects its server token and drops browser identity headers", async () => {
  const received = [];
  const container = {
    running: true,
    async setInactivityTimeout() {},
    monitor() {
      return new Promise(() => {});
    },
    getTcpPort() {
      return {
        async fetch(r, options) {
          const request = typeof r === "string" ? new Request(r, options) : r;
          received.push(request);
          return Response.json({ ready: true });
        },
      };
    },
  };
  const ctx = {
    container,
    blockConcurrencyWhile(run) {
      return run();
    },
    waitUntil() {},
  };
  const bridge = new edge.InternalContainer(ctx, {
    COMPUTE_SHARED_TOKEN: "service-secret",
  });
  const response = await bridge.fetch(
    new Request("https://private/compute/health", {
      headers: {
        "Cf-Access-Jwt-Assertion": "browser-jwt",
        "X-Compute-Token": "forged",
      },
    }),
  );
  assert.equal(response.status, 200);
  assert.equal(received.length, 2);
  for (const r of received)
    assert.equal(r.headers.get("X-Compute-Token"), "service-secret");
  assert.equal(received[1].headers.get("Cf-Access-Jwt-Assertion"), null);
  assert.equal((await bridge.fetch(request("/api/opportunities"))).status, 404);
});

test("stream and declared body limits reject oversized requests before processing", async () => {
  await assert.rejects(
    () =>
      edge.boundedBytes(
        new Request("https://analyst.example/", {
          method: "POST",
          headers: { "Content-Length": "11" },
          body: "x",
        }),
        10,
      ),
    (e) => e.status === 413,
  );
  const stream = new ReadableStream({
    start(controller) {
      controller.enqueue(new Uint8Array(6));
      controller.enqueue(new Uint8Array(6));
      controller.close();
    },
  });
  await assert.rejects(
    () =>
      edge.boundedBytes(
        new Request("https://analyst.example/", {
          method: "POST",
          body: stream,
          duplex: "half",
        }),
        10,
      ),
    (e) => e.status === 413,
  );
  const env = makeEnv(),
    response = await handler(
      new Request("https://analyst.example/api/opportunities", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: "{broken",
      }),
      env,
    );
  assert.equal(response.status, 400);
  assert.equal((await new Store(env).list()).length, 0);
});

test("required compute authentication cannot start a container without its service secret", async () => {
  let starts = 0;
  const ctx = {
    container: {
      running: false,
      async start() {
        starts++;
      },
    },
    waitUntil() {},
    blockConcurrencyWhile() {},
  };
  const bridge = new edge.InternalContainer(ctx, {
    ANALYST_REQUIRE_COMPUTE_AUTH: "1",
  });
  await assert.rejects(
    () => bridge.ready(),
    /authentication is not configured/,
  );
  assert.equal(starts, 0);
});

test("container maps the database alias to the canonical server-only environment with canonical precedence", async () => {
  for (const [credentials, expected] of [
    [
      {
        SUPABASE_DB_URL:
          "postgresql://readonly:alias-example@db.invalid/postgres",
      },
      "postgresql://readonly:alias-example@db.invalid/postgres",
    ],
    [
      {
        SUPABASE_READONLY_DB_URL:
          "postgresql://readonly:canonical-example@db.invalid/postgres",
      },
      "postgresql://readonly:canonical-example@db.invalid/postgres",
    ],
    [
      {
        SUPABASE_READONLY_DB_URL:
          "postgresql://readonly:canonical-example@db.invalid/postgres",
        SUPABASE_DB_URL:
          "postgresql://readonly:alias-example@db.invalid/postgres",
      },
      "postgresql://readonly:canonical-example@db.invalid/postgres",
    ],
  ]) {
    let started;
    const container = {
      running: false,
      images: { base: "test-image" },
      async start(options) {
        started = options;
        this.running = true;
      },
      async setInactivityTimeout() {},
      monitor() {
        return new Promise(() => {});
      },
      getTcpPort() {
        return {
          async fetch() {
            return Response.json({ ready: true });
          },
        };
      },
    };
    const ctx = {
      container,
      waitUntil() {},
      blockConcurrencyWhile(run) {
        return run();
      },
    };
    const bridge = new edge.InternalContainer(ctx, {
      ...credentials,
      COMPUTE_SHARED_TOKEN: "service-example",
      ANALYST_REQUIRE_COMPUTE_AUTH: "1",
      LOCAL_SCRATCH_DB_URL: "postgresql://scratch/local_analyst_scratch",
      CLAUDE_API_KEY: "model-alias-example",
      ANTHROPIC_API_KEY: "model-canonical-example",
      OTHER_SETTING: "not-container-config",
    });
    await bridge.ready();
    assert.equal(started.env.SUPABASE_READONLY_DB_URL, expected);
    assert.equal(started.env.SUPABASE_DB_URL, undefined);
    assert.equal(started.env.CLAUDE_API_KEY, undefined);
    assert.equal(started.env.ANTHROPIC_API_KEY, undefined);
    assert.equal(started.env.OTHER_SETTING, undefined);
    assert.equal(started.env.COMPUTE_SHARED_TOKEN, "service-example");
    assert.equal(started.env.ANALYST_REQUIRE_COMPUTE_AUTH, "1");
    assert.equal(
      started.env.LOCAL_SCRATCH_DB_URL,
      "postgresql://scratch/local_analyst_scratch",
    );
  }
});

test("full walkthrough requests remain HTTP200 even when native R2 includes full-object range metadata", async () => {
  const env = makeEnv();
  await env.ANALYST_FILES.put("help/walkthrough.mp4", "0123456789");
  const originalGet = env.ANALYST_FILES.get.bind(env.ANALYST_FILES);
  const optionsSeen = [];
  env.ANALYST_FILES.get = async (key, options) => {
    optionsSeen.push(options);
    const object = await originalGet(key, options);
    if (object && !options?.range)
      object.range = { offset: 0, length: object.size };
    return object;
  };
  const full = await handler(request("/api/walkthrough/video"), env);
  assert.equal(full.status, 200);
  assert.equal(full.headers.get("Content-Length"), "10");
  assert.equal(full.headers.get("Content-Range"), null);
  assert.equal(await full.text(), "0123456789");
  assert.equal(optionsSeen[0], undefined);
  const partial = await handler(
    request("/api/walkthrough/video", undefined, "GET", { Range: "bytes=2-5" }),
    env,
  );
  assert.equal(partial.status, 206);
  assert.equal(partial.headers.get("Content-Range"), "bytes 2-5/10");
  assert.equal(partial.headers.get("Content-Length"), "4");
  assert.equal(await partial.text(), "2345");
  assert.equal(optionsSeen[1].range.get("Range"), "bytes=2-5");
});

test("human review assets, sources and exports stay behind authorization", async () => {
  const gate = edge.createHandler({authorizeRequest: async () => false, assetMap: {'/review': ['Private audit', 'text/html']}});
  const env = {ANALYST_FILES: {get() { throw Error('Must not read review storage before authorization'); }}};
  for (const path of ['/review', '/static/review.js', '/static/review.css', '/api/review', '/api/review/export', '/api/review/results', '/api/review/archives/v1/export', '/api/review/archives/v2/export']) {
    const result = await gate(request(path), env);
    assert.equal(result.status, 401);
    assert.equal(result.headers.get('Cache-Control'), 'no-store');
  }
});

test("cross-origin human review mutations fail before private storage is read", async () => {
  const env = {ANALYST_FILES: {get() { throw Error('Must not read review storage after rejected origin'); }}};
  for (const [path, method] of [['/api/review', 'PUT'], ['/api/review/finalize', 'POST']]) {
    const result = await handler(request(path, {revision: 0, ratings: {}}, method, {Origin: 'https://untrusted.example'}), env);
    assert.equal(result.status, 403);
  }
});
