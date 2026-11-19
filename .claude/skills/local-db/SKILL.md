---
name: local-db
description: Start, query, restore, rebuild or re-dump the local Postgres database (gaia224v and the evaluation copy gaia224v_eval). Use before any task that reads or changes the local database, after pulling a new dump, or after changing data that must be committed.
---

# Local database

Postgres 16 on `127.0.0.1:5433`, database `gaia224v`, user `gaia`, password `gaia_local` (`LOCAL_DB_URL` in `.env`). With Docker (a laptop) it runs in container `gaia224v-db`, with its data in `pgdata/`; in a cloud session it runs directly, started by the SessionStart hook. A laptop need not keep the database: `./scripts/run.sh` restores `gaia224v` from the dump on first start (empty `pgdata/`), then starts the web app. The evaluation copy is not restored; build it with `./scripts/make_eval_db.sh`.

| Task | Command |
|---|---|
| Start it (laptop; restores on first start) | `./scripts/run.sh` |
| Start it (cloud) | `./scripts/pg_up.sh` |
| Query | `PGPASSWORD=gaia_local psql -h 127.0.0.1 -p 5433 -U gaia -d gaia224v` |
| Remove the local copy (laptop) | `docker compose down`, then delete `pgdata/` |
| Restore from the committed dump (laptop) | remove the local copy, then `./scripts/run.sh` |
| Restore from the committed dump (cloud) | drop both databases (below), then `./scripts/cloud_setup.sh` |
| Rebuild from the CSV snapshot (no API calls) | `./scripts/build_all.sh` |
| Rebuild the evaluation copy | `./scripts/make_eval_db.sh` |
| Re-dump after a change you will commit | `PGPASSWORD=gaia_local pg_dump -h 127.0.0.1 -p 5433 -U gaia -d gaia224v \| gzip -9 > data/db/gaia224v.sql.gz` |

Drop both databases before a restore in a cloud session:

```bash
PGPASSWORD=gaia_local psql -h 127.0.0.1 -p 5433 -U gaia -d postgres -c "drop database if exists gaia224v_eval" -c "drop database if exists gaia224v"
```

## Rules

- The dump in `data/db/` is the shared state. If you change the database and commit code or curation that depends on it, re-dump in the same commit, and say what changed in the commit message.
- Schema changes go in `db/schema.sql` and must also be applied to the live database; check the dump restores into an empty database.
- `run.*` holds match runs; it can be truncated without loss of knowledge.
- Held-out deals exist only in `gaia224v_eval`. Never copy them into `gaia224v`.
- Before researching a provider again (web or text), check `kb.extraction_log`: one row per earlier attempt, including those that found nothing.

What the tables mean: `docs/08_as_built.md` ("What is in the database") and `db/schema.sql`.
