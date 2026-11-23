import { DatabaseSync } from "node:sqlite";
import fs from "node:fs";
export function makeDb() {
  const sqlite = new DatabaseSync(":memory:");
  sqlite.exec(
    fs.readFileSync(new URL("../schema.sql", import.meta.url), "utf8"),
  );
  return {
    sqlite,
    prepare(sql) {
      const statement = sqlite.prepare(sql);
      return {
        bind(...params) {
          return {
            async first() {
              return statement.get(...params) || null;
            },
            async all() {
              return { results: statement.all(...params) };
            },
            async run() {
              const r = statement.run(...params);
              return { meta: { changes: Number(r.changes) } };
            },
          };
        },
      };
    },
  };
}
export class MemoryR2 {
  values = new Map();
  async put(key, body, options = {}) {
    const buffer = await new Response(body).arrayBuffer();
    this.values.set(key, { bytes: new Uint8Array(buffer), options });
    return { key };
  }
  async get(key, options = {}) {
    const value = this.values.get(key);
    if (!value) return null;
    let bytes = value.bytes,
      range;
    const requested = options.range?.get?.("Range");
    if (requested) {
      const match = /bytes=(\d+)-(\d*)/.exec(requested);
      if (match) {
        const offset = +match[1],
          end = match[2]
            ? Math.min(+match[2], bytes.length - 1)
            : bytes.length - 1;
        range = { offset, length: end - offset + 1 };
        bytes = bytes.slice(offset, end + 1);
      }
    }
    return {
      key,
      size: value.bytes.length,
      httpEtag: '"test-etag"',
      range,
      body: new Response(bytes).body,
      json: async () => JSON.parse(new TextDecoder().decode(bytes)),
    };
  }
  async delete(keys) {
    for (const key of Array.isArray(keys) ? keys : [keys])
      this.values.delete(key);
  }
  async head(key) {
    const value = this.values.get(key);
    return value ? { key, size: value.bytes.length } : null;
  }
  async list({ prefix = "", cursor, limit = 1000 } = {}) {
    const keys = [...this.values.keys()]
        .filter((k) => k.startsWith(prefix) && (!cursor || k > cursor))
        .sort(),
      selected = keys.slice(0, limit);
    return {
      objects: selected.map((key) => ({ key })),
      truncated: keys.length > selected.length,
      cursor: selected.at(-1),
    };
  }
}
export function makeEnv() {
  return {
    ANALYST_DB: makeDb(),
    ANALYST_FILES: new MemoryR2(),
    ANALYST_JOBS: {
      sent: [],
      async send(message) {
        this.sent.push(message);
      },
    },
  };
}
