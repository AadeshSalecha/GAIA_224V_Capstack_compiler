/** Frozen, identity-masked human rationale preference study. Authorization runs first.
 * R2 CAS follows https://developers.cloudflare.com/r2/api/workers/workers-api-reference/:
 * conditional put returns null on a failed precondition; writes are strongly consistent.
 * No model, source knowledge writes, or grading-key access occurs here.
 */
import { AppError } from "./store.mjs";

export const REVIEW_KEYS = Object.freeze({
  reviewer: "human-review/v3/reviewer.json",
  manifest: "human-review/v3/manifest.json",
  state: "human-review/v3/state.json",
});
export const REVIEW_STUDY_ID = "human-rationale-preference-v3";
export const REVIEW_PROTOCOL_VERSION = "3.0";
const MAX_REQUEST_BYTES = 500_000;
const HEADERS = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
};
const OPTIONS = ["A", "B", "C"];
const RATING_KEYS = new Set(["ranking", "skipped", "none_useful", "notes", "selection"]);
const ITEM_KEYS = new Set(["id", "brief_name", "brief", "slot", "provider", "options"]);
const SELECTION_MODES = new Set(["strict", "top_tie", "bottom_tie", "all_tied"]);
const ARCHIVES = Object.freeze({
  "/api/review/archives/v1/export": { version: "v1", study_id: "human-rationale-224v-v1", protocol_version: "1.0" },
  "/api/review/archives/v2/export": { version: "v2", study_id: "human-rationale-224v-compact-v2", protocol_version: "2.0" },
});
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
      value.items.length !== value.study.total || value.items.length !== 23 ||
      value.study.id !== REVIEW_STUDY_ID || value.study.protocol_version !== REVIEW_PROTOCOL_VERSION ||
      value.study.unique_count !== 23 || value.study.repeat_count !== 0 ||
      ["method_labels", "methods", "manifest", "mapping"].some((key) => Object.hasOwn(value.study, key)) ||
      typeof value.study.source_hash !== "string" || !value.study.source_hash ||
      new Set(value.items.map((item) => item?.id)).size !== 23 ||
      value.items.some((item) => !object(item) || typeof item.id !== "string" || !/^[A-Za-z0-9_-]{1,100}$/.test(item.id) ||
        Object.keys(item).some((key) => !ITEM_KEYS.has(key)) ||
        ["brief_name", "brief", "slot", "provider"].some((key) => typeof item[key] !== "string" || !item[key]) ||
        !Array.isArray(item.options) || item.options.length !== 3 ||
        new Set(item.options.map((option) => option?.id)).size !== 3 ||
        item.options.some((option) => !object(option) || !OPTIONS.includes(option.id) ||
          typeof option.rationale !== "string" || !option.rationale ||
          Object.keys(option).some((key) => !["id", "rationale"].includes(key)))))
    fail("The frozen review packet is invalid.", 503, "review_storage_error");
  return value;
}

function initialState(study) {
  return {
    study_id: study.id,
    protocol_version: study.protocol_version,
    source_hash: study.source_hash,
    ratings: {}, revision: 0, locked: false,
    finalized_at: null, updated_at: null,
  };
}

function validRevision(revision) {
  if (!Number.isSafeInteger(revision) || revision < 0)
    fail("A valid saved revision is required.");
}

function validateSelection(selection) {
  if (!object(selection) || Object.keys(selection).length !== 3 ||
      !["mode", "best", "worst"].every((key) => Object.hasOwn(selection, key)) ||
      !SELECTION_MODES.has(selection.mode) ||
      (selection.best !== null && !OPTIONS.includes(selection.best)) ||
      (selection.worst !== null && !OPTIONS.includes(selection.worst)))
    fail("Invalid saved preference selection.");
  const { mode, best, worst } = selection;
  if ((mode === "strict" && best !== null && best === worst) ||
      (mode === "top_tie" && best !== null) ||
      (mode === "bottom_tie" && worst !== null) ||
      (mode === "all_tied" && (best !== null || worst !== null)))
    fail("The preference selection does not match its explicit tie mode.");
  let expected = null;
  if (mode === "strict" && best !== null && worst !== null)
    expected = [[best], [OPTIONS.find((option) => option !== best && option !== worst)], [worst]];
  else if (mode === "top_tie" && worst !== null)
    expected = [OPTIONS.filter((option) => option !== worst), [worst]];
  else if (mode === "bottom_tie" && best !== null)
    expected = [[best], OPTIONS.filter((option) => option !== best)];
  else if (mode === "all_tied") expected = [[...OPTIONS]];
  return expected;
}

const normalizedRanking = (ranking) => JSON.stringify(ranking.map((tier) => [...tier].sort()));

function validateRatings(ratings, items, complete = false) {
  if (!object(ratings) || Object.keys(ratings).length > items.length)
    fail("Ratings must be an object containing only this study's items.");
  const ids = new Set(items.map((item) => item.id));
  const clean = Object.create(null);
  for (const [id, rating] of Object.entries(ratings)) {
    if (!ids.has(id) || !object(rating) || Object.keys(rating).some((key) => !RATING_KEYS.has(key)))
      fail("A rating contains an unknown item or field.");
    const r = {
      ranking: rating.ranking ?? null,
      skipped: rating.skipped === undefined ? false : rating.skipped,
      none_useful: rating.none_useful === undefined ? false : rating.none_useful,
      notes: rating.notes === undefined ? "" : rating.notes,
    };
    if (typeof r.skipped !== "boolean" || typeof r.none_useful !== "boolean" ||
        typeof r.notes !== "string" || r.notes.length > 3000)
      fail("A rating is outside the review rubric or note limit.");
    if (r.ranking !== null) {
      if (!Array.isArray(r.ranking) || r.ranking.length < 1 || r.ranking.length > 3 ||
          r.ranking.some((tier) => !Array.isArray(tier) || tier.length < 1 || tier.length > 3 || tier.some((option) => !OPTIONS.includes(option))))
        fail("A preference ranking needs nonempty ordered tiers containing A, B and C exactly once.");
      const flat = r.ranking.flat();
      if (flat.length !== 3 || new Set(flat).size !== 3)
        fail("A preference ranking must contain A, B and C exactly once.");
      r.ranking = r.ranking.map((tier) => [...tier]);
    }
    if (r.skipped && (r.ranking !== null || r.none_useful))
      fail("A skipped comparison cannot also contain a ranking or a none-useful judgment.");
    if (r.none_useful && r.ranking === null)
      fail("Complete the relative preference ranking before marking none useful.");
    if (Object.hasOwn(rating, "selection")) {
      r.selection = rating.selection;
      if (r.selection !== null) {
        const expected = validateSelection(r.selection);
        if (r.skipped) fail("Clear the partial preference selection when skipping a comparison.");
        if (r.ranking !== null && (expected === null || normalizedRanking(expected) !== normalizedRanking(r.ranking)))
          fail("The saved selection and submitted ranking disagree.");
        r.selection = { ...r.selection };
      }
    }
    clean[id] = r;
  }
  if (complete && items.some(({ id }) => {
    const r = clean[id];
    return !r || (r.ranking === null && !r.skipped);
  })) fail("Rank, tie or explicitly skip all 23 comparisons before locking your ratings.", 400, "review_incomplete");
  return clean;
}

async function savedState(bucket, packet) {
  const saved = await storedJson(bucket, REVIEW_KEYS.state, MAX_REQUEST_BYTES, true);
  if (!saved.value) return { value: initialState(packet.study), etag: null };
  const value = saved.value;
  if (value.study_id !== packet.study.id || value.protocol_version !== packet.study.protocol_version ||
      value.source_hash !== packet.study.source_hash ||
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
    study_id: packet.study.id,
    protocol_version: packet.study.protocol_version,
    ...(includeItems ? { items: packet.items } : {}),
    ratings: state.ratings,
    revision: state.revision,
    locked: state.locked,
    finalized_at: state.finalized_at,
    updated_at: state.updated_at,
    source_hash: state.source_hash,
  };
}

async function archiveExport(bucket, archive) {
  const base = `human-review/${archive.version}/`;
  const { value: state } = await storedJson(bucket, base + "state.json", MAX_REQUEST_BYTES, true);
  if (!state) fail(`No saved ratings exist for archived review ${archive.version}.`, 404, "review_archive_not_found");
  const { value: packet } = await storedJson(bucket, base + "reviewer.json", 12_000_000);
  const study = packet?.study;
  if (!object(study) || study.id !== archive.study_id || study.protocol_version !== archive.protocol_version ||
      state.study_id !== study.id || state.source_hash !== study.source_hash ||
      (state.protocol_version !== undefined && state.protocol_version !== archive.protocol_version) ||
      !object(state.ratings) || !Number.isSafeInteger(state.revision) || state.revision < 1 || typeof state.locked !== "boolean")
    fail("The archived review snapshot could not be verified.", 503, "review_storage_error");
  // Preserve original rating fields verbatim. Never reinterpret them as preferences.
  return response({
    archive_version: archive.version, read_only: true, study,
    study_id: study.id, protocol_version: archive.protocol_version,
    source_hash: state.source_hash, ratings: state.ratings,
    revision: state.revision, locked: state.locked,
    finalized_at: state.finalized_at ?? null, updated_at: state.updated_at ?? null,
  }, 200, { "Content-Disposition": `attachment; filename="human-review-${archive.version}-ratings.json"` });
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
  const methodNames = object(manifest.method_labels) ? Object.keys(manifest.method_labels) : [];
  if (methodNames.length !== 3 || methodNames.some((method) => typeof manifest.method_labels[method] !== "string" || !manifest.method_labels[method]))
    fail("The private mapping needs the three prespecified method labels.", 503, "review_storage_error");
  const items = rows.map((row) => ({ ...row }));
  if (items.some((row) => typeof row.brief !== "string" || !row.brief ||
      typeof row.slot !== "string" || !row.slot || typeof row.provider_key !== "string" || !row.provider_key ||
      row.repeat_of || row.is_repeat || !object(row.options) ||
      Object.keys(row.options).length !== 3 || !OPTIONS.every((option) => Object.hasOwn(row.options, option)) ||
      new Set(Object.values(row.options)).size !== 3 ||
      Object.values(row.options).some((method) => !methodNames.includes(method)) ||
      !object(row.original_ranks) || Object.keys(row.original_ranks).length !== 3 ||
      methodNames.some((method) => !Number.isInteger(row.original_ranks[method]) || row.original_ranks[method] < 1 || row.original_ranks[method] > 8)))
    fail("The private analysis mapping is invalid.", 503, "review_storage_error");
  return { ...manifest, items };
}

/** Average occupied positions for ties; divide first-choice credit within the top tier. */
function preferenceScores(ranking) {
  const result = {};
  let position = 1;
  for (const tier of ranking) {
    const rank = position + (tier.length - 1) / 2;
    for (const option of tier) result[option] = {
      first_choice_share: position === 1 ? 1 / tier.length : 0,
      mean_rank: rank,
    };
    position += tier.length;
  }
  return result;
}

/** Equal weight per provider within slot, per slot within brief, then per covered brief. */
export function summarizeReview(packet, state, rawManifest) {
  validateRatings(state.ratings, packet.items, true);
  const manifest = normalizedManifest(rawManifest, packet);
  const rows = manifest.items;
  const briefNames = [...new Set(rows.map((row) => row.brief))];
  const slotKeys = new Set(rows.map((row) => JSON.stringify([row.brief, row.slot])));
  const tripletKeys = new Set(rows.map((row) => JSON.stringify([row.brief, row.slot, row.provider_key])));
  if (rows.length !== 23 || briefNames.length !== 7 || slotKeys.size !== 9 || tripletKeys.size !== 23)
    fail("The frozen sampling counts do not match the review protocol.", 503, "review_storage_error");
  const publicItems = new Map(packet.items.map((item) => [item.id, item]));
  const scored = new Map(rows.filter((row) => !state.ratings[row.id].skipped).map((row) => [row.id, preferenceScores(state.ratings[row.id].ranking)]));
  const methods = Object.entries(manifest.method_labels).map(([method, label]) => {
    const briefs = briefNames.map((brief) => {
      const br = rows.filter((row) => row.brief === brief);
      const slots = [...new Set(br.map((row) => String(row.slot)))].map((slot) => {
        const sr = br.filter((row) => String(row.slot) === slot);
        const scores = sr.filter((row) => scored.has(row.id)).map((row) => {
          const option = OPTIONS.find((option) => row.options[option] === method);
          return scored.get(row.id)[option];
        });
        return {
          slot,
          first_choice_share: mean(scores.map((score) => score.first_choice_share)),
          mean_rank: mean(scores.map((score) => score.mean_rank)),
          ranked_count: scores.length,
          skipped_count: sr.length - scores.length,
          total_count: sr.length,
        };
      });
      return {
        brief_name: publicItems.get(br[0].id).brief_name,
        brief_id: brief,
        first_choice_share: mean(slots.map((slot) => slot.first_choice_share)),
        mean_rank: mean(slots.map((slot) => slot.mean_rank)),
        ranked_count: slots.reduce((sum, slot) => sum + slot.ranked_count, 0),
        skipped_count: slots.reduce((sum, slot) => sum + slot.skipped_count, 0),
        total_count: br.length,
        slots,
      };
    });
    return {
      method, label,
      n_comparisons: scored.size,
      first_choice_share: mean(briefs.map((brief) => brief.first_choice_share)),
      mean_rank: mean(briefs.map((brief) => brief.mean_rank)),
      ranked_brief_count: briefs.filter((brief) => brief.ranked_count > 0).length,
      ranked_slot_count: briefs.reduce((sum, brief) => sum + brief.slots.filter((slot) => slot.ranked_count > 0).length, 0),
      briefs,
    };
  });
  return {
    study: packet.study,
    finalized_at: state.finalized_at,
    methods,
    counts: {
      total: rows.length,
      ranked: scored.size,
      skipped: rows.length - scored.size,
      tied: rows.filter((row) => !state.ratings[row.id].skipped && state.ratings[row.id].ranking.some((tier) => tier.length > 1)).length,
      none_useful: rows.filter((row) => state.ratings[row.id].none_useful).length,
    },
    limitations: [
      "Single-author, identity-masked rationale preference among shared recommendations; the author may recognize system style and has prior exposure to some rationales.",
      "Preference measures neither grounding nor factual accuracy, full provider-ranking quality, or human nDCG.",
      "The shared top-eight recommendation subset may favor familiar or well-documented providers and does not represent every recommendation.",
      "The three original writers received different evidence contexts; matching provider, opportunity and financing slot does not isolate a writing-only causal effect.",
      "First-choice ties split one vote equally. Tied preference ranks average their occupied positions. None useful is an independent flag and does not change a relative ranking.",
      "Scores average providers within slots, slots within briefs, then equally across briefs with ranked comparisons. Skips are excluded, coverage is shown, and all-skipped metrics are null.",
      "There are 23 matched comparisons spanning seven briefs and nine financing slots, not 69 independent observations. Results are descriptive; no inter-rater reliability or significance claim is established.",
    ],
  };
}

export async function handleReview(request, env) {
  const path = new URL(request.url).pathname;
  if (!/^\/api\/review(?:\/|$)/.test(path)) return null;
  const allowed = { "/api/review": ["GET", "PUT"], "/api/review/finalize": ["POST"], "/api/review/results": ["GET"], "/api/review/export": ["GET"], ...Object.fromEntries(Object.keys(ARCHIVES).map((path) => [path, ["GET"]])) };
  if (!Object.hasOwn(allowed, path)) return response({ detail: "Review route not found." }, 404);
  if (!allowed[path].includes(request.method)) return response({ detail: "Method not allowed." }, 405, { Allow: allowed[path].join(", ") });
  const bucket = env.ANALYST_FILES;
  if (!bucket) fail("Private review storage is not configured.", 503, "review_unavailable");
  if (Object.hasOwn(ARCHIVES, path)) return archiveExport(bucket, ARCHIVES[path]);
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
  // Explicit binding prevents previously opened v1/v2 tabs from overwriting v3.
  // Legacy objects are accessed only by their fixed, read-only archive routes.
  if (input.study_id !== packet.study.id || input.protocol_version !== packet.study.protocol_version)
    fail("This review screen uses an older study or rubric. Download your draft, then reload the current review.", 409, "review_protocol_changed");
  const inputKeys = path === "/api/review/finalize" ? new Set(["study_id", "protocol_version", "revision"]) : new Set(["study_id", "protocol_version", "revision", "ratings"]);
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
