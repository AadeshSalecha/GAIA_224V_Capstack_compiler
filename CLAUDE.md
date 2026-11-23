@AGENTS.md

## Claude Code specifics

- **Hooks** (`.claude/settings.json`):
  - `session-start.sh`: in cloud sessions, starts Postgres and keeps `.venv` in step with `requirements.txt`.
  - `guard.py`:
    - blocks edits to raw snapshots, the dump, the frozen test set and `.env`;
    - asks before any write to Supabase, through `psql` or the Supabase connector.
- **Skills** (`.claude/skills/`):
  - `local-db`: start, query, restore, rebuild or re-dump the local database.
  - `evaluate`: run the benchmark when changing ranking or adding an engine.
- **Supabase.** It serves what the local build produces; the build never imports from it. To read the knowledge layer or the warm tables there, or for planned writes, prefer `psql "$SUPABASE_DB_URL"` (or `scripts/sb.py` for read-only queries); it is far cheaper in tokens than the Supabase connector. Use the connector for branches, advisors and logs.
- **Cloudflare.** The Cloudflare connector reaches Hyfin's Workers and R2. Nothing of this project is deployed there yet.
