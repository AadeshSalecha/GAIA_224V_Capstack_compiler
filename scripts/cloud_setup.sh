#!/bin/bash
# Set up this project on a fresh Linux machine without Docker (a Claude Code cloud environment).
# Installs Postgres and the Python packages, restores the database from data/db/gaia224v.sql.gz and
# rebuilds the evaluation copy. Safe to re-run. Needs ANTHROPIC_API_KEY in the environment for the LLM steps.
#   ./scripts/cloud_setup.sh
set -euo pipefail
cd "$(dirname "$0")/.."
SUDO=""; [ "$(id -u)" = 0 ] || SUDO="sudo"

echo "== Postgres"
if ! command -v psql >/dev/null 2>&1 || ! ls /usr/share/postgresql/*/extension/unaccent.control >/dev/null 2>&1; then
  $SUDO apt-get update -qq && $SUDO DEBIAN_FRONTEND=noninteractive apt-get install -y -qq postgresql postgresql-client postgresql-contrib >/dev/null
fi
./scripts/pg_up.sh
P="psql -h 127.0.0.1 -p 5433 -U postgres -qAt"
$P -c "select 1 from pg_roles where rolname = 'gaia'" | grep -q 1 || $P -c "create role gaia login superuser password 'gaia_local'"
if ! $P -c "select 1 from pg_database where datname = 'gaia224v'" | grep -q 1; then
  echo "== restoring the database (about a minute)"
  $P -c "create database gaia224v owner gaia template template0"
  gunzip -c data/db/gaia224v.sql.gz | psql -h 127.0.0.1 -p 5433 -U gaia -d gaia224v -q -v ON_ERROR_STOP=1 >/dev/null
fi
$P -d gaia224v -c "select count(*) || ' providers' from gaia.provider"

echo "== Python"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
[ -f .env ] || printf 'LOCAL_DB_URL=postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v\n' > .env   # the API key comes from the environment
.venv/bin/python scripts/upgrade_local.py
.venv/bin/python -m pytest -q tests 2>&1 | tail -1

echo "== evaluation copy"
if ! $P -c "select 1 from pg_database where datname = 'gaia224v_eval'" | grep -q 1; then
  cp eval/results/heldout_deals.csv /tmp/heldout_deals.before.csv
  ./scripts/make_eval_db.sh
  cmp -s eval/results/heldout_deals.csv /tmp/heldout_deals.before.csv && echo "held-out set unchanged" || echo "WARNING: the held-out set differs from the committed one"
fi
echo "ready. Web app: .venv/bin/python -m uvicorn capstack.app:app --port 8000"
