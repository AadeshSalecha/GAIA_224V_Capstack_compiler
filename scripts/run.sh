#!/bin/sh
# Start everything needed to use the web app: Docker, the database, then the server on http://localhost:8000.
# It does not rebuild the database; use ./scripts/build_all.sh only after a new snapshot or a curation change.
cd "$(dirname "$0")/.."
if ! docker info >/dev/null 2>&1; then
  echo "Starting Docker Desktop..."; open -a Docker
  until docker info >/dev/null 2>&1; do sleep 3; done
fi
docker compose up -d >/dev/null 2>&1
echo "Waiting for the database..."
until docker exec gaia224v-db pg_isready -U gaia -q 2>/dev/null; do sleep 2; done
old=$(lsof -tiTCP:8000 -sTCP:LISTEN 2>/dev/null); [ -n "$old" ] && kill $old && sleep 1
echo "Open http://localhost:8000"
exec .venv/bin/python -m uvicorn capstack.app:app --port 8000
