import { test } from "node:test";
import assert from "node:assert/strict";
import { Store, prefix, AppError, MAX_STORED_JSON_BYTES } from "../store.mjs";
import {
  processJob,
  enqueueJob,
  validateDeal,
  analystAnswers,
} from "../jobs.mjs";
import { makeEnv } from "./fakes.mjs";
const vocab = {
  geography: [{ value: "geo:vietnam" }],
  sector: [{ value: "sector:solar" }],
  instrument: [{ value: "instr:senior_debt" }],
  currency: [{ value: "ccy:usd" }],
};
const deal = {
  name: "Solar",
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
test("deal validation uses vocab and agreed numeric limits, strips derived metadata", () => {
  assert.deepEqual(
    validateDeal(
      { ...deal, slots: [{ ...deal.slots[0], source_slot_index: 0 }] },
      vocab,
    ),
    deal,
  );
  for (const bad of [
    { ...deal, country: "geo:unknown" },
    { ...deal, slots: [{ ...deal.slots[0], amount_usd: 1e11 }] },
    { ...deal, slots: [{ ...deal.slots[0], tenor_years: 51 }] },
  ])
    assert.throws(() => validateDeal(bad, vocab));
});
test("clarifications are bound to current questions and explicit confirmed values", () => {
  const messages = analystAnswers(
    { questions: [{ id: "q1", path: "slots[0].amount_usd" }] },
    [{ question_id: "q1", value: 5000000, answer: "UseUSD5m for the demo." }],
  );
  assert.equal(messages[0].confirmed_fields["slots.0.amount_usd"], 5000000);
  assert.throws(
    () =>
      analystAnswers({ questions: [] }, [{ question_id: "unknown", value: 1 }]),
    (e) => e.code === "stale_question",
  );
});
test("queue failure clears the active job so analysts can retry", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create();
  env.ANALYST_JOBS.send = async () => {
    throw Error("offline");
  };
  await assert.rejects(
    () => enqueueJob(env, store, op.id, "extract", {}),
    (e) => e.code === "queue_unavailable",
  );
  assert.equal((await store.get(op.id)).active_job, null);
});
test("extraction persists sources inR2, carries archive provenance, and is idempotent", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create();
  const upload = {
    id: crypto.randomUUID(),
    name: "room.zip",
    key: prefix(op.id) + "uploads/source",
    mime_type: "application/zip",
  };
  await env.ANALYST_FILES.put(upload.key, "zip bytes");
  const job = await store.createJob(op.id, "extract", { uploads: [upload] });
  let calls = 0;
  const compute = async () => {
    calls++;
    return {
      documents: [
        {
          id: "source-a",
          name: "summary.pdf",
          archive_member: "room/summary.pdf",
          kind: "pdf",
          sha256: "abc",
          text: "USD5m senior debt",
          pages: [{ number: 1, text: "USD5m senior debt" }],
          warnings: [],
        },
      ],
    };
  };
  await processJob(env, job.id, { store, compute });
  await processJob(env, job.id, { store, compute });
  const state = await store.get(op.id);
  assert.equal(calls, 1);
  assert.equal(state.documents.length, 1);
  assert.equal(state.documents[0].archive_member, "room/summary.pdf");
  assert.equal((await store.job(job.id)).status, "complete");
  const doc = await store.getJson(
    prefix(op.id) + "documents/" + state.documents[0].id + ".json",
  );
  assert.equal(doc.text, "USD5m senior debt");
  assert.ok(!JSON.stringify(state).includes("USD5m senior debt"));
});
test("synthesis sends only configured model output through Python evidence validation", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    docId = crypto.randomUUID();
  await store.putJson(prefix(op.id) + "documents/" + docId + ".json", {
    id: docId,
    text: "Senior debt",
    pages: [{ number: 1, text: "Senior debt" }],
  });
  await store.update(op.id, (s) => ({
    ...s,
    documents: [{ id: docId, status: "ready" }],
  }));
  const job = await store.createJob(op.id, "synthesize", {
    analyst_messages: [],
  });
  let validated = false;
  const compute = async (_env, path, options) =>
    path.endsWith("/prompt")
      ? {
          messages: [
            { role: "system", content: "Controlled" },
            { role: "user", content: "Untrusted source" },
          ],
          schema: { type: "object" },
        }
      : ((validated = true),
        {
          summary: "Validated summary",
          deal: { name: "Solar" },
          fields: [],
          questions: [],
        });
  await processJob(env, job.id, {
    store,
    compute,
    llm: async () => ({ summary: "Model attempt" }),
  });
  assert.ok(validated);
  assert.equal((await store.full(op.id)).intake.summary, "Validated summary");
});
test("matching uses confirmed immutable version and preserves live knowledge provenance", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    version = {
      id: crypto.randomUUID(),
      key: prefix(op.id) + "versions/v.json",
      confirmed: true,
    };
  await store.putJson(version.key, { deal });
  await store.update(op.id, (s) => ({ ...s, versions: [version] }));
  const job = await store.createJob(op.id, "match", { version_id: version.id });
  const compute = async (_env, path, { body }) => {
    assert.equal(path, "/compute/match");
    assert.deepEqual(body.deal, deal);
    return {
      slots: [],
      knowledge: { source: "supabase", version: "live-hash" },
    };
  };
  await processJob(env, job.id, { store, compute });
  assert.equal((await store.full(op.id)).match.knowledge.version, "live-hash");
});
test("transient compute failures retry truthfully, then fail after three attempts", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    job = await store.createJob(op.id, "extract", {
      uploads: [{ id: "u", key: prefix(op.id) + "upload", name: "a.pdf" }],
    });
  await env.ANALYST_FILES.put(prefix(op.id) + "upload", "data");
  const compute = async () => {
    throw new AppError("Compute is starting.", 503);
  };
  await assert.rejects(
    () => processJob(env, job.id, { store, compute }),
    (e) => e.status === 503,
  );
  assert.equal((await store.job(job.id)).stage, "retrying");
  await assert.rejects(
    () => processJob(env, job.id, { store, compute }),
    (e) => e.status === 503,
  );
  await processJob(env, job.id, { store, compute });
  assert.equal((await store.job(job.id)).status, "failed");
  assert.equal((await store.get(op.id)).active_job, null);
});

test("missing job payload records failure and releases the opportunity", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    job = await store.createJob(op.id, "extract", {});
  await env.ANALYST_FILES.delete(job.payload_key);
  await processJob(env, job.id, { store });
  assert.equal((await store.job(job.id)).status, "failed");
  assert.equal((await store.get(op.id)).active_job, null);
});

test("duplicate delivery cannot run a second model or compute call while leased", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    upload = { id: "source", key: prefix(op.id) + "upload", name: "a.pdf" };
  await env.ANALYST_FILES.put(upload.key, "data");
  const job = await store.createJob(op.id, "extract", { uploads: [upload] });
  let release, started;
  const begun = new Promise((resolve) => {
      started = resolve;
    }),
    pending = new Promise((resolve) => {
      release = resolve;
    });
  let calls = 0;
  const compute = async () => {
    calls++;
    started();
    await pending;
    return {
      documents: [
        {
          id: "source",
          name: "a.pdf",
          text: "source",
          pages: [],
          warnings: [],
        },
      ],
    };
  };
  const running = processJob(env, job.id, { store, compute });
  await begun;
  await assert.rejects(
    () => processJob(env, job.id, { store, compute }),
    (e) => e.code === "job_leased",
  );
  release();
  await running;
  assert.equal(calls, 1);
  assert.equal((await store.job(job.id)).status, "complete");
});

test("an expired worker cannot overwrite a newer same-job result or private artifact", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    version = {
      id: crypto.randomUUID(),
      key: prefix(op.id) + "versions/v.json",
      confirmed: true,
    };
  await store.putJson(version.key, { deal });
  await store.update(op.id, (s) => ({ ...s, versions: [version] }));
  const job = await store.createJob(op.id, "match", { version_id: version.id });
  let release, started;
  const begun = new Promise((resolve) => {
      started = resolve;
    }),
    pending = new Promise((resolve) => {
      release = resolve;
    });
  const stale = processJob(env, job.id, {
    store,
    compute: async () => {
      started();
      await pending;
      return { marker: "stale" };
    },
  });
  await begun;
  env.ANALYST_DB.sqlite
    .prepare("UPDATE analyst_jobs SET lease_until=? WHERE id=?")
    .run("2000-01-01T00:00:00Z", job.id);
  await processJob(env, job.id, {
    store,
    compute: async () => ({ marker: "fresh" }),
  });
  const freshKey = (await store.get(op.id)).match_key;
  release();
  await stale;
  assert.equal((await store.full(op.id)).match.marker, "fresh");
  assert.equal((await store.getJson(freshKey)).marker, "fresh");
  assert.equal((await store.job(job.id)).status, "complete");
});

test("deleting an opportunity during extraction removes late private writes too", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    upload = { id: "source", key: prefix(op.id) + "upload", name: "a.pdf" };
  await env.ANALYST_FILES.put(upload.key, "data");
  const job = await store.createJob(op.id, "extract", { uploads: [upload] });
  let release, started;
  const begun = new Promise((resolve) => {
      started = resolve;
    }),
    pending = new Promise((resolve) => {
      release = resolve;
    });
  const running = processJob(env, job.id, {
    store,
    compute: async () => {
      started();
      await pending;
      return {
        documents: [
          {
            id: "source",
            name: "a.pdf",
            text: "private extracted text",
            pages: [],
            warnings: [],
          },
        ],
      };
    },
  });
  await begun;
  await store.remove(op.id);
  release();
  await running;
  assert.equal(
    [...env.ANALYST_FILES.values.keys()].filter((k) =>
      k.startsWith(prefix(op.id)),
    ).length,
    0,
  );
  assert.equal((await store.list()).length, 0);
});

test("three crashed processing attempts are finalized without an unbounded fourth call", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create(),
    job = await store.createJob(op.id, "extract", {});
  for (let i = 0; i < 3; i++) {
    assert.ok(await store.claim(job.id));
    env.ANALYST_DB.sqlite
      .prepare("UPDATE analyst_jobs SET lease_until=? WHERE id=?")
      .run("2000-01-01T00:00:00Z", job.id);
  }
  let calls = 0;
  await processJob(env, job.id, {
    store,
    compute: async () => {
      calls++;
      return { documents: [] };
    },
  });
  assert.equal(calls, 0);
  assert.equal((await store.job(job.id)).attempts, 3);
  assert.equal((await store.job(job.id)).status, "failed");
  assert.equal((await store.get(op.id)).active_job, null);
});

function rankingRow(canonical_id, rank, verdict = "eligible") {
  return {
    canonical_id, rank, verdict, score: 0.6, assumption_weight: 1,
    provider: { name: `Provider ${canonical_id}` },
    fields: {
      geography: {
        status: "supported",
        evidence: {
          clause_id: `${canonical_id}-geography`, field: "geography",
          value: "Vietnam", state: "observed", confidence: "high",
          quote: "Provides solar financing in Vietnam.", validated: false,
        },
      },
    },
    assumptions: [], pivotal: [], restrictions: [],
  };
}
async function rankingJobFixture() {
  const env = {
    ...makeEnv(), LLM_PROVIDER: "anthropic", LLM_MODEL: "test-reranker",
    CLAUDE_API_KEY: "test-credential-only",
  };
  const store = new Store(env), op = await store.create("Ranking fixture");
  const version = { id: crypto.randomUUID(), key: prefix(op.id) + "versions/confirmed.json", confirmed: true };
  await store.putJson(version.key, { deal });
  await store.update(op.id, (s) => ({ ...s, versions: [version] }));
  const job = await store.createJob(op.id, "match", { version_id: version.id });
  const computed = {
    knowledge: { source: "supabase", version: "immutable-test-snapshot" },
    slots: [{ slot: deal.slots[0].instrument, results: [
      rankingRow("provider-a", 1), rankingRow("provider-b", 2),
      rankingRow("review-only", 3, "inconclusive"),
      rankingRow("excluded-only", 4, "ineligible"),
    ] }],
  };
  return { env, store, op, version, job, computed, compute: async () => computed };
}
function reverseRanking(messages) {
  const context = JSON.parse(messages.find((m) => m.role === "user").content);
  return { ranking: [...context.candidates].reverse().map((candidate) => ({
    canonical_id: candidate.canonical_id,
    reason: "Recorded Vietnam financing supports the requested geography.",
    evidence_refs: [Object.keys(candidate.evidence)[0]],
  })) };
}
test("matching automatically persists separate cited AI order and never repeats a completed model batch", async () => {
  const f = await rankingJobFixture(), original = structuredClone(f.computed.slots);
  let calls = 0;
  const llm = async (_env, messages) => {
    calls++;
    const context = JSON.parse(messages.find((m) => m.role === "user").content);
    assert.deepEqual(context.candidates.map((c) => c.canonical_id), ["provider-a", "provider-b"]);
    assert.equal(context.intake_version_id, f.version.id);
    assert.equal(context.knowledge_version, "immutable-test-snapshot");
    assert.equal((await f.store.job(f.job.id)).stage, "reranking_providers");
    return reverseRanking(messages);
  };
  await processJob(f.env, f.job.id, { store: f.store, compute: f.compute, llm });
  const result = (await f.store.full(f.op.id)).match;
  assert.deepEqual(result.slots[0].results, original[0].results);
  assert.equal(result.slots[0].ai_ranking.status, "complete");
  assert.deepEqual(result.slots[0].ai_ranking.ranking.map((r) => r.canonical_id), ["provider-b", "provider-a"]);
  assert.equal(result.slots[0].ai_ranking.intake_version_id, f.version.id);
  assert.equal(result.ai_ranking.knowledge_version, result.knowledge.version);
  assert.equal((await f.store.job(f.job.id)).status, "complete");
  await processJob(f.env, f.job.id, { store: f.store, compute: f.compute, llm });
  assert.equal(calls, 1);
});
test("an AI service failure completes the match with original results and a safe visible notice", async () => {
  const f = await rankingJobFixture(), original = structuredClone(f.computed.slots[0].results);
  await processJob(f.env, f.job.id, {
    store: f.store, compute: f.compute,
    llm: async () => { throw new Error("private-provider-body TEST_SENSITIVE_VALUE"); },
  });
  const result = (await f.store.full(f.op.id)).match;
  assert.deepEqual(result.slots[0].results, original);
  assert.equal(result.slots[0].ai_ranking.status, "failed");
  assert.match(result.slots[0].ai_ranking.message, /original/i);
  assert.ok(!JSON.stringify(result).includes("TEST_SENSITIVE_VALUE"));
  assert.equal((await f.store.job(f.job.id)).status, "complete");
  assert.equal((await f.store.get(f.op.id)).active_job, null);
});
test("deleting an opportunity during its model batch prevents every late AI result write", async () => {
  const f = await rankingJobFixture();
  await processJob(f.env, f.job.id, {
    store: f.store, compute: f.compute,
    llm: async (_env, messages) => {
      const output = reverseRanking(messages);
      await f.store.remove(f.op.id);
      return output;
    },
  });
  assert.equal((await f.env.ANALYST_FILES.list({ prefix: prefix(f.op.id) })).objects.length, 0);
  assert.equal(f.env.ANALYST_DB.sqlite.prepare("SELECT count(*) AS n FROM analyst_jobs WHERE opportunity_id=?").get(f.op.id).n, 0);
  await assert.rejects(() => f.store.get(f.op.id), (e) => e.code === "not_found");
});
test("a superseding task discards the old AI ordering without replacing current opportunity state", async () => {
  const f = await rankingJobFixture(), replacementId = crypto.randomUUID();
  await processJob(f.env, f.job.id, {
    store: f.store, compute: f.compute,
    llm: async (_env, messages) => {
      const output = reverseRanking(messages);
      await f.store.update(f.op.id, (s) => ({ ...s, active_job: replacementId, status: "matching" }));
      return output;
    },
  });
  const current = await f.store.get(f.op.id);
  assert.equal(current.active_job, replacementId);
  assert.equal(current.match_key, undefined);
  assert.equal((await f.store.job(f.job.id)).status, "cancelled");
});
test("oversized AI context preserves a near-limit UTF-8 core result with a separate small failure notice", async () => {
  const f = await rankingJobFixture();
  const baseline = {
    ...f.computed, intake_version_id: f.version.id,
    completed_at: "2026-11-26T00:00:00.000Z", padding: "",
  };
  const overhead = new TextEncoder().encode(JSON.stringify(baseline)).byteLength;
  f.computed.padding = "λ".repeat(Math.floor((MAX_STORED_JSON_BYTES - overhead - 300) / 2));
  const originalRows = structuredClone(f.computed.slots[0].results);
  await processJob(f.env, f.job.id, {
    store: f.store, compute: f.compute,
    llm: async (_env, messages) => reverseRanking(messages),
  });
  const current = await f.store.get(f.op.id), result = await f.store.getJson(current.match_key);
  assert.equal((await f.store.job(f.job.id)).status, "complete");
  assert.equal(current.ai_ranking_notice.code, "AI_RANKING_STORAGE_BUDGET");
  assert.deepEqual(result.slots[0].results, originalRows);
  assert.equal(result.padding, f.computed.padding);
  assert.equal(result.ai_ranking, undefined);
  assert.ok((await f.env.ANALYST_FILES.head(current.match_key)).size <= MAX_STORED_JSON_BYTES);
});
