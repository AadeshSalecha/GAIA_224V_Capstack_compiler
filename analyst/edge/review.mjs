/** Frozen, identity-masked human audit. Existing Worker authorization runs first.
 * R2 CAS follows https://developers.cloudflare.com/r2/api/workers/workers-api-reference/:
 * conditional put returns null on a failed precondition; writes are strongly consistent.
 * No model, source knowledge writes, or grading-key access occurs here.
 */
import { AppError } from "./store.mjs";

export const REVIEW_KEYS = Object.freeze({
  reviewer: "human-review/v1/reviewer.json",
  manifest: "human-review/v1/manifest.json",
  state: "human-review/v1/state.json",
});
const MAX_REQUEST_BYTES = 500_000;
const HEADERS = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
};
const SUPPORT = new Set(["yes", "no", "not_assessable"]);
const UNCERTAINTY = new Set(["clear", "partial", "poor", "not_applicable"]);
const RATING_KEYS = new Set([
  "usefulness", "fully_supported", "contradiction", "uncertainty", "notes", "evidence_opened",
]);
const response = (value, status = 200, extra = {}) =>
  Response.json(value, { status, headers: { ...HEADERS, ...extra } });
const fail = (detail, status = 400, code = "invalid_review") => {
  throw new AppError(detail, status, code);
};
const object = (value) => value !== null && typeof value === "object" && !Array.isArray(value);
const mean = (values) => {
  const numbers = values.filter((x) => typeof x === "number" && Number.isFinite(x));
  return numbers.length ? numbers.reduce((a, b) => a + b, 0) / numbers.length : null;
};

async function storedJson(bucket, key, maxBytes, optional = false) {
  const entry = await bucket.get(key);
  if (!entry) {
    if (optional) return { value: null, etag: null };
    fail("The frozen review packet is unavailable. Please contact the workspace owner.", 503, "review_unavailable");
  }
  if (!Number.isFinite(entry.size) || entry.size > maxBytes)
    fail("The review packet exceeds its storage limit.", 503, "review_storage_error");
  let value;
  try { value = await entry.json(); }
  catch { fail("Saved review data could not be read.", 503, "review_storage_error"); }
  return { value, etag: entry.etag || entry.httpEtag };
}

async function dataset(bucket) {
  const { value } = await storedJson(bucket, REVIEW_KEYS.reviewer, 12_000_000);
  if (!object(value?.study) || !Array.isArray(value.items) ||
      value.items.length !== value.study.total || value.items.length !== 72 ||
      typeof value.study.id !== "string" || !value.study.id ||
      typeof value.study.source_hash !== "string" || !value.study.source_hash ||
      new Set(value.items.map((item) => item.id)).size !== 72 ||
      value.items.some((item) => !object(item) || typeof item.id !== "string" || !/^[A-Za-z0-9_-]{1,100}$/.test(item.id)))
    fail("The frozen review packet is invalid.", 503, "review_storage_error");
  return value;
}

function initialState(study) {
  return {
    study_id: study.id,
    source_hash: study.source_hash,
    ratings: {}, revision: 0, locked: false,
    finalized_at: null, updated_at: null,
  };
}

function validRevision(revision) {
  if (!Number.isSafeInteger(revision) || revision < 0)
    fail("A valid saved revision is required.");
}

function validateRatings(ratings, items, complete = false) {
  if (!object(ratings) || Object.keys(ratings).length > items.length)
    fail("Ratings must be an object containing only this study's items.");
  const ids = new Set(items.map((item) => item.id));
  const clean = Object.create(null);
  for (const [id, rating] of Object.entries(ratings)) {
    if (!ids.has(id) || !object(rating) || Object.keys(rating).some((key) => !RATING_KEYS.has(key)))
      fail("A rating contains an unknown item or field.");
    const r = {
      usefulness: rating.usefulness ?? null,
      fully_supported: rating.fully_supported ?? null,
      contradiction: rating.contradiction ?? null,
      uncertainty: rating.uncertainty ?? null,
      notes: rating.notes ?? "",
      evidence_opened: rating.evidence_opened ?? false,
    };
    if ((r.usefulness !== null && (!Number.isInteger(r.usefulness) || r.usefulness < 0 || r.usefulness > 3)) ||
        (r.fully_supported !== null && !SUPPORT.has(r.fully_supported)) ||
        (r.contradiction !== null && !SUPPORT.has(r.contradiction)) ||
        (r.uncertainty !== null && !UNCERTAINTY.has(r.uncertainty)) ||
        typeof r.notes !== "string" || r.notes.length > 3000 ||
        typeof r.evidence_opened !== "boolean")
      fail("A rating is outside the review rubric or note limit.");
    if ((r.evidence_opened || r.fully_supported !== null || r.contradiction !== null || r.uncertainty !== null) && r.usefulness === null)
      fail("Rate usefulness before inspecting source evidence.");
    if ((r.fully_supported !== null || r.contradiction !== null || r.uncertainty !== null) && !r.evidence_opened)
      fail("Inspect the supplied evidence before scoring its support.");
    if (r.fully_supported === "yes" && r.contradiction === "yes")
      fail("A rationale with a contradicted claim cannot also be fully supported.");
    clean[id] = r;
  }
  if (complete && items.some(({ id }) => {
    const r = clean[id];
    return !r || r.usefulness === null || r.fully_supported === null ||
      r.contradiction === null || r.uncertainty === null || !r.evidence_opened;
  })) fail("Complete all 72 review screens before locking your ratings.", 400, "review_incomplete");
  return clean;
}

async function savedState(bucket, packet) {
  const saved = await storedJson(bucket, REVIEW_KEYS.state, MAX_REQUEST_BYTES, true);
  if (!saved.value) return { value: initialState(packet.study), etag: null };
  const value = saved.value;
  if (value.study_id !== packet.study.id || value.source_hash !== packet.study.source_hash ||
      !Number.isSafeInteger(value.revision) || value.revision < 1 ||
      typeof value.locked !== "boolean" || (value.locked && typeof value.finalized_at !== "string"))
    fail("Saved ratings belong to a different or invalid study snapshot.", 409, "review_snapshot_changed");
  try { value.ratings = validateRatings(value.ratings, packet.items, value.locked); }
  catch { fail("Saved ratings failed the review rubric checks.", 503, "review_storage_error"); }
  if (!saved.etag) fail("Review storage did not provide a concurrency token.", 503, "review_storage_error");
  return saved;
}

async function requestJson(request) {
  if (!request.headers.get("Content-Type")?.toLowerCase().startsWith("application/json"))
    fail("JSON is required.", 415);
  const declared = Number(request.headers.get("Content-Length"));
  if (Number.isFinite(declared) && declared > MAX_REQUEST_BYTES)
    fail("Review save exceeds the request limit.", 413);
  const reader = request.body?.getReader();
  const chunks = [];
  let size = 0;
  if (reader) {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > MAX_REQUEST_BYTES) { await reader.cancel(); fail("Review save exceeds the request limit.", 413); }
      chunks.push(value);
    }
  }
  const bytes = new Uint8Array(size);
  let offset = 0;
  for (const chunk of chunks) { bytes.set(chunk, offset); offset += chunk.byteLength; }
  let value;
  try { value = JSON.parse(new TextDecoder().decode(bytes)); }
  catch { fail("The review save is not valid JSON."); }
  if (!object(value)) fail("A JSON object is required.");
  return value;
}

async function writeState(bucket, current, next) {
  const encoded = JSON.stringify(next);
  if (new TextEncoder().encode(encoded).byteLength > MAX_REQUEST_BYTES)
    fail("Saved review exceeds its storage limit.", 413);
  const put = await bucket.put(REVIEW_KEYS.state, encoded, {
    onlyIf: current.etag ? { etagMatches: current.etag } : { etagDoesNotMatch: "*" },
    httpMetadata: { contentType: "application/json", cacheControl: "no-store" },
  });
  if (!put) fail("Another tab saved this review. Download your draft, then reload to reconcile it.", 409, "review_conflict");
}

function publicState(packet, state, includeItems = true) {
  return {
    study: packet.study,
    ...(includeItems ? { items: packet.items } : {}),
    ratings: state.ratings,
    revision: state.revision,
    locked: state.locked,
    finalized_at: state.finalized_at,
    updated_at: state.updated_at,
    source_hash: state.source_hash,
  };
}

function normalizedManifest(manifest, packet) {
  // The manifest is never returned before finalization. Its identity must bind
  // to the same frozen packet as the ratings, rather than merely matching IDs.
  const study = manifest.study || manifest;
  const studyId = study.id || study.study_id;
  if (studyId !== packet.study.id || study.source_hash !== packet.study.source_hash)
    fail("The private analysis mapping does not match the frozen review.", 503, "review_storage_error");
  if (packet.study.protocol_version && manifest.protocol_version !== packet.study.protocol_version)
    fail("The private mapping uses a different review protocol.", 503, "review_storage_error");
  const raw = manifest.items;
  const rows = Array.isArray(raw) ? raw : object(raw) ? Object.entries(raw).map(([id, row]) => ({ id, ...row })) : null;
  if (!rows || rows.length !== packet.items.length || new Set(rows.map((row) => row.id)).size !== packet.items.length ||
      rows.some((row) => !packet.items.some((item) => item.id === row.id)))
    fail("The private analysis mapping is incomplete.", 503, "review_storage_error");
  const items = rows.map((row) => ({
    ...row,
    method: row.method || row.system,
    brief: row.brief || row.brief_name || row.dataroom,
    slot: row.slot,
    repeat_of: row.repeat_of || null,
  }));
  if (items.some((row) => typeof row.method !== "string" || typeof row.brief !== "string" || row.slot === undefined))
    fail("The private analysis mapping is invalid.", 503, "review_storage_error");
  return { ...manifest, items };
}

/** Equal weight to slots within each brief, then equal weight to the seven briefs. */
export function summarizeReview(packet, state, rawManifest) {
  validateRatings(state.ratings, packet.items, true);
  const manifest = normalizedManifest(rawManifest, packet);
  const unique = manifest.items.filter((row) => !row.repeat_of && !row.is_repeat);
  const repeated = manifest.items.filter((row) => row.repeat_of || row.is_repeat);
  if (unique.length !== 66 || repeated.length !== 6 || new Set(unique.map((row) => row.brief)).size !== 7)
    fail("The frozen sampling counts do not match the review protocol.", 503, "review_storage_error");
  const methodNames = [...new Set(unique.map((row) => row.method))];
  if (methodNames.length !== 3) fail("The review needs its three prespecified methods.", 503, "review_storage_error");
  let sharedSample = null;
  for (const method of methodNames) {
    const rows = unique.filter((row) => row.method === method);
    const sample = rows.map((row) => JSON.stringify([row.brief, row.slot, row.rank])).sort();
    if (new Set(rows.map((row) => row.brief)).size !== 7 ||
        repeated.filter((row) => row.method === method).length !== 2 ||
        sample.length !== new Set(sample).size ||
        rows.some((row) => !Number.isInteger(row.rank) || row.rank < 1 || row.rank > 8) ||
        (sharedSample !== null && JSON.stringify(sharedSample) !== JSON.stringify(sample)))
      fail("The review methods do not share the frozen brief, slot and rank sample.", 503, "review_storage_error");
    sharedSample = sample;
  }
  const labels = Object.fromEntries((Array.isArray(manifest.methods) ? manifest.methods : []).map((m) => [m.method || m.id || m.system, m.label]));
  if (object(manifest.method_labels)) Object.assign(labels, manifest.method_labels);
  if (object(manifest.methods) && !Array.isArray(manifest.methods))
    for (const [name, value] of Object.entries(manifest.methods)) labels[name] = typeof value === "string" ? value : value.label;
  const methods = methodNames.map((method) => {
    const rows = unique.filter((row) => row.method === method);
    const slotCounts = new Map();
    for (const row of rows) {
      const key = JSON.stringify([row.brief, row.slot]);
      slotCounts.set(key, (slotCounts.get(key) || 0) + 1);
    }
    if (rows.length !== 22 || slotCounts.size !== 11 || [...slotCounts.values()].some((count) => count !== 2))
      fail("The sampled method is not balanced over all financing slots.", 503, "review_storage_error");
    const briefs = [...new Set(rows.map((row) => row.brief))].map((brief) => {
      const br = rows.filter((row) => row.brief === brief);
      const slots = [...new Set(br.map((row) => String(row.slot)))].map((slot) => {
        const rs = br.filter((row) => String(row.slot) === slot).map((row) => state.ratings[row.id]);
        return {
          slot,
          usefulness: mean(rs.map((r) => r.usefulness)),
          fully_supported_share: mean(rs.map((r) => r.fully_supported === "not_assessable" ? null : Number(r.fully_supported === "yes"))),
          n_unique: rs.length,
          assessable_count: rs.filter((r) => r.fully_supported !== "not_assessable").length,
        };
      });
      return {
        brief_name: brief,
        usefulness: mean(slots.map((slot) => slot.usefulness)),
        fully_supported_share: mean(slots.map((slot) => slot.fully_supported_share)),
        n_unique: br.length,
        assessable_count: slots.reduce((sum, slot) => sum + slot.assessable_count, 0),
        slots,
      };
    });
    const rs = rows.map((row) => state.ratings[row.id]);
    return {
      method, label: labels[method] || rows[0].method_label || method,
      n_unique: rows.length,
      mean_usefulness: mean(briefs.map((brief) => brief.usefulness)),
      fully_supported_share: mean(briefs.map((brief) => brief.fully_supported_share)),
      assessable_count: rs.filter((r) => r.fully_supported !== "not_assessable").length,
      not_assessable_count: rs.filter((r) => r.fully_supported === "not_assessable").length,
      assessable_brief_count: briefs.filter((brief) => brief.fully_supported_share !== null).length,
      contradiction_count: rs.filter((r) => r.contradiction === "yes").length,
      contradiction_assessable_count: rs.filter((r) => r.contradiction !== "not_assessable").length,
      briefs,
    };
  });
  const fields = ["usefulness", "fully_supported", "contradiction", "uncertainty"];
  const pairs = repeated.map((row) => {
    const original = manifest.items.find((item) => item.id === row.repeat_of);
    if (!original || original.repeat_of || original.method !== row.method || original.brief !== row.brief || String(original.slot) !== String(row.slot))
      fail("A hidden repeat does not match its original item.", 503, "review_storage_error");
    const same = Object.fromEntries(fields.map((field) => [field, state.ratings[row.id][field] === state.ratings[original.id][field]]));
    return { item_id: row.id, original_item_id: original.id, ...same, all_fields: fields.every((field) => same[field]) };
  });
  return {
    study: packet.study,
    finalized_at: state.finalized_at,
    methods,
    repeat_agreement: {
      pairs: pairs.length,
      exact_all_fields: pairs.filter((pair) => pair.all_fields).length,
      ...Object.fromEntries(fields.map((field) => [field, pairs.filter((pair) => pair[field]).length])),
      comparisons: pairs,
    },
    limitations: [
      "Identity-masked, single-author rationale review; the author may recognize system style.",
      "Scores describe sampled rationale quality, not full ranking quality or human nDCG.",
      "Source support is consistency with the writer's supplied evidence, not independently verified real-world truth.",
      "Methods receive equal weight per brief after averaging within slots. Seven briefs support descriptive comparisons only.",
      "Not-assessable support ratings are excluded from support denominators; their counts are shown. Briefs with no assessable source support are omitted from that metric.",
      "The six hidden repeats are excluded from performance estimates; repeat agreement is descriptive, not inter-rater reliability.",
      "Fully supported rationale share differs from supported-claim percentages in the existing GPT evaluation.",
    ],
  };
}

export async function handleReview(request, env) {
  const path = new URL(request.url).pathname;
  if (!/^\/api\/review(?:\/|$)/.test(path)) return null;
  const allowed = { "/api/review": ["GET", "PUT"], "/api/review/finalize": ["POST"], "/api/review/results": ["GET"], "/api/review/export": ["GET"] };
  if (!Object.hasOwn(allowed, path)) return response({ detail: "Review route not found." }, 404);
  if (!allowed[path].includes(request.method)) return response({ detail: "Method not allowed." }, 405, { Allow: allowed[path].join(", ") });
  const bucket = env.ANALYST_FILES;
  if (!bucket) fail("Private review storage is not configured.", 503, "review_unavailable");
  const packet = await dataset(bucket);
  const current = await savedState(bucket, packet);
  const state = current.value;
  if (request.method === "GET") {
    if (path === "/api/review") return response(publicState(packet, state));
    if (path === "/api/review/export") return response(publicState(packet, state, false), 200, {
      "Content-Disposition": 'attachment; filename="human-review-ratings.json"',
    });
    if (!state.locked) fail("Lock all ratings before revealing method identities and results.", 403, "review_not_locked");
    const { value: manifest } = await storedJson(bucket, REVIEW_KEYS.manifest, 1_000_000);
    return response(summarizeReview(packet, state, manifest));
  }
  const input = await requestJson(request);
  const inputKeys = path === "/api/review/finalize" ? new Set(["revision"]) : new Set(["revision", "ratings"]);
  if (Object.keys(input).some((key) => !inputKeys.has(key))) fail("Unexpected review save field.");
  validRevision(input.revision);
  if (state.locked) fail("This review is locked. Its ratings cannot be changed.", 409, "review_locked");
  if (input.revision !== state.revision) fail("Another tab saved this review. Download your draft, then reload to reconcile it.", 409, "review_conflict");
  const finalizing = path === "/api/review/finalize";
  const ratings = validateRatings(finalizing ? state.ratings : input.ratings, packet.items, finalizing);
  const now = new Date().toISOString();
  const next = {
    ...state, ratings, revision: state.revision + 1, updated_at: now,
    locked: finalizing,
    finalized_at: finalizing ? now : null,
  };
  if (finalizing) {
    // Validate private analysis availability before making the irreversible lock.
    // Its contents and computed results remain server-only until the CAS succeeds.
    const { value: manifest } = await storedJson(bucket, REVIEW_KEYS.manifest, 1_000_000);
    summarizeReview(packet, next, manifest);
  }
  await writeState(bucket, current, next);
  return response(publicState(packet, next, false));
}
