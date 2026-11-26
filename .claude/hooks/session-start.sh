#!/bin/bash
# Cloud sessions only: make sure the local database is running and the Python packages match requirements.txt.
# A fresh container normally gets both from the environment's setup script (scripts/cloud_setup.sh); this hook
# covers resumed sessions, where Postgres is not running, and changes to requirements.txt.
set -euo pipefail
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
cd "${CLAUDE_PROJECT_DIR:-.}"
log=/tmp/capstack-session-start.log

if ! command -v psql >/dev/null 2>&1 || [ ! -x .venv/bin/python ]; then
  ./scripts/cloud_setup.sh >"$log" 2>&1        # first setup on this container: a few minutes
fi
./scripts/pg_up.sh >>"$log" 2>&1
if ! psql -h 127.0.0.1 -p 5433 -U postgres -qAt -c "select 1 from pg_database where datname = 'gaia224v'" | grep -q 1; then
  ./scripts/cloud_setup.sh >>"$log" 2>&1       # database not restored yet
fi

# Reinstall the Python packages only when requirements.txt (or this hook) changed since the last install.
hashes=.venv/.session-start.sha256
if ! sha256sum --check --status "$hashes" 2>/dev/null; then
  rm -f "$hashes"
  .venv/bin/pip install -q -r requirements.txt >>"$log" 2>&1
  sha256sum .claude/hooks/session-start.sh requirements.txt > "$hashes"
fi

.venv/bin/python scripts/upgrade_local.py >>"$log" 2>&1
n=$(psql -h 127.0.0.1 -p 5433 -U postgres -d gaia224v -qAt -c "select count(*) from gaia.provider")
d=$(psql -h 127.0.0.1 -p 5433 -U postgres -d gaia224v -qAt -c "select count(*) from gaia.deal_history")
echo "Local database gaia224v is up on 127.0.0.1:5433 ($n providers, $d deals). Setup log: $log"
