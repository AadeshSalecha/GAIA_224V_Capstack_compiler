import { test } from "node:test";
import assert from "node:assert/strict";
import { AppError } from "../store.mjs";
import { handleReview, REVIEW_KEYS, REVIEW_STUDY_ID, REVIEW_PROTOCOL_VERSION, summarizeReview } from "../review.mjs";

// Entirely synthetic: no original rationales, mapping, grades or human votes.
class ConditionalR2 {
  values = new Map(); reads = []; counter = 0;
  async put(key, body, options = {}) {
    const current = this.values.get(key), condition = options.onlyIf || {};
    if ((condition.etagMatches && current?.etag !== condition.etagMatches) || (condition.etagDoesNotMatch === "*" && current)) return null;
    const text = typeof body === "string" ? body : await new Response(body).text();
    const value = { text, etag: `etag-${++this.counter}` };
    this.values.set(key, value); return { key, etag: value.etag };
  }
  async get(key) {
    this.reads.push(key); const row = this.values.get(key); if (!row) return null;
    const text = row.text;
    return { size: new TextEncoder().encode(text).byteLength, etag: row.etag, json: async () => JSON.parse(text) };
  }
}
function fixture() {
  const study = { id: REVIEW_STUDY_ID, protocol_version: REVIEW_PROTOCOL_VERSION, source_hash: "synthetic-frozen-source", total: 23, unique_count: 23, repeat_count: 0 };
  const packet = { study, items: [] }, manifest = {
    study_id: study.id, protocol_version: study.protocol_version, source_hash: study.source_hash,
    method_labels: { method_a: "Method A", method_b: "Method B", method_c: "Method C" }, items: {},
  };
  const counts = [[4, 1], [4, 1], [3], [3], [3], [2], [2]]; // 23 providers, nine slots, seven briefs.
  let serial = 0;
  for (let brief = 0; brief < counts.length; brief++) for (let slot = 0; slot < counts[brief].length; slot++) for (let provider = 0; provider < counts[brief][slot]; provider++) {
    const id = `P-${String(++serial).padStart(3, "0")}`;
    packet.items.push({ id, brief_name: `Brief ${brief}`, brief: "Synthetic opportunity brief.", slot: `Slot ${slot}`, provider: `Synthetic Institution ${provider}`, options: ["A", "B", "C"].map((option) => ({ id: option, rationale: `Original synthetic rationale ${option}.` })) });
    const methods = ["method_a", "method_b", "method_c"];
    manifest.items[id] = { brief: `brief_${brief}`, slot: `slot_${slot}`, provider_key: `provider_${provider}`, options: Object.fromEntries(["A", "B", "C"].map((option, index) => [option, methods[(index + serial) % 3]])), original_ranks: { method_a: provider + 1, method_b: provider + 2, method_c: provider + 3 } };
  }
  return { packet, manifest };
}
async function envFixture() {
  const { packet, manifest } = fixture(), env = { ANALYST_FILES: new ConditionalR2() };
  await env.ANALYST_FILES.put(REVIEW_KEYS.reviewer, JSON.stringify(packet));
  await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  return { env, packet, manifest };
}
const rating = (changes = {}) => ({ ranking: [["A"], ["B"], ["C"]], skipped: false, none_useful: false, notes: "", ...changes });
const allRatings = (packet) => Object.fromEntries(packet.items.map((item) => [item.id, rating()]));
function req(path = "/api/review", method = "GET", body) {
  if (body && ["PUT", "POST"].includes(method)) body = { study_id: REVIEW_STUDY_ID, protocol_version: REVIEW_PROTOCOL_VERSION, ...body };
  return new Request(`https://private.example${path}`, { method, headers: body === undefined ? {} : { "Content-Type": "application/json" }, body: body === undefined ? undefined : JSON.stringify(body) });
}
async function call(env, request) {
  try { return await handleReview(request, env); }
  catch (error) { assert.ok(error instanceof AppError, error.stack); return Response.json({ detail: error.message, code: error.code }, { status: error.status }); }
}
const save = (env, ratings, revision = 0) => call(env, req("/api/review", "PUT", { revision, ratings }));
const finalize = (env, revision = 1) => call(env, req("/api/review/finalize", "POST", { revision }));
const methodRanking = (row, tiers) => tiers.map((tier) => tier.map((method) => Object.keys(row.options).find((option) => row.options[option] === method)));

test("GET and backup remain identity-masked, frozen and private before lock", async () => {
  const { env, packet } = await envFixture(), bytes = [REVIEW_KEYS.reviewer, REVIEW_KEYS.manifest].map((k) => env.ANALYST_FILES.values.get(k).text);
  const result = await call(env, req()); assert.equal(result.status, 200);
  assert.equal(result.headers.get("Cache-Control"), "no-store"); assert.equal(result.headers.get("X-Robots-Tag"), "noindex");
  const body = await result.json();
  assert.equal(body.items.length, 23); assert.equal(body.study_id, REVIEW_STUDY_ID); assert.equal(body.protocol_version, "3.0"); assert.equal(body.revision, 0); assert.equal(body.locked, false); assert.deepEqual(body.ratings, {});
  assert.deepEqual(body.items, packet.items); assert.doesNotMatch(JSON.stringify(body), /method_a|method_labels|original_ranks|provider_key|rationale_sha256/);
  await save(env, { [packet.items[0].id]: rating() });
  assert.deepEqual((await (await call(env, req())).json()).items, packet.items);
  assert.deepEqual([REVIEW_KEYS.reviewer, REVIEW_KEYS.manifest].map((k) => env.ANALYST_FILES.values.get(k).text), bytes);
  const backup = await call(env, req("/api/review/export")); assert.match(backup.headers.get("Content-Disposition"), /attachment/);
  const exported = await backup.json(); assert.equal(exported.items, undefined); assert.equal(exported.study.id, REVIEW_STUDY_ID); assert.equal(exported.source_hash, packet.study.source_hash);
  assert.equal((await call(env, req("/api/review/results"))).status, 403); assert.ok(!env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
});

test("dispatch accepts only fixed routes and methods", async () => {
  assert.equal(await handleReview(req("/api/opportunities"), {}), null);
  for (const path of ["/api/review/manifest.json", "/api/review/archives/v9/export"]) assert.equal((await call({}, req(path))).status, 404);
  const result = await call({}, req("/api/review", "DELETE")); assert.equal(result.status, 405); assert.equal(result.headers.get("Allow"), "GET, PUT");
});

test("missing, malformed or method-revealing public packets fail visibly", async () => {
  assert.equal((await call({}, req())).status, 503); assert.equal((await call({ ANALYST_FILES: new ConditionalR2() }, req())).status, 503);
  for (const edit of [
    (p) => { p.items[1].id = p.items[0].id; }, (p) => { p.items[0].options[1].id = "A"; }, (p) => { p.items[0].options.pop(); },
    (p) => { p.items[0].options[0].method = "method_a"; }, (p) => { p.items[0].options[0].rationale = ""; }, (p) => { p.items[0].provider_key = "private-id"; },
    (p) => { p.study.method_labels = { method_a: "hidden" }; }, (p) => { p.items[0] = null; }, (p) => { p.study.protocol_version = "2.0"; },
  ]) { const { env, packet } = await envFixture(); edit(packet); await env.ANALYST_FILES.put(REVIEW_KEYS.reviewer, JSON.stringify(packet)); assert.equal((await call(env, req())).status, 503); }
});

test("partial first-tap state autosaves without becoming a preference vote", async () => {
  const { env, packet } = await envFixture(), id = packet.items[0].id;
  const partial = rating({ ranking: null, notes: "Still reading", selection: { mode: "strict", best: "B", worst: null } });
  assert.equal((await save(env, { [id]: partial })).status, 200);
  const body = await (await call(env, req())).json(); assert.deepEqual(body.ratings[id], partial); assert.equal(body.revision, 1);
  const result = await finalize(env); assert.equal(result.status, 400); assert.equal((await result.json()).code, "review_incomplete");
  assert.equal((await call(env, req("/api/review/results"))).status, 403);
  const state = await (await env.ANALYST_FILES.get(REVIEW_KEYS.state)).json(); assert.equal(state.protocol_version, "3.0"); assert.equal(state.source_hash, packet.study.source_hash);
});

test("ordered tiers require A, B and C exactly once; legacy absolute fields are rejected", async () => {
  const { env, packet } = await envFixture(), id = packet.items[0].id;
  const invalid = [{ unknown: rating() }, ...["usefulness", "fully_supported", "evidence_opened", "contradiction", "uncertainty"].map((key) => ({ [id]: { ...rating(), [key]: true } })),
    ...[[], [["A"]], [["A"], ["B"]], [["A", "A"], ["B"]], [["A"], ["B"], ["C"], []], [["A", "B", "D"]], [["A"], [], ["B", "C"]], ["A", "B", "C"], [["A"], ["B"], [3]], "ABC"].map((ranking) => ({ [id]: rating({ ranking }) })),
    ...[{ skipped: "false" }, { skipped: null }, { none_useful: "true" }, { notes: "x".repeat(3001) }, { notes: null }].map((change) => ({ [id]: rating(change) }))];
  for (const ratings of invalid) assert.equal((await save(env, ratings)).status, 400);
  assert.equal((await save(env, [])).status, 400); assert.equal((await save(env, {}, -1)).status, 400);
  assert.equal((await call(env, req("/api/review", "PUT", { revision: 0, ratings: {}, surprise: true }))).status, 400); assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false);
});

test("skip and none-useful are explicit, distinct and logically consistent", async () => {
  const { env, packet } = await envFixture(), id = packet.items[0].id;
  for (const vote of [rating({ skipped: true }), rating({ ranking: null, skipped: true, none_useful: true }), rating({ ranking: null, none_useful: true }), rating({ ranking: null, skipped: true, selection: { mode: "strict", best: null, worst: null } })]) assert.equal((await save(env, { [id]: vote })).status, 400);
  assert.equal((await save(env, { [id]: rating({ ranking: null, skipped: true, selection: null }) })).status, 200);
  assert.equal((await save(env, { [id]: rating({ none_useful: true }) }, 1)).status, 200);
});

test("partial selection validates modes and cannot silently imply a complete ranking", async () => {
  const { env, packet } = await envFixture(), id = packet.items[0].id;
  for (const selection of [
    { mode: "strict", best: "A", worst: "A" }, { mode: "strict", best: "D", worst: null }, { mode: "top_tie", best: "A", worst: "C" },
    { mode: "bottom_tie", best: "A", worst: "C" }, { mode: "all_tied", best: null, worst: "C" }, { mode: "guess", best: null, worst: null },
    { mode: "strict", best: "A" }, { mode: "strict", best: "A", worst: null, hidden: true },
  ]) assert.equal((await save(env, { [id]: rating({ ranking: null, selection }) })).status, 400);
  for (const selection of [{ mode: "strict", best: "B", worst: "C" }, { mode: "strict", best: "A", worst: null }]) assert.equal((await save(env, { [id]: rating({ selection }) })).status, 400);
  const ratings = Object.fromEntries(packet.items.map((item) => [item.id, rating({ ranking: null, selection: { mode: "all_tied", best: null, worst: null } })]));
  assert.equal((await save(env, ratings)).status, 200); assert.equal((await finalize(env)).status, 400);
});

test("all explicit ranking and tie modes round-trip with consistent auxiliary state", async () => {
  const { env, packet } = await envFixture(), id = packet.items[0].id;
  const choices = [rating({ selection: { mode: "strict", best: "A", worst: "C" } }), rating({ ranking: [["B", "A"], ["C"]], selection: { mode: "top_tie", best: null, worst: "C" } }), rating({ ranking: [["A"], ["C", "B"]], selection: { mode: "bottom_tie", best: "A", worst: null } }), rating({ ranking: [["C", "A", "B"]], selection: { mode: "all_tied", best: null, worst: null } })];
  for (let revision = 0; revision < choices.length; revision++) { assert.equal((await save(env, { [id]: choices[revision] }, revision)).status, 200); assert.deepEqual((await (await call(env, req())).json()).ratings[id], choices[revision]); }
});

test("request parsing enforces media type, JSON and declared or streamed byte limits", async () => {
  const { env } = await envFixture();
  for (const [body, headers] of [["{}", { "Content-Type": "application/json", "Content-Length": "500001" }], [" ".repeat(500001), { "Content-Type": "application/json" }]]) assert.equal((await call(env, new Request("https://private.example/api/review", { method: "PUT", headers, body }))).status, 413);
  assert.equal((await call(env, new Request("https://private.example/api/review", { method: "PUT", body: "{}" }))).status, 415);
  assert.equal((await call(env, new Request("https://private.example/api/review", { method: "PUT", headers: { "Content-Type": "application/json" }, body: "{" }))).status, 400);
});

test("stale v1/v2 or unbound tabs cannot overwrite v3 or touch legacy objects", async () => {
  const { env, packet } = await envFixture(), archived = {};
  for (const version of ["v1", "v2"]) for (const file of ["reviewer", "manifest", "protocol", "state"]) archived[`human-review/${version}/${file}.json`] = JSON.stringify({ synthetic: `${version}/${file} archived data` });
  for (const [key, body] of Object.entries(archived)) await env.ANALYST_FILES.put(key, body);
  const before = structuredClone([...env.ANALYST_FILES.values.entries()]);
  for (const binding of [{ study_id: undefined, protocol_version: undefined }, { study_id: "human-rationale-224v-v1", protocol_version: "1.0" }, { study_id: "human-rationale-224v-compact-v2", protocol_version: "2.0" }, { study_id: REVIEW_STUDY_ID, protocol_version: "2.0" }, { study_id: REVIEW_STUDY_ID, protocol_version: undefined }]) {
    for (const request of [req("/api/review", "PUT", { ...binding, revision: 0, ratings: { [packet.items[0].id]: rating() } }), req("/api/review/finalize", "POST", { ...binding, revision: 0 })]) { const result = await call(env, request); assert.equal(result.status, 409); assert.equal((await result.json()).code, "review_protocol_changed"); }
  }
  assert.deepEqual([...env.ANALYST_FILES.values.entries()], before); assert.ok(env.ANALYST_FILES.reads.every((key) => key.startsWith("human-review/v3/")));
  assert.equal((await save(env, { [packet.items[0].id]: rating() })).status, 200);
  for (const [key, body] of Object.entries(archived)) assert.equal(env.ANALYST_FILES.values.get(key).text, body);
});

test("saved state requires current snapshot and protocol without destructive recovery", async () => {
  const { env, packet } = await envFixture(); await save(env, { [packet.items[0].id]: rating() }); assert.equal((await save(env, {})).status, 409);
  for (const invalid of [{ study_id: "human-rationale-224v-compact-v2", protocol_version: "2.0", source_hash: packet.study.source_hash }, { study_id: REVIEW_STUDY_ID, source_hash: packet.study.source_hash }, { study_id: REVIEW_STUDY_ID, protocol_version: "3.0", source_hash: "different-snapshot" }]) {
    await env.ANALYST_FILES.put(REVIEW_KEYS.state, JSON.stringify({ ...invalid, revision: 1, ratings: {}, locked: false, finalized_at: null })); const before = env.ANALYST_FILES.values.get(REVIEW_KEYS.state).text;
    assert.equal((await call(env, req())).status, 409); assert.equal((await save(env, {}, 1)).status, 409); assert.equal(env.ANALYST_FILES.values.get(REVIEW_KEYS.state).text, before);
  }
});

test("atomic R2 conditions prevent concurrent initial and subsequent lost updates", async () => {
  const { env, packet } = await envFixture(), a = { [packet.items[0].id]: rating({ notes: "A" }) }, b = { [packet.items[0].id]: rating({ notes: "B" }) };
  assert.deepEqual((await Promise.all([save(env, a), save(env, b)])).map((r) => r.status).sort(), [200, 409]);
  assert.deepEqual((await Promise.all([save(env, a, 1), save(env, b, 1)])).map((r) => r.status).sort(), [200, 409]); assert.equal((await (await call(env, req())).json()).revision, 2);
});

test("all 23 explicit decisions are required and lock precedes identity reveal", async () => {
  const { env, packet } = await envFixture(); assert.equal((await finalize(env, 0)).status, 400); assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false); assert.ok(!env.ANALYST_FILES.reads.includes(REVIEW_KEYS.manifest));
  const ratings = allRatings(packet); delete ratings[packet.items.at(-1).id]; await save(env, ratings); assert.equal((await finalize(env)).status, 400); assert.equal((await call(env, req("/api/review/results"))).status, 403);
  ratings[packet.items.at(-1).id] = rating(); await save(env, ratings, 1); const result = await finalize(env, 2); assert.equal(result.status, 200);
  const locked = await result.json(); assert.equal(locked.locked, true); assert.equal(locked.revision, 3); assert.ok(locked.finalized_at); assert.equal(locked.methods, undefined);
  assert.equal((await save(env, {}, 3)).status, 409); assert.equal((await finalize(env, 3)).status, 409);
  const summary = await (await call(env, req("/api/review/results"))).json(); assert.deepEqual(summary.counts, { total: 23, ranked: 23, skipped: 0, tied: 0, none_useful: 0 });
  assert.equal(summary.methods.length, 3);
  for (const method of summary.methods) { assert.equal(method.n_comparisons, 23); assert.equal(method.briefs.length, 7); assert.equal(method.ranked_slot_count, 9); assert.equal(method.fully_supported_share, undefined); assert.equal(method.mean_usefulness, undefined); }
  assert.equal(summary.repeat_agreement, undefined);
});

test("first-choice ties split credit and preference ranks average occupied positions", () => {
  const { packet, manifest } = fixture();
  for (const [tiers, expected] of [ [[["method_a", "method_b"], ["method_c"]], [[0.5, 1.5], [0.5, 1.5], [0, 3]]], [[["method_a"], ["method_b", "method_c"]], [[1, 1], [0, 2.5], [0, 2.5]]], [[["method_a", "method_b", "method_c"]], [[1 / 3, 2], [1 / 3, 2], [1 / 3, 2]]] ]) {
    const ratings = Object.fromEntries(Object.entries(manifest.items).map(([id, row]) => [id, rating({ ranking: methodRanking(row, tiers), none_useful: true })]));
    const result = summarizeReview(packet, { ratings }, manifest);
    for (let index = 0; index < result.methods.length; index++) { assert.ok(Math.abs(result.methods[index].first_choice_share - expected[index][0]) < 1e-12); assert.equal(result.methods[index].mean_rank, expected[index][1]); }
    assert.equal(result.counts.tied, 23); assert.equal(result.counts.none_useful, 23); assert.ok(Math.abs(result.methods.reduce((sum, m) => sum + m.first_choice_share, 0) - 1) < 1e-12);
  }
});

test("providers average within slots, slots within briefs, then seven equally weighted briefs", () => {
  const { packet, manifest } = fixture();
  const ratings = Object.fromEntries(Object.entries(manifest.items).map(([id, row]) => [id, rating({ ranking: methodRanking(row, row.brief === "brief_0" && row.slot === "slot_0" ? [["method_a"], ["method_b"], ["method_c"]] : [["method_b"], ["method_c"], ["method_a"]]) })]));
  const a = summarizeReview(packet, { ratings }, manifest).methods.find((m) => m.method === "method_a");
  assert.equal(a.briefs[0].first_choice_share, 0.5); assert.ok(Math.abs(a.first_choice_share - 1 / 14) < 1e-12); assert.ok(Math.abs(a.mean_rank - 20 / 7) < 1e-12);
});

test("all-skipped finalization produces null metrics rather than fabricated zero scores", async () => {
  const { env, packet } = await envFixture(); const ratings = Object.fromEntries(packet.items.map((item) => [item.id, rating({ ranking: null, skipped: true })]));
  await save(env, ratings); assert.equal((await finalize(env)).status, 200); const result = await (await call(env, req("/api/review/results"))).json();
  assert.deepEqual(result.counts, { total: 23, ranked: 0, skipped: 23, tied: 0, none_useful: 0 });
  for (const method of result.methods) { assert.equal(method.first_choice_share, null); assert.equal(method.mean_rank, null); assert.equal(method.n_comparisons, 0); assert.equal(method.ranked_brief_count, 0); assert.equal(method.ranked_slot_count, 0); assert.ok(method.briefs.every((brief) => brief.first_choice_share === null && brief.mean_rank === null && brief.ranked_count === 0)); }
});

test("skips remove all three options together and expose ranked slot/brief coverage", () => {
  const { packet, manifest } = fixture();
  const ratings = Object.fromEntries(Object.entries(manifest.items).map(([id, row]) => [id, row.brief === "brief_0" ? rating({ ranking: methodRanking(row, [["method_a"], ["method_b"], ["method_c"]]) }) : rating({ ranking: null, skipped: true })]));
  const result = summarizeReview(packet, { ratings }, manifest); assert.equal(result.counts.ranked, 5);
  for (const method of result.methods) { assert.equal(method.ranked_brief_count, 1); assert.equal(method.ranked_slot_count, 2); assert.equal(method.briefs[1].mean_rank, null); }
  assert.equal(result.methods[0].first_choice_share, 1); assert.equal(result.methods[1].mean_rank, 2);
});

test("private ABC mappings require permutations and 23 complete shared triplets", () => {
  for (const edit of [
    (m) => { m.items["P-001"].options.B = m.items["P-001"].options.A; }, (m) => { m.items["P-001"].options.D = "method_a"; }, (m) => { delete m.items["P-001"].options.C; },
    (m) => { m.items["P-001"].options.A = "unknown_method"; }, (m) => { m.items["P-001"].original_ranks.method_a = 9; }, (m) => { m.items["P-001"].provider_key = m.items["P-002"].provider_key; },
    (m) => { m.items["P-023"].brief = "eighth_brief"; }, (m) => { m.items["P-001"].slot = "tenth_slot"; }, (m) => { m.items["P-001"].repeat_of = "P-002"; },
    (m) => { m.source_hash = "wrong-source"; }, (m) => { m.protocol_version = "2.0"; }, (m) => { delete m.items["P-001"]; },
  ]) { const { packet, manifest } = fixture(); edit(manifest); assert.throws(() => summarizeReview(packet, { ratings: allRatings(packet) }, manifest), (error) => error instanceof AppError && error.status === 503); }
});

test("unavailable or invalid mappings cannot irreversibly lock a complete preference study", async () => {
  const { env, packet, manifest } = await envFixture(); await save(env, allRatings(packet)); env.ANALYST_FILES.values.delete(REVIEW_KEYS.manifest);
  assert.equal((await finalize(env)).status, 503); assert.equal((await (await call(env, req())).json()).locked, false);
  manifest.items["P-001"].options.B = manifest.items["P-001"].options.A; await env.ANALYST_FILES.put(REVIEW_KEYS.manifest, JSON.stringify(manifest));
  assert.equal((await finalize(env)).status, 503); assert.equal((await (await call(env, req())).json()).revision, 1);
});

test("fixed legacy exports preserve original fields without mappings or byte mutations", async () => {
  const { env } = await envFixture();
  for (const [version, id, protocol] of [["v1", "human-rationale-224v-v1", "1.0"], ["v2", "human-rationale-224v-compact-v2", "2.0"]]) {
    const study = { id, protocol_version: protocol, source_hash: `synthetic-${version}`, title: "Archived audit" };
    const vote = { usefulness: 2, fully_supported: "no", evidence_opened: true, notes: "Original notes", ...(version === "v1" ? { contradiction: "no", uncertainty: "partial" } : {}) };
    const state = { study_id: id, source_hash: study.source_hash, ratings: { "old-id": vote }, revision: 6, locked: false, ...(version === "v2" ? { protocol_version: protocol } : {}) };
    await env.ANALYST_FILES.put(`human-review/${version}/reviewer.json`, JSON.stringify({ study, items: [{ private: "must not be exported" }] }));
    await env.ANALYST_FILES.put(`human-review/${version}/state.json`, JSON.stringify(state)); await env.ANALYST_FILES.put(`human-review/${version}/manifest.json`, '{"private":"must not be read"}');
    const before = structuredClone([...env.ANALYST_FILES.values.entries()]), result = await call(env, req(`/api/review/archives/${version}/export`));
    assert.equal(result.status, 200); assert.equal(result.headers.get("Cache-Control"), "no-store"); assert.match(result.headers.get("Content-Disposition"), new RegExp(version));
    const body = await result.json(); assert.deepEqual(body.ratings, state.ratings); assert.deepEqual(body.study, study); assert.equal(body.read_only, true); assert.equal(body.protocol_version, protocol);
    for (const field of ["items", "methods", "manifest"]) assert.equal(body[field], undefined);
    assert.deepEqual([...env.ANALYST_FILES.values.entries()], before); assert.ok(!env.ANALYST_FILES.reads.includes(`human-review/${version}/manifest.json`));
    assert.equal((await call(env, req(`/api/review/archives/${version}/export`, "PUT", {}))).status, 405);
  }
});

test("missing legacy state returns clear 404 without fallback or conversion", async () => {
  const { env } = await envFixture(); for (const version of ["v1", "v2"]) { const result = await call(env, req(`/api/review/archives/${version}/export`)); assert.equal(result.status, 404); assert.equal((await result.json()).code, "review_archive_not_found"); } assert.equal(env.ANALYST_FILES.values.has(REVIEW_KEYS.state), false);
});
