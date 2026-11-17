#!/bin/bash
set -euo pipefail
docker-entrypoint.sh postgres -c listen_addresses=127.0.0.1 -c jit=off -c max_parallel_workers_per_gather=0 >/tmp/postgres.log 2>&1 &
PG_PID=$!
trap 'kill "$PG_PID" "${APP_PID:-}" 2>/dev/null || true' EXIT TERM INT
for i in {1..120}; do
 if pg_isready -h 127.0.0.1 -U gaia -d gaia_demo >/dev/null 2>&1; then break; fi
 if ! kill -0 "$PG_PID" 2>/dev/null; then cat /tmp/postgres.log; exit 1; fi
 sleep 0.25
done
if [ "${1:-}" = "--prepare" ]; then
  python /app/demo/seed.py
  gosu postgres pg_ctl -D "$PGDATA" -m fast -w stop
  wait "$PG_PID"
  trap - EXIT TERM INT
  exit 0
fi
uvicorn demo.app:app --host 0.0.0.0 --port 8080 --workers 1 &
APP_PID=$!
wait -n "$PG_PID" "$APP_PID"
