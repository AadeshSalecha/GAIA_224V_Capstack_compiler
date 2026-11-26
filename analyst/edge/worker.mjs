import { DurableObject } from "cloudflare:workers";
import { authorize } from "../../demo/internal/auth.mjs";
import assets from "./assets.mjs";
import { handleReview } from "./review.mjs";
import {
  Store,
  AppError,
  id,
  prefix,
  isoNow,
  LEASE_SECONDS,
} from "./store.mjs";
import {
  computeJson,
  processJob,
  enqueueJob,
  validateDeal,
  flattenDeal,
  analystAnswers,
  normalizePath,
} from "./jobs.mjs";
import { llmStatus } from "./llm.mjs";

export const LIMITS = {
  file_bytes: 25 * 1024 * 1024,
  request_bytes: 32 * 1024 * 1024,
  files_per_upload: 12,
  documents_per_opportunity: 100,
  text_characters: 200000,
};
const PRIVATE_HEADERS = {
  "Cache-Control": "no-store",
  "X-Robots-Tag": "noindex",
  "X-Content-Type-Options": "nosniff",
  "Referrer-Policy": "no-referrer",
  "X-Frame-Options": "DENY",
};
const json = (value, status = 200) =>
  Response.json(value, { status, headers: PRIVATE_HEADERS });
const safeName = (name) =>
  String(name || "document")
    .replace(/[\r\n\x00-\x1f]/g, " ")
    .slice(0, 240);
export async function boundedBytes(request, limit) {
  const declared = Number(request.headers.get("Content-Length") || 0);
  if (declared > limit)
    throw new AppError(
      "Upload exceeds the workspace size limit.",
      413,
      "size_limit",
    );
  const reader = request.body?.getReader();
  if (!reader) return new Uint8Array();
  const chunks = [];
  let count = 0;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    count += value.byteLength;
    if (count > limit) {
      await reader.cancel();
      throw new AppError(
        "Request exceeds the workspace size limit.",
        413,
        "size_limit",
      );
    }
    chunks.push(value);
  }
  const body = new Uint8Array(count);
  let offset = 0;
  for (const chunk of chunks) {
    body.set(chunk, offset);
    offset += chunk.byteLength;
  }
  return body;
}
async function inputJson(request) {
  if (!request.headers.get("Content-Type")?.startsWith("application/json"))
    throw new AppError("JSON is required.", 415);
  const bytes = await boundedBytes(request, 1024 * 1024);
  try {
    const value = JSON.parse(new TextDecoder().decode(bytes) || "{}");
    if (!value || typeof value !== "object" || Array.isArray(value))
      throw new Error("object required");
    return value;
  } catch {
    throw new AppError("The request is not valid JSON.");
  }
}
function writeOrigin(request) {
  const origin = request.headers.get("Origin");
  if (origin && origin !== new URL(request.url).origin)
    throw new AppError("Origin not allowed.", 403, "origin_not_allowed");
}
async function idle(store, op) {
  const state = await store.get(op);
  if (state.active_job)
    throw new AppError(
      "Another task is running for this opportunity.",
      409,
      "job_active",
    );
  return state;
}
function storedKey(op, type, name) {
  return `${prefix(op)}${type}/${name}`;
}
function publicJob(job) {
  const { payload_key, lease_owner, lease_until, ...safe } = job;
  return safe;
}
async function workspaceConfig(env) {
  const llm = llmStatus(env);
  let health = {},
    computeError = null,
    walkthrough = false;
  try {
    health = await computeJson(env, "/compute/health", { method: "GET" });
  } catch (error) {
    computeError =
      error instanceof AppError
        ? error.message
        : "Compute is starting. Please retry shortly.";
  }
  try {
    walkthrough = !!(await env.ANALYST_FILES?.head("help/walkthrough.mp4"));
  } catch {}
  return {
    llm_configured: llm.configured,
    llm,
    knowledge_configured: !!health.knowledge_configured,
    compute_ready: !!health.ready,
    compute_error: computeError,
    upload_limits: LIMITS,
    retention_days: 30,
    capabilities: {
      documents: true,
      clarifications: true,
      live_matching: true,
      delete_opportunities: true,
      private_walkthrough: walkthrough,
      formats: ["pdf", "docx", "xlsx", "txt", "zip"],
    },
    vocab: health.vocab || health.options || {},
    taxonomy_source: health.taxonomy_source || null,
    knowledge: health.knowledge || null,
  };
}
export async function handleApi(request, env) {
  const url = new URL(request.url),
    path = url.pathname,
    method = request.method;
  if (method === "GET" && path === "/api/workspace/config")
    return json(await workspaceConfig(env));
  if (method === "GET" && path === "/api/options") {
    const health = await computeJson(env, "/compute/health", { method: "GET" });
    return json(health.vocab || health.options || {});
  }
  const store = new Store(env);
  if (path === "/api/opportunities") {
    if (method === "GET") return json({ items: await store.list() });
    if (method === "POST") {
      const body = await inputJson(request);
      return json(await store.full(await store.create(body.title)), 201);
    }
  }
  const jobPath = path.match(/^\/api\/jobs\/([^/]+)$/);
  if (method === "GET" && jobPath)
    return json(publicJob(await store.job(jobPath[1])));
  const route = path.match(/^\/api\/opportunities\/([^/]+)(?:\/(.*))?$/);
  if (!route) throw new AppError("Not found.", 404, "not_found");
  const op = route[1],
    suffix = route[2] || "";
  if (!suffix) {
    if (method === "GET") return json(await store.full(op));
    if (method === "DELETE") {
      await store.remove(op);
      return json({ deleted: true });
    }
  }
  if (method === "POST" && suffix === "documents") {
    await idle(store, op);
    if (!request.headers.get("Content-Type")?.startsWith("multipart/form-data"))
      throw new AppError("Upload files as multipart form data.", 415);
    const bytes = await boundedBytes(request, LIMITS.request_bytes);
    let form;
    try {
      form = await new Request(request.url, {
        method: "POST",
        headers: { "Content-Type": request.headers.get("Content-Type") },
        body: bytes,
      }).formData();
    } catch {
      throw new AppError("The file upload could not be read.");
    }
    const files = form.getAll("files");
    if (!files.length || files.length > LIMITS.files_per_upload)
      throw new AppError(
        `Upload between one and${LIMITS.files_per_upload} files.`,
      );
    const uploads = [];
    try {
      for (const file of files) {
        if (typeof file === "string" || !file.stream || !file.name)
          throw new AppError("Choose actual files to upload.");
        if (!file.size || file.size > LIMITS.file_bytes)
          throw new AppError(
            `Each file must be non-empty and no larger than25MB.`,
            413,
          );
        const upload = {
          id: id(),
          name: safeName(file.name),
          size_bytes: file.size,
          mime_type: file.type || "application/octet-stream",
        };
        upload.key = storedKey(op, "uploads", upload.id);
        await store.files.put(upload.key, file.stream(), {
          httpMetadata: { contentType: upload.mime_type },
        });
        uploads.push(upload);
      }
      const job = await enqueueJob(env, store, op, "extract", { uploads });
      const state = await store.full(op);
      state.job_id = job.id;
      return json(state, 202);
    } catch (error) {
      if (uploads.length) await store.files.delete(uploads.map((u) => u.key));
      throw error;
    }
  }
  if (method === "POST" && suffix === "text") {
    await idle(store, op);
    const body = await inputJson(request),
      text = String(body.text || "").trim();
    if (!text || text.length > LIMITS.text_characters)
      throw new AppError("Paste between one and200,000 characters.");
    const upload = {
      id: id(),
      name: safeName(body.name || "Pasted opportunity notes.txt"),
      mime_type: "text/plain",
      size_bytes: new TextEncoder().encode(text).byteLength,
    };
    if (!upload.name.toLowerCase().endsWith(".txt")) upload.name += ".txt";
    upload.key = storedKey(op, "uploads", upload.id);
    try {
      await store.files.put(upload.key, text, {
        httpMetadata: { contentType: "text/plain; charset=utf-8" },
      });
      const job = await enqueueJob(env, store, op, "extract", {
        uploads: [upload],
      });
      const result = await store.full(op);
      result.job_id = job.id;
      return json(result, 202);
    } catch (error) {
      await store.files.delete(upload.key);
      throw error;
    }
  }
  if (method === "POST" && suffix === "synthesize") {
    const state = await idle(store, op),
      body = await inputJson(request);
    const status = llmStatus(env);
    if (!status.configured)
      throw new AppError(
        "The intake model is not configured. Ask the workspace administrator to configure its provider, model and credential.",
        503,
        "llm_unavailable",
      );
    const previous = state.messages_key
      ? await store.getJson(state.messages_key)
      : [];
    let messages = previous;
    if (body.answers?.length) {
      const intake = state.intake_key
        ? await store.getJson(state.intake_key)
        : null;
      messages = analystAnswers(intake, body.answers, previous);
    }
    const job = await enqueueJob(env, store, op, "synthesize", {
      analyst_messages: messages,
    });
    return json({ job_id: job.id, opportunity_id: op }, 202);
  }
  if (method === "POST" && suffix === "confirm") {
    const state = await idle(store, op),
      body = await inputJson(request);
    if (!state.intake_key)
      throw new AppError(
        "Synthesize and review an intake before confirming it.",
        409,
      );
    const health = await computeJson(env, "/compute/health", { method: "GET" }),
      deal = validateDeal(body.deal, health.vocab || health.options);
    const intake = await store.getJson(state.intake_key),
      old = flattenDeal(intake.deal || { slots: [] }),
      now = flattenDeal(deal),
      overrides = {};
    for (const path of new Set([...Object.keys(old), ...Object.keys(now)])) {
      const value = now[path] ?? null;
      if (JSON.stringify(old[path] ?? null) !== JSON.stringify(value))
        overrides[path] = value;
    }
    const confirmation = {
      id: id(),
      text: Object.entries(now)
        .map(([path, value]) => `${path}: ${JSON.stringify(value)}`)
        .join("\n"),
      confirmed_fields: now,
    };
    const previousMessages = state.messages_key
      ? await store.getJson(state.messages_key)
      : [];
    // Confirmation replaces previous structured choices; keep their discussion but
    // do not let a removed or reordered financing slot reappear on resynthesis.
    const messages = [
      ...previousMessages.map((message) => ({
        ...message,
        confirmed_fields: {},
      })),
      confirmation,
    ];
    if (messages.length > 80)
      throw new AppError(
        "This opportunity has too many clarification turns. Start a new intake.",
      );
    const vocabulary = health.vocab || health.options || {};
    const label = (kind, value) => {
      const item = (vocabulary[kind] || []).find(
        (item) =>
          (typeof item === "string" ? item : item.value || item.term_id) ===
          value,
      );
      return typeof item === "string" ? item : item?.label || value;
    };
    const slotSummary = deal.slots
      .map((slot) =>
        [
          label("instrument", slot.instrument),
          slot.amount_usd
            ? `USD ${slot.amount_usd.toLocaleString("en-US")}`
            : null,
          slot.tenor_years ? `${slot.tenor_years} years` : null,
          slot.currency ? label("currency", slot.currency) : null,
        ]
          .filter(Boolean)
          .join(", "),
      )
      .join("; ");
    const confirmed = {
      ...intake,
      deal,
      summary: [
        deal.name,
        deal.country ? label("geography", deal.country) : null,
        deal.sectors.map((sector) => label("sector", sector)).join(", "),
        slotSummary,
      ]
        .filter(Boolean)
        .join(". "),
      confirmed_at: isoNow(),
      confirmation_source: "analyst",
      analyst_confirmation_id: confirmation.id,
      analyst_overrides: overrides,
    };
    const priorFields = new Map(
      (intake.fields || []).map((field) => [normalizePath(field.path), field]),
    );
    confirmed.fields = Object.entries(now).map(([path, value]) => {
      const field = priorFields.get(path);
      if (field && !Object.hasOwn(overrides, path)) return { ...field, path };
      return {
        path,
        label: field?.label || path,
        value,
        state: "analyst_confirmed",
        confidence: null,
        evidence: [],
        note: "Explicitly confirmed by the analyst.",
      };
    });
    confirmed.conflicts = (intake.conflicts || []).filter(
      (conflict) => !Object.hasOwn(overrides, normalizePath(conflict.path)),
    );
    confirmed.questions = (intake.questions || []).filter((question) => {
      const path = normalizePath(question.path);
      return (
        Object.hasOwn(now, path) &&
        (now[path] === null || (Array.isArray(now[path]) && !now[path].length))
      );
    });
    confirmed.question_batch = confirmed.questions.slice(0, 3);
    const version = {
      id: id(),
      created_at: isoNow(),
      summary: deal.name,
      confirmed: true,
    };
    version.key = storedKey(op, "versions", version.id + ".json");
    const messagesKey = storedKey(op, "messages", version.id + ".json");
    try {
      await store.putJson(version.key, confirmed);
      await store.putJson(messagesKey, messages);
      await store.update(op, (current) => {
        if (current.active_job)
          throw new AppError("Another task started while saving.", 409);
        if (current.versions.length >= 50)
          throw new AppError(
            "This opportunity already has50 versions. Start a new opportunity.",
          );
        current.versions.push(version);
        current.intake_key = version.key;
        current.messages_key = messagesKey;
        current.confirmed_version_id = version.id;
        current.match_key = null;
        current.status = "intake_confirmed";
        current.title = deal.name;
        return current;
      });
    } catch (error) {
      await store.files.delete([version.key, messagesKey]);
      throw error;
    }
    return json(await store.full(op));
  }
  if (method === "POST" && suffix === "match") {
    const state = await idle(store, op),
      body = await inputJson(request),
      versionId = body.version_id || state.confirmed_version_id;
    if (!(state.versions || []).some((v) => v.id === versionId && v.confirmed))
      throw new AppError("Confirm an intake before running the match.", 409);
    if (body.weights) {
      if (typeof body.weights !== "object" || Array.isArray(body.weights))
        throw new AppError("Invalid evidence weights.");
      for (const [key, value] of Object.entries(body.weights))
        if (
          ![
            "geography",
            "sector",
            "instrument",
            "ticket_usd",
            "tenor_years",
            "currency",
            "deal_count",
          ].includes(key) ||
          typeof value !== "number" ||
          !Number.isFinite(value) ||
          value < 0 ||
          value > 20
        )
          throw new AppError(
            "Evidence weights must be recognized values between0 and20.",
          );
    }
    const job = await enqueueJob(env, store, op, "match", {
      version_id: versionId,
      weights: body.weights,
      force_refresh: !!body.force_refresh,
    });
    return json({ job_id: job.id, opportunity_id: op }, 202);
  }
  const versionPath = suffix.match(/^versions\/([^/]+)$/);
  if (method === "GET" && versionPath) {
    const state = await store.get(op),
      version = (state.versions || []).find((v) => v.id === versionPath[1]);
    if (!version) throw new AppError("Version not found.", 404);
    return json(await store.getJson(version.key));
  }
  const documentPath = suffix.match(/^documents\/([^/]+)(\/text)?$/);
  if (method === "GET" && documentPath) {
    const state = await store.get(op),
      doc = state.documents.find((d) => d.id === documentPath[1]);
    if (!doc) throw new AppError("Document not found.", 404);
    if (documentPath[2])
      return json(
        await store.getJson(storedKey(op, "documents", doc.id + ".json")),
      );
    const file = await store.files.get(
      storedKey(op, "uploads", doc.original_upload_id),
    );
    if (!file) throw new AppError("Original upload not found.", 404);
    const filename = safeName(doc.original_upload_name || doc.name).replaceAll(
      '"',
      "_",
    );
    return new Response(file.body, {
      headers: {
        ...PRIVATE_HEADERS,
        "Content-Type": "application/octet-stream",
        "Content-Disposition": `attachment; filename="${filename.replace(/[^\x20-\x7e]/g, "_")}"`,
        "Content-Length": String(file.size),
        "X-Original-Archive": doc.archive_member ? "1" : "0",
      },
    });
  }
  throw new AppError("Not found.", 404, "not_found");
}
async function video(request, env) {
  const rangeRequested = request.headers.has("Range");
  const object = await env.ANALYST_FILES?.get(
    "help/walkthrough.mp4",
    rangeRequested
      ? {
          range: request.headers,
        }
      : undefined,
  );
  if (!object)
    throw new AppError(
      "The walkthrough has not been published yet.",
      404,
      "video_missing",
    );
  const headers = new Headers({
    ...PRIVATE_HEADERS,
    "Content-Type": "video/mp4",
    "Accept-Ranges": "bytes",
  });
  headers.set("ETag", object.httpEtag);
  if (rangeRequested && object.range) {
    const start = object.range.offset || 0,
      end = start + (object.range.length || object.size) - 1;
    headers.set("Content-Range", `bytes ${start}-${end}/${object.size}`);
    headers.set("Content-Length", String(end - start + 1));
    return new Response(object.body, { status: 206, headers });
  }
  headers.set("Content-Length", String(object.size));
  return new Response(object.body, { headers });
}
export function createHandler({
  authorizeRequest = authorize,
  assetMap = assets,
} = {}) {
  return async (request, env) => {
    if (!(await authorizeRequest(request, env)))
      return new Response("Unauthorized", {
        status: 401,
        headers: PRIVATE_HEADERS,
      });
    try {
      if (["POST", "PUT", "PATCH", "DELETE"].includes(request.method))
        writeOrigin(request);
      const path = new URL(request.url).pathname;
      if (request.method === "GET" && Object.hasOwn(assetMap, path)) {
        const [body, type] = assetMap[path];
        return new Response(body, {
          headers: { ...PRIVATE_HEADERS, "Content-Type": type },
        });
      }
      if (
        request.method === "GET" &&
        (path === "/api/walkthrough/video" || path === "/help/walkthrough.mp4")
      )
        return await video(request, env);
      if (request.method === "GET" && path === "/help/walkthrough")
        return new Response(
          '<!doctype html><meta name="viewport" content="width=device-width"><title>Analyst walkthrough</title><body style="margin:0;background:#0B2A33;color:white;font-family:sans-serif;padding:24px"><a href="/" style="color:#14CDB8">Back to workspace</a><h1>Analyst walkthrough</h1><video controls style="width:100%;max-height:80vh" src="/api/walkthrough/video"></video>',
          {
            headers: {
              ...PRIVATE_HEADERS,
              "Content-Type": "text/html; charset=utf-8",
            },
          },
        );
      if (path === "/api/review" || path.startsWith("/api/review/"))
        return await handleReview(request, env);
      return await handleApi(request, env);
    } catch (error) {
      if (error instanceof AppError)
        return json({ detail: error.message, code: error.code }, error.status);
      console.error(
        JSON.stringify({
          event: "analyst_request_failed",
          kind: error?.name || "Error",
        }),
      );
      return json(
        {
          detail:
            "The workspace could not complete this request. Please retry.",
          code: "request_failed",
        },
        500,
      );
    }
  };
}
export class InternalContainer extends DurableObject {
  starting;
  monitoring;
  constructor(ctx, env) {
    super(ctx, env);
    if (ctx.container?.running) {
      ctx.blockConcurrencyWhile(() =>
        ctx.container.setInactivityTimeout(300000),
      );
      this.observeExit();
    }
  }
  observeExit() {
    if (this.monitoring) return;
    this.monitoring = this.ctx.container
      .monitor()
      .then(() =>
        console.log(JSON.stringify({ event: "analyst_compute_stopped" })),
      )
      .catch(() =>
        console.error(JSON.stringify({ event: "analyst_compute_failed" })),
      )
      .finally(() => {
        this.monitoring = undefined;
      });
    this.ctx.waitUntil(this.monitoring);
  }
  async ready() {
    if (
      this.env.ANALYST_REQUIRE_COMPUTE_AUTH === "1" &&
      !this.env.COMPUTE_SHARED_TOKEN
    )
      throw new Error("Compute authentication is not configured");
    const container = this.ctx.container;
    if (!container.running) {
      const values = {};
      for (const key of [
        "COMPUTE_SHARED_TOKEN",
        "ANALYST_REQUIRE_COMPUTE_AUTH",
        "LOCAL_SCRATCH_DB_URL",
      ])
        if (this.env[key]) values[key] = this.env[key];
      const databaseUrl =
        this.env.SUPABASE_READONLY_DB_URL || this.env.SUPABASE_DB_URL;
      if (databaseUrl) values.SUPABASE_READONLY_DB_URL = databaseUrl;
      await container.start({
        image: container.images.base,
        instance: "basic",
        enableInternet: true,
        env: values,
      });
    }
    this.observeExit();
    await container.setInactivityTimeout(300000);
    const port = container.getTcpPort(8080);
    for (let i = 0; i < 120; i++) {
      try {
        const r = await port.fetch("http://container/compute/health", {
          signal: AbortSignal.timeout(1000),
          headers: this.env.COMPUTE_SHARED_TOKEN
            ? { "X-Compute-Token": this.env.COMPUTE_SHARED_TOKEN }
            : {},
        });
        await r.body?.cancel();
        if (r.ok) return;
      } catch {}
      await scheduler.wait(250);
    }
    throw new Error("Compute is not ready");
  }
  async fetch(request) {
    const path = new URL(request.url).pathname;
    if (!path.startsWith("/compute/"))
      return new Response("Not found", { status: 404 });
    this.starting ??= this.ready().finally(() => {
      this.starting = undefined;
    });
    await this.starting;
    const url = new URL(request.url);
    url.protocol = "http:";
    url.host = "container";
    const forwarded = new Request(url, request);
    const contentType = forwarded.headers.get("Content-Type");
    for (const key of [...forwarded.headers.keys()])
      forwarded.headers.delete(key);
    if (contentType) forwarded.headers.set("Content-Type", contentType);
    if (this.env.COMPUTE_SHARED_TOKEN)
      forwarded.headers.set("X-Compute-Token", this.env.COMPUTE_SHARED_TOKEN);
    return this.ctx.container.getTcpPort(8080).fetch(forwarded);
  }
}
const fetchHandler = createHandler();
export default {
  fetch: fetchHandler,
  async queue(batch, env) {
    for (const message of batch.messages) {
      try {
        const jobId = message.body?.job_id;
        if (!jobId) throw new AppError("Invalid queue message.");
        await processJob(env, jobId);
        message.ack();
      } catch (error) {
        if (error instanceof AppError && [400, 404, 409].includes(error.status))
          message.ack();
        else
          message.retry({
            delaySeconds: error?.code === "job_leased" ? LEASE_SECONDS : 30,
          });
      }
    }
  },
  async scheduled(_event, env, ctx) {
    ctx.waitUntil(new Store(env).expire());
  },
};
