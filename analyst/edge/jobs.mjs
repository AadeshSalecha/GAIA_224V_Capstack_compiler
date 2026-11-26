import { Store, AppError, id, prefix, isoNow, MAX_STORED_JSON_BYTES } from "./store.mjs";
import { callLlm } from "./llm.mjs";
import { rerankMatch } from "./rerank.mjs";

export async function computeFetch(
  env,
  path,
  { method = "POST", body, headers } = {},
) {
  if (
    !/^\/compute\/(health|extract|intake\/prompt|intake\/validate|match)(\?|$)/.test(
      path,
    )
  )
    throw new AppError("Unsupported compute operation.", 400);
  if (!env.INTERNAL)
    throw new AppError(
      "Document and matching compute is not configured.",
      503,
      "compute_unavailable",
    );
  const h = new Headers(headers);
  if (
    body !== undefined &&
    !(body instanceof ReadableStream) &&
    !(body instanceof ArrayBuffer) &&
    !ArrayBuffer.isView(body) &&
    !(body instanceof Blob)
  ) {
    h.set("Content-Type", "application/json");
    body = JSON.stringify(body);
  }
  const request = new Request("http://compute" + path, {
    method,
    headers: h,
    body: method === "GET" ? undefined : body,
  });
  try {
    return await env.INTERNAL.getByName(
      env.ANALYST_INSTANCE || "analyst-compute-v1",
    ).fetch(request);
  } catch {
    throw new AppError(
      "The compute service could not be reached. It may still be starting. Please retry.",
      503,
      "compute_unavailable",
    );
  }
}
export async function computeJson(env, path, options = {}) {
  const response = await computeFetch(env, path, options);
  let value;
  try {
    value = await response.json();
  } catch {
    throw new AppError(
      "The compute service returned an invalid response.",
      502,
      "compute_response",
    );
  }
  if (!response.ok) {
    const detail =
      typeof value.detail === "string"
        ? value.detail
        : "The compute operation could not finish.";
    throw new AppError(
      detail
        .replace(
          /postgres(?:ql)?:\/\/[^\s]+/gi,
          "[database connection redacted]",
        )
        .slice(0, 600),
      response.status,
      value.code || "compute_error",
    );
  }
  return value;
}
export const textHash = async (text) =>
  [
    ...new Uint8Array(
      await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)),
    ),
  ]
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
export const normalizePath = (path) =>
  String(path || "")
    .replace(/^deal\./, "")
    .replace(/\[(\d+)\]/g, ".$1");
function values(items) {
  return new Set(
    (items || []).map((x) =>
      typeof x === "string" ? x : x.value || x.term_id,
    ),
  );
}
export function validateDeal(input, vocab) {
  if (!input || typeof input !== "object" || Array.isArray(input))
    throw new AppError("Review and confirm a structured intake first.");
  const allowed = (kind, value) => {
    if (!values(vocab?.[kind]).has(value))
      throw new AppError(
        `Choose a recognized ${kind} value.`,
        400,
        "invalid_deal",
      );
    return value;
  };
  const deal = {
    name: String(input.name || "Opportunity").slice(0, 120),
    country: input.country ? allowed("geography", input.country) : null,
    sectors: [],
  };
  if (!Array.isArray(input.sectors) || input.sectors.length > 6)
    throw new AppError("Choose at most six asset types.");
  deal.sectors = [...new Set(input.sectors.map((x) => allowed("sector", x)))];
  if (
    !Array.isArray(input.slots) ||
    !input.slots.length ||
    input.slots.length > 6
  )
    throw new AppError("Provide between one and six financing slots.");
  const instruments = new Set();
  deal.slots = input.slots.map((slot) => {
    const instrument = allowed("instrument", slot.instrument);
    if (instruments.has(instrument))
      throw new AppError(
        "Each financing slot must have a distinct instrument.",
      );
    instruments.add(instrument);
    const out = { instrument };
    for (const [key, max] of [
      ["amount_usd", 1e10],
      ["tenor_years", 50],
    ])
      if (slot[key] !== null && slot[key] !== undefined && slot[key] !== "") {
        if (
          typeof slot[key] !== "number" ||
          !Number.isFinite(slot[key]) ||
          slot[key] <= 0 ||
          slot[key] > max
        )
          throw new AppError(`Enter a valid ${key.replaceAll("_", " ")}.`);
        out[key] = slot[key];
      }
    if (slot.currency) out.currency = allowed("currency", slot.currency);
    return out;
  });
  return deal;
}
export function flattenDeal(deal) {
  const out = { name: deal.name, country: deal.country, sectors: deal.sectors };
  for (const [i, s] of deal.slots.entries())
    for (const k of ["instrument", "amount_usd", "tenor_years", "currency"])
      out[`slots.${i}.${k}`] = s[k] ?? null;
  return out;
}
export function analystAnswers(intake, answers, previous = []) {
  if (!Array.isArray(answers) || answers.length > 20)
    throw new AppError("Too many clarification answers.");
  const questions = intake?.questions || [],
    result = [...previous];
  for (const answer of answers) {
    const question = questions.find(
      (q) => q.id === answer.question_id || q.id === answer.id,
    );
    if (!question)
      throw new AppError(
        "A clarification question changed. Reload the opportunity.",
        409,
        "stale_question",
      );
    const path = normalizePath(question.path);
    let value = answer.value;
    const text = String(
      answer.answer ??
        (typeof value === "string" ? value : JSON.stringify(value ?? "")),
    ).trim();
    if (!text || text.length > 5000)
      throw new AppError(
        "Clarification answers must contain at most5,000 characters.",
      );
    const message = { id: id(), text, confirmed_fields: {} };
    // Free-text explanations are evidence, not silent structured overrides.
    if (value !== undefined && path) message.confirmed_fields[path] = value;
    result.push(message);
  }
  if (result.length > 80)
    throw new AppError(
      "This opportunity has too many clarification turns. Start a new intake.",
    );
  return result;
}
export async function enqueueJob(env, store, op, kind, payload) {
  if (!env.ANALYST_JOBS)
    throw new AppError(
      "Background processing is not configured.",
      503,
      "queue_unavailable",
    );
  const job = await store.createJob(op, kind, payload);
  try {
    await env.ANALYST_JOBS.send({ job_id: job.id });
  } catch {
    await store.fail(
      job.id,
      "The processing queue is unavailable. Please retry.",
    );
    throw new AppError(
      "The processing queue is unavailable. Please retry.",
      503,
      "queue_unavailable",
    );
  }
  return job;
}
async function active(store, job) {
  const op = await store.get(job.opportunity_id);
  if (
    op.active_job !== job.id ||
    (job.lease_owner && !(await store.hasLease(job.id, job.lease_owner)))
  )
    throw new AppError("Job superseded; result discarded.", 409, "stale_job");
  return op;
}
function documentMeta(doc) {
  return {
    id: doc.id,
    name: doc.name,
    mime_type: doc.mime_type,
    size_bytes: doc.size_bytes,
    sha256: doc.sha256,
    text_sha256: doc.text_sha256,
    duplicate_of: doc.duplicate_of || null,
    kind: doc.kind,
    page_count: doc.pages?.length || 0,
    warnings: doc.warnings || [],
    archive_member: doc.archive_member || null,
    original_upload_id: doc.original_upload_id,
    original_upload_name: doc.original_upload_name,
    status: "ready",
  };
}
async function documents(store, op) {
  return Promise.all(
    (op.documents || [])
      .filter((d) => d.status === "ready")
      .map((d) => store.getJson(`${prefix(op.id)}documents/${d.id}.json`)),
  );
}
export async function processJob(
  env,
  jobId,
  { store = new Store(env), compute = computeJson, llm = callLlm } = {},
) {
  const startedAt = Date.now();
  let job = await store.job(jobId);
  if (["complete", "failed", "cancelled"].includes(job.status)) return;
  const initial = await store.get(job.opportunity_id);
  if (initial.last_completed_job === job.id) {
    await store.finish(job.id, "complete");
    return;
  }
  job = await store.claim(jobId);
  if (!job) {
    const current = await store.job(jobId);
    if (["complete", "failed", "cancelled"].includes(current.status)) return;
    if (
      current.attempts >= 3 &&
      !(await store.hasLease(jobId, current.lease_owner))
    ) {
      await store.fail(
        jobId,
        "Processing could not complete after three attempts. Please retry.",
      );
      return;
    }
    throw new AppError(
      "This job is already processing. Retry delivery after its lease.",
      503,
      "job_leased",
    );
  }
  const stage = (value) =>
    store.stage(job.id, value, "running", job.lease_owner);
  try {
    await active(store, job);
    const payload = await store.getJson(job.payload_key);
    if (job.kind === "extract") {
      const extracted = [];
      for (const upload of payload.uploads || []) {
        await active(store, job);
        await stage("extracting_documents");
        const file = await store.files.get(upload.key);
        if (!file)
          throw new AppError(
            "An uploaded file is missing. Please upload it again.",
            404,
          );
        const result = await compute(
          env,
          `/compute/extract?filename=${encodeURIComponent(upload.name)}`,
          {
            body: file.body,
            headers: {
              "Content-Type": upload.mime_type || "application/octet-stream",
            },
          },
        );
        if (!Array.isArray(result.documents))
          throw new AppError(
            "Document extraction did not return readable documents.",
            502,
          );
        const mappedIds = new Map(
          result.documents.map((candidate) => [candidate.id, id()]),
        );
        for (const candidate of result.documents) {
          if (extracted.length >= 100)
            throw new AppError("The upload contains too many documents.", 413);
          const doc = {
            ...candidate,
            id: mappedIds.get(candidate.id),
            duplicate_of:
              mappedIds.get(candidate.duplicate_of) ||
              candidate.duplicate_of ||
              null,
            original_upload_id: upload.id,
            original_upload_name: upload.name,
          };
          // Full extracted content is stored inR2, never in the D1 row.
          await store.putJson(
            `${prefix(job.opportunity_id)}documents/${doc.id}.json`,
            doc,
          );
          extracted.push(documentMeta(doc));
        }
      }
      await store.update(
        job.opportunity_id,
        (current) => {
          const known = new Set(
            (current.documents || []).map((d) => d.sha256).filter(Boolean),
          );
          for (const doc of extracted)
            if (!doc.sha256 || !known.has(doc.sha256)) {
              current.documents.push(doc);
              if (doc.sha256) known.add(doc.sha256);
            }
          if (current.documents.length > 100)
            throw new AppError(
              "An opportunity can hold at most100 extracted documents.",
              413,
            );
          current.uploads = [
            ...(current.uploads || []),
            ...(payload.uploads || []).map(({ key, ...u }) => u),
          ];
          current.status = "documents_ready";
          current.active_job = null;
          current.last_completed_job = job.id;
          return current;
        },
        { jobId: job.id, leaseOwner: job.lease_owner },
      );
    } else if (job.kind === "synthesize") {
      const op = await active(store, job),
        docs = await documents(store, op);
      const previousIntake = op.intake_key
        ? await store.getJson(op.intake_key)
        : null;
      if (
        !docs.some(
          (d) => d.text?.trim() || d.pages?.some((p) => p.text?.trim()),
        )
      )
        throw new AppError(
          "Add a readable document or paste text before synthesis.",
        );
      await stage("preparing_intake");
      const prompt = await compute(env, "/compute/intake/prompt", {
        body: {
          documents: docs,
          analyst_messages: payload.analyst_messages || [],
          previous_intake: previousIntake,
        },
      });
      if (!Array.isArray(prompt.messages) || !prompt.schema)
        throw new AppError("Intake preparation failed.", 502);
      await active(store, job);
      await stage("synthesizing_intake");
      const modelOutput = await llm(env, prompt.messages, prompt.schema);
      await active(store, job);
      await stage("checking_source_evidence");
      const intake = await compute(env, "/compute/intake/validate", {
        body: {
          documents: docs,
          analyst_messages: payload.analyst_messages || [],
          previous_intake: previousIntake,
          model_output: modelOutput,
        },
      });
      await active(store, job);
      const artifactId = `${job.id}-${job.lease_owner}`;
      const intakeKey = `${prefix(op.id)}intakes/${artifactId}.json`,
        messagesKey = `${prefix(op.id)}messages/${artifactId}.json`;
      await store.putJson(intakeKey, intake);
      await store.putJson(messagesKey, payload.analyst_messages || []);
      await store.update(
        op.id,
        (current) => {
          current.intake_key = intakeKey;
          current.messages_key = messagesKey;
          current.match_key = null;
          current.confirmed_version_id = null;
          current.status = "review_intake";
          current.active_job = null;
          current.last_completed_job = job.id;
          if (intake.deal?.name)
            current.title = String(intake.deal.name).slice(0, 120);
          return current;
        },
        { jobId: job.id, leaseOwner: job.lease_owner },
      );
    } else if (job.kind === "match") {
      const op = await active(store, job),
        version = (op.versions || []).find((v) => v.id === payload.version_id);
      if (!version)
        throw new AppError(
          "The confirmed intake version no longer exists.",
          409,
        );
      const confirmed = await store.getJson(version.key);
      await stage("refreshing_live_knowledge");
      let result = await compute(env, "/compute/match", {
        body: {
          deal: confirmed.deal,
          weights: payload.weights || undefined,
          force_refresh: !!payload.force_refresh,
        },
      });
      await active(store, job);
      result.intake_version_id = version.id;
      const originalResult = result;
      result = await rerankMatch(env, result, confirmed.deal, {
        llm,
        onStage: stage,
        assertActive: () => active(store, job),
        totalBudgetMs: Math.max(
          0,
          Math.min(360_000, 840_000 - (Date.now() - startedAt)),
        ),
      });
      await active(store, job);
      await stage("saving_results");
      const matchKey = `${prefix(op.id)}matches/${job.id}-${job.lease_owner}.json`;
      result.completed_at = isoNow();
      originalResult.completed_at = result.completed_at;
      // AI advice must not turn a valid core result into a storage failure.
      // Keep the small notice in D1 metadata when its quoted context will not fit R2.
      const aiRankingNotice = new TextEncoder().encode(JSON.stringify(result)).byteLength > MAX_STORED_JSON_BYTES
        ? {
            code: "AI_RANKING_STORAGE_BUDGET",
            message: "AI ranking evidence exceeded the storage limit; the original SQL/Z3 order is retained.",
          }
        : null;
      if (aiRankingNotice) result = originalResult;
      await store.putJson(matchKey, result);
      await store.update(
        op.id,
        (current) => {
          current.match_key = matchKey;
          current.ai_ranking_notice = aiRankingNotice;
          current.status = "results_ready";
          current.active_job = null;
          current.last_completed_job = job.id;
          return current;
        },
        { jobId: job.id, leaseOwner: job.lease_owner },
      );
    } else throw new AppError("Unknown processing task.");
    await store.finish(job.id, "complete", null, job.lease_owner);
  } catch (error) {
    if (
      error instanceof AppError &&
      ["stale_job", "not_found"].includes(error.code)
    ) {
      if (error.code === "not_found") await store.remove(job.opportunity_id);
      await store.finish(job.id, "cancelled", null, job.lease_owner);
      return;
    }
    const transient =
      (error instanceof AppError &&
        (error.status === 429 || error.status >= 500)) ||
      error?.retryable === true;
    if (transient && job.attempts < 3) {
      await store.release(job.id, job.lease_owner);
      throw error;
    }
    const message =
      error instanceof AppError
        ? error.message
        : error?.name === "LlmError"
          ? error.message
          : "Processing could not finish. Please retry.";
    await store.fail(job.id, message.slice(0, 600), job.lease_owner);
  }
}
