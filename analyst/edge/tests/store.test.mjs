import { test } from "node:test";
import assert from "node:assert/strict";
import { Store, AppError, prefix } from "../store.mjs";
import { makeEnv } from "./fakes.mjs";
test("private payload stays inR2 while D1 retains only index metadata", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create("Solar opportunity");
  const key = prefix(op.id) + "intakes/a.json";
  await store.putJson(key, { summary: "Private source-derived summary" });
  await store.update(op.id, (state) => ({
    ...state,
    intake_key: key,
    status: "review_intake",
  }));
  const raw = env.ANALYST_DB.sqlite
    .prepare("SELECT * FROM opportunities WHERE id=?")
    .get(op.id);
  assert.ok(!raw.data.includes("Private source-derived summary"));
  assert.equal(
    (await store.full(op.id)).intake.summary,
    "Private source-derived summary",
  );
});
test("one active job is claimed atomically and competing jobs are rejected", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create();
  const attempts = await Promise.allSettled([
    store.createJob(op.id, "extract", { uploads: [] }),
    store.createJob(op.id, "synthesize", {}),
  ]);
  assert.equal(attempts.filter((r) => r.status === "fulfilled").length, 1);
  assert.equal(
    attempts.find((r) => r.status === "rejected").reason.code,
    "job_active",
  );
});
test("stale job cannot overwrite a newer opportunity state", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create();
  await assert.rejects(
    () => store.update(op.id, (s) => s, { jobId: crypto.randomUUID() }),
    (e) => e.code === "stale_job",
  );
});
test("deletion purges every app-owned object and metadata, not another opportunity", async () => {
  const env = makeEnv(),
    store = new Store(env),
    a = await store.create("Secret title"),
    b = await store.create("Keep me");
  for (let i = 0; i < 1100; i++)
    await env.ANALYST_FILES.put(
      prefix(a.id) + "x/" + String(i).padStart(4, "0"),
      "private",
    );
  await env.ANALYST_FILES.put(prefix(b.id) + "keep", "safe");
  await store.createJob(a.id, "match", {});
  await store.remove(a.id);
  assert.equal(
    [...env.ANALYST_FILES.values.keys()].filter((k) =>
      k.startsWith(prefix(a.id)),
    ).length,
    0,
  );
  assert.equal((await store.list()).length, 1);
  assert.ok(await env.ANALYST_FILES.get(prefix(b.id) + "keep"));
  const row = env.ANALYST_DB.sqlite
    .prepare("SELECT title,data,status FROM opportunities WHERE id=?")
    .get(a.id);
  assert.equal(row.title, "Deleted opportunity");
  assert.equal(row.data, "{}");
  assert.equal(row.status, "deleted");
  await assert.rejects(
    () => store.get(a.id),
    (e) => e.status === 404,
  );
});
test("expiry removes private objects and prevents reads", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create();
  await env.ANALYST_FILES.put(prefix(op.id) + "file", "private");
  env.ANALYST_DB.sqlite
    .prepare("UPDATE opportunities SET expires_at=? WHERE id=?")
    .run("2000-01-01T00:00:00Z", op.id);
  await assert.rejects(
    () => store.get(op.id),
    (e) => e.status === 404,
  );
  assert.equal(await store.expire(), 1);
  assert.equal(env.ANALYST_FILES.values.size, 0);
});
test("identifiers cannot escape the opportunity prefix", async () => {
  const store = new Store(makeEnv());
  for (const value of ["../other", "x/../../foo", "foo", "' OR 1=1 --"]) {
    await assert.rejects(() => store.get(value), AppError);
    assert.throws(() => prefix(value), AppError);
  }
});

test("a failed private-file purge remains hidden and cron retries the deletion", async () => {
  const env = makeEnv(),
    store = new Store(env),
    op = await store.create("Sensitive title"),
    key = prefix(op.id) + "file";
  await env.ANALYST_FILES.put(key, "private");
  const originalDelete = env.ANALYST_FILES.delete.bind(env.ANALYST_FILES);
  let fail = true;
  env.ANALYST_FILES.delete = async (keys) => {
    if (fail) {
      fail = false;
      throw Error("temporary object storage error");
    }
    return originalDelete(keys);
  };
  await assert.rejects(() => store.remove(op.id));
  await assert.rejects(
    () => store.get(op.id),
    (e) => e.status === 404,
  );
  assert.equal(
    env.ANALYST_DB.sqlite
      .prepare("SELECT status FROM opportunities WHERE id=?")
      .get(op.id).status,
    "deletion_pending",
  );
  assert.equal(await store.expire(), 1);
  assert.equal(await env.ANALYST_FILES.get(key), null);
  assert.equal(
    env.ANALYST_DB.sqlite
      .prepare("SELECT status FROM opportunities WHERE id=?")
      .get(op.id).status,
    "deleted",
  );
});
