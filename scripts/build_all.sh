#!/bin/sh
# Rebuild the local database from the latest CSV snapshot. Safe to re-run: every step truncates and reloads.
# Does not touch Supabase. The snapshot (data/snapshot/2026-11-12/) is committed; the script that exported it is archived.
set -e
cd "$(dirname "$0")/.."
PY=.venv/bin/python
$PY scripts/load_gaia.py "$@"
# interviews before deals: they add provider aliases (e.g. "AIIB") that deal-name resolution needs
[ -f scripts/load_interviews.py ] && $PY scripts/load_interviews.py
$PY scripts/load_deals.py "$@"
[ -f scripts/build_clauses.py ] && $PY scripts/build_clauses.py
# restore LLM-extracted clauses saved by `scripts/llm_clauses_io.py export` (no API calls)
$PY scripts/llm_clauses_io.py import
# re-apply human validations kept in data/curation/validations.csv
$PY scripts/validations.py apply
$PY scripts/review_restrictions.py reapply
exit 0
