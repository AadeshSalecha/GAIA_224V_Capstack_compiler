#!/bin/bash
set -euo pipefail
docker-entrypoint.sh postgres -c listen_addresses=127.0.0.1 -c jit=off -c max_parallel_workers_per_gather=0 >/tmp/postgres-build.log 2>&1 &
PG_PID=$!
trap 'kill "$PG_PID" 2>/dev/null || true' EXIT
for i in {1..120}; do
  if pg_isready -h 127.0.0.1 -U gaia -d postgres >/dev/null 2>&1; then break; fi
  sleep 0.25
done
export PGHOST=127.0.0.1 PGUSER=gaia PGPASSWORD=demo-local-only
createdb -T template0 -O gaia gaia_internal
python /tmp/setup/restore.py /tmp/source.sql.gz | psql -d gaia_internal -q -v ON_ERROR_STOP=1 >/dev/null
psql -d gaia_internal -q -v ON_ERROR_STOP=1 <<'SQL'
truncate run.match_run, run.deal cascade;
alter database gaia_internal set jit=off;
alter database gaia_internal set max_parallel_workers_per_gather=0;
SQL
dropdb gaia_demo
python - <<'CHECK'
from demo.app import health, match, Match
from capstack.db import connect
h=health()
assert h['mode']=='internal-evaluated-database' and h['providers']>4000
r=match(Match(deal={'name':'QA illustrative solar','country':'geo:vietnam','sectors':['sector:power_ci_solar'],'slots':[{'instrument':'instr:senior_debt','amount_usd':12000000,'tenor_years':7}]}))
assert len(r['slots'][0]['results'])==300
with connect() as c:
    assert c.execute('select count(*) from run.deal').fetchone()[0]==0
print('Internal build QA passed:', h['providers'], 'provider records;', h['clauses'], 'clauses;300 results; no stored request.')
CHECK
gosu postgres pg_ctl -D "$PGDATA" -m fast -w stop
wait "$PG_PID"
trap - EXIT
