#!/bin/bash
# Start the local Postgres on 127.0.0.1:5433 without Docker, creating the data directory on first use.
# Used by scripts/cloud_setup.sh and the Claude SessionStart hook. Safe to re-run. Needs Postgres installed.
set -e
PGBIN=$(dirname "$(ls /usr/lib/postgresql/*/bin/initdb 2>/dev/null | sort -V | tail -1)")
[ "$PGBIN" != "." ] || PGBIN=$(dirname "$(command -v initdb)")
export PATH="$PGBIN:$PATH"
# as root the server runs as the postgres user, which cannot enter /root
if [ "$(id -u)" = 0 ]; then PGDATA_DIR="${PGDATA_DIR:-/var/lib/postgresql/pgdata_gaia}"; else PGDATA_DIR="${PGDATA_DIR:-$HOME/pgdata_gaia}"; fi
run_pg() { if [ "$(id -u)" = 0 ]; then su postgres -c "PATH=$PGBIN:\$PATH $*"; else eval "$*"; fi; }
if [ ! -f "$PGDATA_DIR/PG_VERSION" ]; then
  mkdir -p "$PGDATA_DIR"
  [ "$(id -u)" = 0 ] && chown -R postgres "$PGDATA_DIR"
  run_pg "initdb -D $PGDATA_DIR -U postgres --auth=trust >/dev/null"
fi
if ! pg_isready -h 127.0.0.1 -p 5433 -q; then
  run_pg "pg_ctl -D $PGDATA_DIR -o '-p 5433 -c listen_addresses=127.0.0.1 -c jit=off -c max_parallel_workers_per_gather=0' -l $PGDATA_DIR/server.log -w start >/dev/null"
fi
