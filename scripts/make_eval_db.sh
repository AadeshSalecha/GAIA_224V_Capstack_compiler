#!/bin/sh
# Recreate the evaluation copy of the database (gaia224v_eval) from the main one (gaia224v), then hold out the test deals.
# The main database is only read (pg_dump). Do not use `create database ... template gaia224v`: it crashed the server once.
#   ./scripts/make_eval_db.sh
set -e
cd "$(dirname "$0")/.."
C=gaia224v-db
EVAL=gaia224v_eval
MAIN=gaia224v
# With Docker (the laptop) the tools run inside the container; without it (a cloud machine set up by
# scripts/cloud_setup.sh) they run directly against the server on 127.0.0.1:5433.
if docker exec "$C" true >/dev/null 2>&1; then
  pg() { docker exec "$C" "$@"; }
else
  export PGHOST=127.0.0.1 PGPORT=5433 PGPASSWORD=gaia_local
  pg() { "$@"; }
fi
psql_pg() { pg psql -U gaia -d postgres -v ON_ERROR_STOP=1 -qAt "$@"; }

echo "1/5 terminating connections to $EVAL"
psql_pg -c "select count(pg_terminate_backend(pid)) from pg_stat_activity where datname = '$EVAL' and pid <> pg_backend_pid()" >/dev/null
echo "2/5 dropping and creating $EVAL"
psql_pg -c "drop database if exists $EVAL"
psql_pg -c "create database $EVAL template template0"
# JIT and parallel query off: the container crashed under load with them on (see the course evaluation on branch archive/cs224v)
psql_pg -c "alter database $EVAL set jit = off"
psql_pg -c "alter database $EVAL set max_parallel_workers_per_gather = 0"
echo "3/5 copying $MAIN into $EVAL (pg_dump | psql)"
pg sh -c "pg_dump -U gaia -d $MAIN | psql -q -U gaia -d $EVAL >/dev/null"     # errors, if any, still print
echo "4/5 checking the copy"
for t in gaia.provider gaia.deal_history kb.mandate_clause kb.vocab_term; do
  a=$(pg psql -U gaia -d $MAIN -qAt -c "select count(*) from $t")
  b=$(pg psql -U gaia -d $EVAL -qAt -c "select count(*) from $t")
  echo "   $t: main $a, eval $b"
  [ "$t" = kb.mandate_clause ] || [ "$a" = "$b" ] || { echo "copy incomplete for $t"; exit 1; }
done
echo "5/5 holding out the test deals (eval/prepare_heldout.py)"
.venv/bin/python eval/prepare_heldout.py
