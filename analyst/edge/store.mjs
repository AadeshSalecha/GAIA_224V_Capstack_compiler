/** Private R2 payloads and bounded D1 metadata. Never writes to Supabase. */
export const RETENTION_DAYS = 30;
export const LEASE_SECONDS = 900;
export const MAX_STORED_JSON_BYTES = 12_000_000;
export class AppError extends Error {
  constructor(message, status = 400, code = "invalid_request") {
    super(message);
    this.name = "AppError";
    this.status = status;
    this.code = code;
  }
}
export const isoNow = () => new Date().toISOString();
export const id = () => crypto.randomUUID();
export function assertId(value) {
  if (
    typeof value !== "string" ||
    !/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(
      value,
    )
  )
    throw new AppError("Invalid identifier", 400);
  return value;
}
export const prefix = (op) => `opportunities/${assertId(op)}/`;
const changes = (r) => r?.meta?.changes ?? r?.changes ?? 0;
export function decodeOpportunity(row) {
  if (!row) return null;
  let data;
  try {
    data = JSON.parse(row.data || "{}");
  } catch {
    throw new AppError(
      "Stored opportunity could not be read.",
      503,
      "storage_error",
    );
  }
  return {
    ...data,
    id: row.id,
    title: row.title,
    status: row.status,
    created_at: row.created_at,
    updated_at: row.updated_at,
    expires_at: row.expires_at,
    revision: row.revision,
    active_job: row.active_job,
    deleted: !!row.deleted,
  };
}
function encodeOpportunity(op) {
  const data = { ...op };
  for (const k of [
    "id",
    "title",
    "status",
    "created_at",
    "updated_at",
    "expires_at",
    "revision",
    "active_job",
    "deleted",
  ])
    delete data[k];
  return JSON.stringify(data);
}
export class Store {
  constructor(env) {
    this.db = env.ANALYST_DB;
    this.files = env.ANALYST_FILES;
    if (!this.db || !this.files)
      throw new AppError(
        "Private workspace storage is not configured.",
        503,
        "storage_unavailable",
      );
  }
  async list() {
    const r = await this.db
      .prepare(
        "SELECT id,title,status,created_at,updated_at,expires_at,revision,active_job FROM opportunities WHERE deleted=0 AND expires_at>? ORDER BY updated_at DESC LIMIT 100",
      )
      .bind(isoNow())
      .all();
    return r.results || [];
  }
  async get(op, { includeExpired = false } = {}) {
    const row = await this.db
      .prepare("SELECT * FROM opportunities WHERE id=?")
      .bind(assertId(op))
      .first();
    if (!row || row.deleted || (!includeExpired && row.expires_at <= isoNow()))
      throw new AppError("Opportunity not found.", 404, "not_found");
    return decodeOpportunity(row);
  }
  async create(title = "Untitled opportunity") {
    const now = isoNow(),
      op = {
        id: id(),
        title:
          String(title || "Untitled opportunity")
            .trim()
            .slice(0, 120) || "Untitled opportunity",
        status: "draft",
        created_at: now,
        updated_at: now,
        expires_at: new Date(
          Date.now() + RETENTION_DAYS * 86400000,
        ).toISOString(),
        revision: 0,
        active_job: null,
        deleted: false,
        documents: [],
        uploads: [],
        versions: [],
      };
    await this.db
      .prepare(
        "INSERT INTO opportunities(id,title,status,created_at,updated_at,expires_at,revision,active_job,deleted,data) VALUES(?,?,?,?,?,?,0,NULL,0,?)",
      )
      .bind(
        op.id,
        op.title,
        op.status,
        now,
        now,
        op.expires_at,
        encodeOpportunity(op),
      )
      .run();
    return op;
  }
  async update(op, mutate, { jobId, leaseOwner } = {}) {
    for (let attempt = 0; attempt < 3; attempt++) {
      const current = await this.get(op);
      if (jobId && current.active_job !== jobId)
        throw new AppError(
          "This job was superseded. Its result was not applied.",
          409,
          "stale_job",
        );
      const next = await mutate(structuredClone(current));
      next.updated_at = isoNow();
      next.revision = current.revision + 1;
      const encoded = encodeOpportunity(next);
      if (encoded.length > 300000)
        throw new AppError(
          "Opportunity metadata exceeds the workspace limit.",
          413,
          "metadata_limit",
        );
      const leaseSql = leaseOwner
        ? " AND EXISTS (SELECT 1 FROM analyst_jobs WHERE id=? AND lease_owner=? AND lease_until>?)"
        : "";
      const params = [
        next.title,
        next.status,
        next.updated_at,
        next.revision,
        next.active_job || null,
        encoded,
        current.id,
        current.revision,
      ];
      if (leaseOwner) params.push(jobId, leaseOwner, isoNow());
      const r = await this.db
        .prepare(
          "UPDATE opportunities SET title=?,status=?,updated_at=?,revision=?,active_job=?,data=? WHERE id=? AND revision=? AND deleted=0" +
            leaseSql,
        )
        .bind(...params)
        .run();
      if (changes(r) === 1) return next;
      if (leaseOwner && !(await this.hasLease(jobId, leaseOwner)))
        throw new AppError(
          "The job lease has expired. Its result was discarded.",
          409,
          "stale_job",
        );
    }
    throw new AppError(
      "The opportunity changed while saving. Reload and try again.",
      409,
      "concurrent_change",
    );
  }
  async putJson(key, value) {
    const body = JSON.stringify(value);
    if (new TextEncoder().encode(body).byteLength > MAX_STORED_JSON_BYTES)
      throw new AppError(
        "The generated payload is too large.",
        413,
        "payload_limit",
      );
    await this.files.put(key, body, {
      httpMetadata: { contentType: "application/json" },
    });
    return key;
  }
  async getJson(key) {
    if (!key) return null;
    const obj = await this.files.get(key);
    if (!obj)
      throw new AppError(
        "A workspace file is missing. Please retry or re-upload.",
        404,
        "missing_file",
      );
    if (obj.size > MAX_STORED_JSON_BYTES)
      throw new AppError("Stored payload exceeds the workspace limit.", 413);
    return obj.json();
  }
  async full(op) {
    const state = typeof op === "string" ? await this.get(op) : op;
    const out = { ...state };
    delete out.intake_key;
    delete out.match_key;
    delete out.messages_key;
    delete out.deleted;
    delete out.last_completed_job;
    out.versions = (state.versions || []).map(({ key, ...version }) => version);
    if (state.intake_key) out.intake = await this.getJson(state.intake_key);
    if (state.match_key) out.match = await this.getJson(state.match_key);
    return out;
  }
  async createJob(op, kind, payload) {
    const job = {
      id: id(),
      opportunity_id: assertId(op),
      kind,
      status: "queued",
      stage: "queued",
      error: null,
      created_at: isoNow(),
      updated_at: isoNow(),
      attempts: 0,
    };
    job.payload_key = `${prefix(op)}jobs/${job.id}.json`;
    await this.update(op, (current) => {
      if (current.active_job)
        throw new AppError(
          "Another task is running for this opportunity.",
          409,
          "job_active",
        );
      current.active_job = job.id;
      current.status =
        kind === "extract"
          ? "processing_documents"
          : kind === "synthesize"
            ? "synthesizing"
            : "matching";
      return current;
    });
    try {
      await this.putJson(job.payload_key, payload);
      await this.db
        .prepare(
          "INSERT INTO analyst_jobs(id,opportunity_id,kind,status,stage,error,payload_key,created_at,updated_at,attempts) VALUES(?,?,?,?,?,NULL,?,?,?,0)",
        )
        .bind(
          job.id,
          op,
          kind,
          job.status,
          job.stage,
          job.payload_key,
          job.created_at,
          job.updated_at,
        )
        .run();
    } catch (error) {
      await this.files.delete(job.payload_key);
      try {
        await this.update(op, (current) => {
          if (current.active_job === job.id) {
            current.active_job = null;
            current.status = "attention_needed";
          }
          return current;
        });
      } catch (rollbackError) {
        if (rollbackError.code !== "not_found") throw rollbackError;
      }
      throw error;
    }
    return job;
  }
  async job(jobId) {
    const row = await this.db
      .prepare("SELECT * FROM analyst_jobs WHERE id=?")
      .bind(assertId(jobId))
      .first();
    if (!row) throw new AppError("Job not found.", 404, "not_found");
    await this.get(row.opportunity_id);
    return row;
  }
  async claim(jobId) {
    const owner = id(),
      now = isoNow(),
      until = new Date(Date.now() + LEASE_SECONDS * 1000).toISOString();
    const claimed = await this.db
      .prepare(
        "UPDATE analyst_jobs SET status='running',stage='starting',updated_at=?,attempts=attempts+1,lease_owner=?,lease_until=? WHERE id=? AND attempts<3 AND status IN ('queued','running') AND (lease_until IS NULL OR lease_until<=?)",
      )
      .bind(now, owner, until, assertId(jobId), now)
      .run();
    if (changes(claimed) !== 1) return null;
    return this.job(jobId);
  }
  async hasLease(jobId, owner) {
    const row = await this.db
      .prepare("SELECT lease_owner,lease_until FROM analyst_jobs WHERE id=?")
      .bind(assertId(jobId))
      .first();
    return (
      !!row &&
      !!owner &&
      row.lease_owner === owner &&
      row.lease_until > isoNow()
    );
  }
  async stage(jobId, stage, status = "running", owner) {
    const until = owner
        ? new Date(Date.now() + LEASE_SECONDS * 1000).toISOString()
        : null,
      params = [stage, status, isoNow(), until, assertId(jobId)];
    if (owner) params.push(owner, isoNow());
    const result = await this.db
      .prepare(
        "UPDATE analyst_jobs SET stage=?,status=?,updated_at=?,lease_until=? WHERE id=?" +
          (owner ? " AND lease_owner=? AND lease_until>?" : ""),
      )
      .bind(...params)
      .run();
    if (owner && changes(result) !== 1)
      throw new AppError("The job lease has expired.", 409, "stale_job");
  }
  async release(jobId, owner) {
    await this.db
      .prepare(
        "UPDATE analyst_jobs SET status='queued',stage='retrying',lease_owner=NULL,lease_until=NULL,updated_at=? WHERE id=? AND lease_owner=?",
      )
      .bind(isoNow(), assertId(jobId), owner)
      .run();
  }
  async finish(jobId, status, error = null, owner) {
    const params = [status, status, error, isoNow(), assertId(jobId)];
    if (owner) params.push(owner);
    await this.db
      .prepare(
        "UPDATE analyst_jobs SET status=?,stage=?,error=?,updated_at=?,lease_owner=NULL,lease_until=NULL WHERE id=?" +
          (owner ? " AND lease_owner=?" : ""),
      )
      .bind(...params)
      .run();
  }
  async fail(jobId, error, owner) {
    const job = await this.job(jobId);
    if (owner && !(await this.hasLease(jobId, owner))) return;
    await this.update(
      job.opportunity_id,
      (current) => {
        if (current.active_job === job.id) {
          current.active_job = null;
          current.status = "attention_needed";
        }
        return current;
      },
      owner ? { jobId, leaseOwner: owner } : {},
    );
    await this.finish(jobId, "failed", error, owner);
  }
  async purgeFiles(op) {
    let cursor;
    do {
      const page = await this.files.list({
        prefix: prefix(op),
        cursor,
        limit: 1000,
      });
      if (page.objects?.length)
        await this.files.delete(page.objects.map((x) => x.key));
      cursor = page.truncated ? page.cursor : undefined;
    } while (cursor);
  }
  async remove(op) {
    const current = await this.db
      .prepare("SELECT id FROM opportunities WHERE id=?")
      .bind(assertId(op))
      .first();
    if (!current)
      throw new AppError("Opportunity not found.", 404, "not_found");
    await this.db
      .prepare(
        "UPDATE opportunities SET deleted=1,status='deletion_pending',title='Deleted opportunity',data='{}',active_job=NULL,updated_at=? WHERE id=?",
      )
      .bind(isoNow(), current.id)
      .run();
    await this.purgeFiles(op);
    await this.db
      .prepare("DELETE FROM analyst_jobs WHERE opportunity_id=?")
      .bind(current.id)
      .run();
    await this.db
      .prepare(
        "UPDATE opportunities SET status='deleted',updated_at=? WHERE id=? AND deleted=1",
      )
      .bind(isoNow(), current.id)
      .run();
  }
  async expire() {
    const rows = await this.db
      .prepare(
        "SELECT id FROM opportunities WHERE (deleted=0 AND expires_at<=?) OR (deleted=1 AND status='deletion_pending') LIMIT 100",
      )
      .bind(isoNow())
      .all();
    for (const row of rows.results || []) await this.remove(row.id);
    return (rows.results || []).length;
  }
}
