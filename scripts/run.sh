#!/bin/bash
# Start everything needed to use the web app: Docker, the database, then the server on http://localhost:8000.
# On first start it restores the database from the committed dump. It does not rebuild it; use ./scripts/build_all.sh
# only after a curation change.
set -euo pipefail
cd "$(dirname "$0")/.."
if ! docker info >/dev/null 2>&1; then
  echo "Starting Docker Desktop..."; open -a Docker
  until docker info >/dev/null 2>&1; do sleep 3; done
fi
docker compose up -d >/dev/null 2>&1
echo "Waiting for the database..."
until docker exec gaia224v-db pg_isready -U gaia -q 2>/dev/null; do sleep 2; done
# first start on this machine (empty pgdata/): restore the committed dump
if [ -z "$(docker exec gaia224v-db psql -U gaia -d gaia224v -qAt -c "select 1 from pg_namespace where nspname = 'gaia'")" ]; then
  echo "Restoring the database from data/db/gaia224v.sql.gz (about a minute)..."
  gunzip -c data/db/gaia224v.sql.gz | docker exec -i gaia224v-db psql -U gaia -d gaia224v -q -v ON_ERROR_STOP=1 >/dev/null
fi
.venv/bin/python scripts/upgrade_local.py
old=$(lsof -tiTCP:8000 -sTCP:LISTEN 2>/dev/null || true)
if [ -n "$old" ]; then kill $old; sleep 1; fi
echo "Open http://localhost:8000"
exec .venv/bin/python -m uvicorn capstack.app:app --port 8000
