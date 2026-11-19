#!/bin/bash
# Load the local gaia and kb schemas into a target database and run archive/supabase_cutover.sql, in one transaction.
# Usage: scripts/supabase_cutover.sh <target-url>
#   Rehearse against a restored copy of the Supabase backup first; then pass "$SUPABASE_DB_URL".
# Needs pg_dump/psql 17 or newer on PATH (macOS: brew install libpq; PATH=/opt/homebrew/opt/libpq/bin:$PATH).
# The source is the local database (LOCAL_DB_URL, default the Docker/cloud Postgres on 127.0.0.1:5433).
set -euo pipefail
cd "$(dirname "$0")/.."
TARGET="${1:?target database url}"
SOURCE="${LOCAL_DB_URL:-postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v}"
TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
pg_dump "$SOURCE" -n gaia -n kb --no-owner --no-privileges -f "$TMP/gaia_kb.sql"
psql "$TARGET" -X -q -1 -v ON_ERROR_STOP=1 -f "$TMP/gaia_kb.sql" -f archive/supabase_cutover.sql >/dev/null
echo "cut-over applied"
