"""Opt-in checks against an isolated rebuilt compiler_genesis_* database."""
import os
from pathlib import Path
import sys
from urllib.parse import urlparse

import psycopg
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import genesis
from capstack.shortlist import shortlist


@pytest.fixture
def connection():
    url = os.environ.get("GENESIS_TEST_DB_URL")
    if not url:
        pytest.skip("set GENESIS_TEST_DB_URL to an isolated rebuilt compiler_genesis_* database")
    parsed = urlparse(url)
    assert parsed.path.startswith("/compiler_genesis_")
    assert parsed.hostname in ("127.0.0.1","localhost","172.17.0.2")
    with psycopg.connect(url) as c:
        assert c.execute("select current_database()").fetchone()[0].startswith("compiler_genesis_")
        yield c
        c.rollback()


def test_shared_registry_has_logical_provider_views(connection):
    for name in ("provider_alias","provider_id_map","provider_relation"):
        assert connection.execute("select relkind from pg_class where oid=%s::regclass",("gaia."+name,)).fetchone()[0] == "v"
    assert connection.execute("""select count(*) from gaia.provider p
              left join gaia.institution i using(canonical_id) where i.canonical_id is null""").fetchone()[0] == 0


def test_approved_duplicate_provider_cannot_supply_capital_twice(connection):
    cur = connection.cursor()
    deal = cur.execute("insert into run.deal(name,brief) values('Synthetic identity check','Synthetic brief') returning deal_id").fetchone()[0]
    cur.execute("insert into run.deal_fact(deal_id,field,value_term,state) values(%s,'geography','geo:pakistan','observed')",(deal,))
    rows = shortlist(cur,deal,"instr:guarantee",keep_eliminated=True)
    ids = [row["canonical_id"] for row in rows]
    assert len(ids) == len(set(ids))
    for merge in genesis.load()["same_entity_merges"]:
        assert merge["from_id"] not in ids
    assert "TARA-01054" in ids


def test_sql_branch_restriction_is_not_global(connection):
    cur = connection.cursor()
    cid = "TARA-01054"
    cur.execute("""insert into kb.mandate_clause(canonical_id,field,polarity,value_term,state,captured_at,
                   confidence,source_kind,extractor,validated_at,scope_type,country_scope,source_scope_key)
                   values(%s,'instrument','excludes','instr:guarantee','observed',now(),'high','gaia_field',
                   'synthetic:test',now(),'branch','Vietnam','synthetic-vietnam-branch')""",(cid,))
    deal = cur.execute("insert into run.deal(name,brief) values('Synthetic scope check','Synthetic brief') returning deal_id").fetchone()[0]
    cur.execute("insert into run.deal_fact(deal_id,field,value_term,state) values(%s,'geography','geo:pakistan','observed')",(deal,))
    pakistan = {row["canonical_id"]:row for row in shortlist(cur,deal,"instr:guarantee",keep_eliminated=True)}
    assert not pakistan[cid]["hard_conflict"]
    cur.execute("update run.deal_fact set value_term='geo:vietnam' where deal_id=%s",(deal,))
    vietnam = {row["canonical_id"]:row for row in shortlist(cur,deal,"instr:guarantee",keep_eliminated=True)}
    assert vietnam[cid]["hard_conflict"]
