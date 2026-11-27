import { test } from "node:test";
import assert from "node:assert/strict";
import { AppError } from "../store.mjs";
import { handleReview, REVIEW_KEYS, REVIEW_STUDY_ID, REVIEW_PROTOCOL_VERSION, summarizeReview } from "../review.mjs";

// Synthetic only. No source packets, private grading files or real human scores.
class ConditionalR2 {
  values = new Map();
  reads = [];
  counter = 0;
  async put(key, body, options = {}) {
    const current = this.values.get(key);
    const condition = options.onlyIf || {};
    if ((condition.etagMatches && current?.etag !== condition.etagMatches) ||
        (condition.etagDoesNotMatch === "*" && current) ||
        (condition.etagDoesNotMatch && condition.etagDoesNotMatch !== "*" && current?.etag === condition.etagDoesNotMatch)) return null;
    const text = typeof body === "string" ? body : await new Response(body).text();
    const value = { text, etag: `etag-${++this.counter}` };
    this.values.set(key, value);
    return { key, etag: value.etag };
  }
  async get(key) {
    this.reads.push(key);
    const row = this.values.get(key);
    if (!row) return null;
    const text = row.text;
    return { size: new TextEncoder().encode(text).byteLength, etag: row.etag, json: async () => JSON.parse(text) };
  }
}
function fixture() {
  const study = { id: REVIEW_STUDY_ID, protocol_version: REVIEW_PROTOCOL_VERSION, source_hash: "synthetic-frozen-source", total: 12, unique_count: 12, repeat_count: 0 };
  const packet = { study, items: [] };
  const manifest = {
    study_id: study.id, protocol_version: study.protocol_version, source_hash: study.source_hash,
    method_labels: { method_a: "Method A", method_b: "Method B", method_c: "Method C" }, items: {},
  };
  let serial = 0;
  for (const method of Object.keys(manifest.method_labels)) {
    for (let brief = 0; brief < 4; brief++) {
      const id = `R-${String(++serial).padStart(3, "0")}`;
      packet.items.push({ id, brief_name: `Brief ${brief}`, brief: "Synthetic financing brief.", slot: `Slot ${brief}`, provider: "Synthetic Institution", rationale: "A synthetic rationale.", evidence: { quote: "A synthetic quote." } });
      manifest.items[id] = { method, brief: `brief_${brief}`, slot: `slot_${brief}`, rank: brief + 1, repeat_of: null };
    }
  }
  return { packet, manifest };
}
async function envFixture() {
  const { packet, manifest } = fixture();
  const env = { ANALYST_FILES: new ConditionalR2() };
  await env.ANALYST_FILES.put(REVIEW_KEYS.reviewer, JSON.stringify(packet));
  await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  return { env, packet, manifest };
}
const fullRating = (changes = {}) => ({ usefulness: 2, fully_supported: "yes", notes: "", evidence_opened: true, ...changes });
const allRatings = (packet) => Object.fromEntries(packet.items.map((item) => [item.id, fullRating()]));
function req(path = "/api/review", method = "GET", body) {
  if (body && ["PUT", "POST"].includes(method)) body = { study_id: REVIEW_STUDY_ID, protocol_version: REVIEW_PROTOCOL_VERSION, ...body };
  return new Request(`https://private.example${path}`, {
    method,
    headers: body === undefined ? {} : { "Content-Type": "application/json" },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
}
async function call(env, request) {
  try { return await handleReview(request, env); }
  catch (error) {
    assert.ok(error instanceof AppError, error.stack);
    return Response.json({ detail: error.message, code: error.code }, { status: error.status });
  }
}
async function save(env, ratings, revision = 0) {
  return call(env, req("/api/review", "PUT", { revision, ratings }));
}

test("review GET and backup contain no method mapping before lock", async () => {
  const { env } = await envFixture();
  const result = await call(env, req());
  assert.equal(result.status, 200);
  assert.equal(result.headers.get("Cache-Control"), "no-store");
  assert.equal(result.headers.get("X-Robots-Tag"), "noindex");
  const body = await result.json();
  assert.equal(body.items.length, 12);
  assert.equal(body.study_id, REVIEW_STUDY_ID);
  assert.equal(body.protocol_version, REVIEW_PROTOCOL_VERSION);
  assert.equal(body.revision, 0);
  assert.equal(body.locked, false);
  assert.deepEqual(body.ratings, {});
  assert.doesNotMatch(JSON.stringify(body), /method_a|method_labels|repeat_of|rank/);
  const backup = await call(env, req("/api/review/export"));
  assert.match(backup.headers.get("Content-Disposition"), /attachment/);
  const exported = await backup.json();
  assert.equal(exported.items, undefined);
  assert.equal(exported.study.id, REVIEW_STUDY_ID);
  assert.equal(exported.source_hash, "synthetic-frozen-source");
  const denied = await call(env, req("/api/review/results"));
  assert.equal(denied.status, 403);
  assert.ok(!env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
});

test("review dispatch is bounded to fixed paths and methods", async () => {
  assert.equal(await handleReview(req("/api/opportunities"), {}), null);
  assert.equal((await call({}, req("/api/review/manifest.json"))).status, 404);
  const denied = await call({}, req("/api/review", "DELETE"));
  assert.equal(denied.status, 405);
  assert.equal(denied.headers.get("Allow"), "GET, PUT");
});

test("missing or invalid frozen storage fails visibly", async () => {
  assert.equal((await call({}, req())).status, 503);
  assert.equal((await call({ ANALYST_FILES: new ConditionalR2() }, req())).status, 503);
  const { env, packet } = await envFixture();
  packet.items[1].id = packet.items[0].id;
  await env.ANALYST_FILES.put(REVIEW_KEYS.reviewer, JSON.stringify(packet));
  assert.equal((await call(env, req())).status, 503);
});

test("partial null sentinel ratings autosave and survive reload", async () => {
  const { env, packet } = await envFixture();
  const id = packet.items[0].id;
  const partial = { usefulness: 0, fully_supported: null, notes: "Draft", evidence_opened: false };
  const saved = await save(env, { [id]: partial });
  assert.equal(saved.status, 200);
  assert.equal((await saved.json()).revision, 1);
  const body = await (await call(env, req())).json();
  assert.deepEqual(body.ratings[id], partial);
  assert.equal(body.items.length, 12);
  assert.equal(body.locked, false);
  const persisted = await (await env.ANALYST_FILES.get(REVIEW_KEYS.state)).json();
  assert.equal(persisted.study_id, packet.study.id);
  assert.equal(persisted.protocol_version, REVIEW_PROTOCOL_VERSION);
  assert.equal(persisted.source_hash, packet.study.source_hash);
});

test("rubric rejects unknown IDs, unknown fields, out-of-range and inconsistent ratings", async () => {
  const { env, packet } = await envFixture();
  const id = packet.items[0].id;
  const invalid = [
    { unknown: fullRating() },
    { [id]: { ...fullRating(), method: "guess" } },
    { [id]: fullRating({ usefulness: -1 }) },
    { [id]: fullRating({ usefulness: 4 }) },
    { [id]: fullRating({ usefulness: "3" }) },
    { [id]: fullRating({ usefulness: 1.5 }) },
    { [id]: fullRating({ fully_supported: "maybe" }) },
    { [id]: fullRating({ contradiction: "no" }) },
    { [id]: fullRating({ uncertainty: "clear" }) },
    { [id]: fullRating({ notes: "a".repeat(3001) }) },
    { [id]: fullRating({ notes: 2 }) },
    { [id]: fullRating({ evidence_opened: "true" }) },
  ];
  for (const ratings of invalid) assert.equal((await save(env, ratings)).status, 400);
  assert.equal((await save(env, [], 0)).status, 400);
  assert.equal((await call(env, req("/api/review", "PUT", { revision: 0, ratings: {}, surprise: true }))).status, 400);
  assert.equal((await save(env, {}, -1)).status, 400);
  assert.equal((await call(env, req())).status, 200);
  assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false);
});

test("evidence checks require usefulness first and an opened evidence packet", async () => {
  const { env, packet } = await envFixture();
  const id = packet.items[0].id;
  assert.equal((await save(env, { [id]: fullRating({ usefulness: null }) })).status, 400);
  assert.equal((await save(env, { [id]: fullRating({ evidence_opened: false }) })).status, 400);
  assert.equal((await save(env, { [id]: fullRating({ fully_supported: "not_assessable" }) })).status, 200);
});

test("request parsing bounds declared and streamed payloads and requires JSON", async () => {
  const { env } = await envFixture();
  const huge = new Request("https://private.example/api/review", { method: "PUT", headers: { "Content-Type": "application/json", "Content-Length": "500001" }, body: "{}" });
  assert.equal((await call(env, huge)).status, 413);
  const streamed = new Request("https://private.example/api/review", { method: "PUT", headers: { "Content-Type": "application/json" }, body: " ".repeat(500001) });
  assert.equal((await call(env, streamed)).status, 413);
  const wrong = new Request("https://private.example/api/review", { method: "PUT", body: "{}" });
  assert.equal((await call(env, wrong)).status, 415);
  const broken = new Request("https://private.example/api/review", { method: "PUT", headers: { "Content-Type": "application/json" }, body: "{" });
  assert.equal((await call(env, broken)).status, 400);
});

test("stale revisions and changed snapshots cannot overwrite saved ratings", async () => {
  const { env, packet } = await envFixture();
  const ratings = { [packet.items[0].id]: fullRating() };
  assert.equal((await save(env, ratings)).status, 200);
  assert.equal((await save(env, {})).status, 409);
  const unchanged = await (await call(env, req())).json();
  assert.deepEqual(unchanged.ratings, ratings);
  packet.study.source_hash = "different-source";
  await env.ANALYST_FILES.put(REVIEW_KEYS.reviewer, JSON.stringify(packet));
  const mismatched = await call(env, req());
  assert.equal(mismatched.status, 409);
  assert.equal((await mismatched.json()).code, "review_snapshot_changed");
  assert.equal((await save(env, {}, 1)).status, 409);
});

test("v1 tabs and missing protocol bindings cannot modify v2 or archived v1 objects", async () => {
  const { env, packet } = await envFixture();
  const archived = {
    "human-review/v1/reviewer.json": '{"synthetic":"old packet"}',
    "human-review/v1/manifest.json": '{"synthetic":"old mapping"}',
    "human-review/v1/protocol.json": '{"synthetic":"old protocol"}',
    "human-review/v1/state.json": '{"synthetic":"old saved ratings","revision":6}',
  };
  for (const [key, body] of Object.entries(archived)) await env.ANALYST_FILES.put(key, body);
  const before = structuredClone([...env.ANALYST_FILES.values.entries()]);
  const ratings = { [packet.items[0].id]: fullRating() };
  const bindings = [
    { study_id: undefined, protocol_version: undefined },
    { study_id: "human-rationale-224v-v1", protocol_version: "1.0" },
    { study_id: REVIEW_STUDY_ID, protocol_version: "1.0" },
    { study_id: "human-rationale-224v-v1", protocol_version: REVIEW_PROTOCOL_VERSION },
    { study_id: REVIEW_STUDY_ID, protocol_version: undefined },
  ];
  for (const binding of bindings) {
    const put = await call(env, req("/api/review", "PUT", { ...binding, revision: 0, ratings }));
    assert.equal(put.status, 409);
    assert.equal((await put.json()).code, "review_protocol_changed");
    const finalize = await call(env, req("/api/review/finalize", "POST", { ...binding, revision: 0 }));
    assert.equal(finalize.status, 409);
    assert.equal((await finalize.json()).code, "review_protocol_changed");
  }
  assert.deepEqual([...env.ANALYST_FILES.values.entries()], before);
  assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false);
  assert.ok(env.ANALYST_FILES.reads.every((key) => key.startsWith("human-review/v2/")));
  assert.equal((await save(env, ratings)).status, 200);
  for (const [key, body] of Object.entries(archived)) assert.equal(env.ANALYST_FILES.values.get(key).text, body);
});

test("stored state requires v2 identity and explicit protocol without destructive recovery", async () => {
  const { env, packet } = await envFixture();
  for (const binding of [
    { study_id: "human-rationale-224v-v1", protocol_version: "1.0" },
    { study_id: REVIEW_STUDY_ID },
    { study_id: REVIEW_STUDY_ID, protocol_version: "1.0" },
  ]) {
    const invalid = { ...binding, source_hash: packet.study.source_hash, revision: 1, ratings: {}, locked: false, finalized_at: null };
    await env.ANALYST_FILES.put(REVIEW_KEYS.state, JSON.stringify(invalid));
    const before = env.ANALYST_FILES.values.get(REVIEW_KEYS.state).text;
    assert.equal((await call(env, req())).status, 409);
    assert.equal((await save(env, {}, 1)).status, 409);
    assert.equal(env.ANALYST_FILES.values.get(REVIEW_KEYS.state).text, before);
  }
});

test("atomic R2 preconditions prevent concurrent initial and existing-state lost updates", async () => {
  const { env, packet } = await envFixture();
  const ratingsA = { [packet.items[0].id]: fullRating({ notes: "A" }) };
  const ratingsB = { [packet.items[0].id]: fullRating({ notes: "B" }) };
  const initial = await Promise.all([save(env, ratingsA), save(env, ratingsB)]);
  assert.deepEqual(initial.map((r) => r.status).sort(), [200, 409]);
  const following = await Promise.all([save(env, ratingsA, 1), save(env, ratingsB, 1)]);
  assert.deepEqual(following.map((r) => r.status).sort(), [200, 409]);
  const state = await (await call(env, req())).json();
  assert.equal(state.revision, 2);
  assert.equal(Object.keys(state.ratings).length, 1);
});

test("incomplete finalization stays masked and does not create or lock state", async () => {
  const { env } = await envFixture();
  const denied = await call(env, req("/api/review/finalize", "POST", { revision: 0 }));
  assert.equal(denied.status, 400);
  assert.equal((await denied.json()).code, "review_incomplete");
  assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false);
  assert.ok(!env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
});

test("complete finalization locks ratings before identities can be retrieved", async () => {
  const { env, packet } = await envFixture();
  assert.equal((await save(env, allRatings(packet))).status, 200);
  assert.ok(!env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
  const finalized = await call(env, req("/api/review/finalize", "POST", { revision: 1 }));
  assert.equal(finalized.status, 200);
  const locked = await finalized.json();
  assert.equal(locked.locked, true);
  assert.equal(locked.revision, 2);
  assert.ok(locked.finalized_at);
  assert.equal(locked.methods, undefined);
  assert.ok(env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
  assert.equal((await save(env, {}, 2)).status, 409);
  assert.equal((await call(env, req("/api/review/finalize", "POST", { revision: 2 }))).status, 409);
  const result = await call(env, req("/api/review/results"));
  assert.equal(result.status, 200);
  const summary = await result.json();
  assert.equal(summary.methods.length, 3);
  assert.equal(summary.methods[0].label, "Method A");
  for (const method of summary.methods) {
    assert.equal(method.n_unique, 4);
    assert.equal(method.mean_usefulness, 2);
    assert.equal(method.fully_supported_share, 1);
    assert.equal(method.briefs.length, 4);
    assert.equal(method.contradiction_count, undefined);
  }
  assert.equal(summary.repeat_agreement, undefined);
});

test("aggregation weights four briefs equally and exposes not-assessable denominators", () => {
  const { packet, manifest } = fixture();
  const ratings = allRatings(packet);
  for (const [id, row] of Object.entries(manifest.items)) {
    const brief = Number(row.brief.split("_")[1]);
    ratings[id] = fullRating({ usefulness: brief < 2 ? 0 : 3, fully_supported: brief < 2 ? "no" : "yes" });
    if (row.method === "method_b" && brief === 0) ratings[id].fully_supported = "not_assessable";
  }
  const summary = summarizeReview(packet, { ratings, finalized_at: "synthetic" }, manifest);
  const a = summary.methods.find((m) => m.method === "method_a");
  assert.equal(a.mean_usefulness, 1.5);
  assert.equal(a.fully_supported_share, 0.5);
  assert.equal(a.assessable_count, 4);
  const b = summary.methods.find((m) => m.method === "method_b");
  assert.equal(b.assessable_count, 3);
  assert.equal(b.not_assessable_count, 1);
  assert.equal(b.assessable_brief_count, 3);
  assert.equal(b.briefs.find((br) => br.brief_name === "brief_0").fully_supported_share, null);
  assert.equal(b.fully_supported_share, 2 / 3);
  assert.equal(summary.repeat_agreement, undefined);
  for (const [id, row] of Object.entries(manifest.items))
    if (row.method === "method_c") ratings[id].fully_supported = "not_assessable";
  const missing = summarizeReview(packet, { ratings, finalized_at: "synthetic" }, manifest).methods.find((m) => m.method === "method_c");
  assert.equal(missing.fully_supported_share, null);
  assert.equal(missing.assessable_count, 0);
  assert.equal(missing.not_assessable_count, 4);
  assert.equal(missing.assessable_brief_count, 0);
});

test("analysis rejects unbalanced four-case methods and mismatched shared samples", () => {
  const edits = [
    (m) => { m.items["R-005"].brief = "brief_1"; },
    (m) => { m.items["R-005"].rank = 8; },
    (m) => { m.items["R-005"].slot = "different_slot"; },
    (m) => { m.items["R-005"].rank = 0; },
    (m) => { m.items["R-005"].method = "method_a"; },
    (m) => { m.protocol_version = "1.0"; },
    (m) => { delete m.items["R-005"]; },
  ];
  for (const edit of edits) {
    const { packet, manifest } = fixture();
    edit(manifest);
    assert.throws(() => summarizeReview(packet, { ratings: allRatings(packet) }, manifest), (error) => error instanceof AppError && error.status === 503);
  }
});

test("private mapping mismatch and injected repeats fail instead of mislabeling scores", async () => {
  const { env, packet, manifest } = await envFixture();
  await save(env, allRatings(packet));
  await call(env, req("/api/review/finalize", "POST", { revision: 1 }));
  manifest.source_hash = "wrong";
  await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  assert.equal((await call(env, req("/api/review/results"))).status, 503);
  manifest.source_hash = packet.study.source_hash;
  const repeat = Object.values(manifest.items)[0];
  repeat.repeat_of = "R-unknown";
  await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  assert.equal((await call(env, req("/api/review/results"))).status, 503);
});

test("an unavailable analysis mapping cannot irreversibly lock a complete review", async () => {
  const { env, packet, manifest } = await envFixture();
  await save(env, allRatings(packet));
  env.ANALYST_FILES.values.delete(REVIEW_KEYS.manifest);
  assert.equal((await call(env, req("/api/review/finalize", "POST", { revision: 1 }))).status, 503);
  const unchanged = await (await call(env, req())).json();
  assert.equal(unchanged.locked, false);
  assert.equal(unchanged.revision, 1);
  await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  assert.equal((await call(env, req("/api/review/finalize", "POST", { revision: 1 }))).status, 200);
});
