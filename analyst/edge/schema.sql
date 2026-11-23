-- Private analyst application state. This D1 database is separate from Supabase.
CREATE TABLE IF NOT EXISTS opportunities (
  id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'draft',
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  expires_at TEXT NOT NULL,
  revision INTEGER NOT NULL DEFAULT 0,
  active_job TEXT,
  deleted INTEGER NOT NULL DEFAULT 0,
  data TEXT NOT NULL DEFAULT '{}'
);
CREATE INDEX IF NOT EXISTS opportunities_updated ON opportunities(deleted, updated_at DESC);
CREATE INDEX IF NOT EXISTS opportunities_expiry ON opportunities(expires_at);
CREATE TABLE IF NOT EXISTS analyst_jobs (
  id TEXT PRIMARY KEY,
  opportunity_id TEXT NOT NULL REFERENCES opportunities(id),
  kind TEXT NOT NULL CHECK(kind IN ('extract','synthesize','match')),
  status TEXT NOT NULL DEFAULT 'queued',
  stage TEXT NOT NULL DEFAULT 'queued',
  error TEXT,
  payload_key TEXT NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  attempts INTEGER NOT NULL DEFAULT 0,
  lease_owner TEXT,
  lease_until TEXT
);
CREATE INDEX IF NOT EXISTS analyst_jobs_opportunity ON analyst_jobs(opportunity_id, created_at DESC);
