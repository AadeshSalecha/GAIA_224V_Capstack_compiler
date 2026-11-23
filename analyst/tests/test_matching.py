from datetime import datetime, timedelta, timezone
from dataclasses import replace
import os
from types import SimpleNamespace

import pytest
import psycopg
from psycopg.pq import TransactionStatus

from analyst.knowledge import KnowledgeUnavailable, _make_snapshot
from analyst.matching import _check_local_destination, match_live
from analyst.tests.test_knowledge import payload


@pytest.mark.parametrize("host,database", [
    ("db.mpraefffesshegofgfbr.supabase.co", "gaia_analyst_scratch"),
    ("localhost", "gaia224v"), ("localhost", "gaia_demo"), ("localhost", "gaia_internal"),
])
def test_production_or_shared_demo_databases_are_never_scratch(host,database):
    conn = SimpleNamespace(info=SimpleNamespace(host=host,dbname=database))
    with pytest.raises(KnowledgeUnavailable,match="dedicated loopback"):
        _check_local_destination(conn)


def test_unconfigured_scratch_is_actionable(monkeypatch):
    monkeypatch.delenv("LOCAL_SCRATCH_DB_URL", raising=False)
    snapshot = _make_snapshot(payload(),ttl_seconds=300)
    with pytest.raises(KnowledgeUnavailable,match="LOCAL_SCRATCH_DB_URL"):
        match_live({"slots":[]},snapshot=snapshot)


def test_expired_snapshot_never_reaches_engine_or_uses_baked_db():
    snapshot = replace(_make_snapshot(payload(),ttl_seconds=300), fetched_at=(datetime.now(timezone.utc)-timedelta(seconds=301)).isoformat())
    with pytest.raises(KnowledgeUnavailable,match="expired"):
        match_live({},snapshot=snapshot)


def test_caller_transaction_is_not_rolled_back(monkeypatch):
    class Connection:
        info=SimpleNamespace(host="localhost",dbname="gaia_analyst_scratch",transaction_status=TransactionStatus.INTRANS)
        def rollback(self): pytest.fail("Caller transaction must not be touched")
    with pytest.raises(KnowledgeUnavailable,match="idle dedicated"):
        match_live({},snapshot=_make_snapshot(payload(),ttl_seconds=300),local_connection=Connection())


def test_failed_lock_acquisition_cleans_its_own_transaction_on_caller_connection():
    calls = []
    class Connection:
        info = SimpleNamespace(host="localhost", dbname="gaia_analyst_scratch", transaction_status=TransactionStatus.IDLE)
        def execute(self, query, params=None):
            calls.append(str(query))
            if "pg_advisory_lock" in str(query):
                raise RuntimeError("Fixture lock timeout")
        def rollback(self):
            calls.append("ROLLBACK")
    with pytest.raises(RuntimeError, match="Fixture lock timeout"):
        match_live({}, snapshot=_make_snapshot(payload(), ttl_seconds=300), local_connection=Connection())
    assert calls[-1] == "ROLLBACK"
    assert not any("pg_advisory_unlock" in query for query in calls)


def test_match_always_uses_local_connection_rollback_no_llm_and_snapshot_details(monkeypatch):
    import analyst.matching as matching
    calls=[]
    class Connection:
        info=SimpleNamespace(host="localhost",dbname="gaia_analyst_scratch",transaction_status=TransactionStatus.IDLE)
        def execute(self,q,params=None): calls.append((q,params)); return None
        def rollback(self): calls.append(("ROLLBACK",None))
    conn=Connection()
    monkeypatch.setattr(matching,"initialize_scratch",lambda c:calls.append(("INITIALIZE",None)))
    monkeypatch.setattr(matching,"hydrate_snapshot",lambda c,s:calls.append(("HYDRATE",s.version)))
    def run(**kwargs):
        assert kwargs["conn"] is conn
        assert kwargs["commit"] is False and kwargs["llm_explain"] is False
        assert kwargs["config"] == {"weights":{"sector":2}}
        return {"notes":[],"slots":[{"results":[{"canonical_id":"test-provider"}]}]}
    monkeypatch.setattr(matching.pipeline,"run",run)
    stages=[]
    result=match_live({"name":"Confirmed fixture"},weights={"sector":2},local_connection=conn,snapshot=_make_snapshot(payload(),ttl_seconds=300),on_progress=stages.append)
    assert result["knowledge"]["source"] == "supabase"
    assert result["knowledge"]["fresh_at_match_start"] is True
    assert result["provider_details"]["test-provider"]["clauses"][0]["evidence_quote"] == "We provide senior debt."
    assert stages == ["loading_knowledge","preparing_match","screening_and_solving","assembling_evidence"]
    assert any("pg_advisory_unlock" in str(q) for q,_ in calls)
    assert sum(q=="ROLLBACK" for q,_ in calls)==2


def test_real_sql_z3_uses_validation_and_rolls_back_knowledge_and_request_rows():
    """Opt-in integration check against a dedicated empty local scratch database."""
    database_url = os.environ.get("ANALYST_TEST_SCRATCH_DB_URL")
    if not database_url:
        pytest.skip("Set ANALYST_TEST_SCRATCH_DB_URL to an isolated local analyst scratch database")
    deal = {"name":"Fixture only", "slots":[{"instrument":"instr:senior_debt"}]}
    fixture = payload()
    # A machine-extracted exclusion cannot silently become a human validation.
    restriction = dict(fixture["tables"]["kb.mandate_clause_current"][0])
    restriction.update(clause_id=2, polarity="excludes", evidence_quote="We exclude senior debt.")
    fixture["tables"]["kb.mandate_clause_current"].append(restriction)
    snapshot = _make_snapshot(fixture, ttl_seconds=300)
    with psycopg.connect(database_url) as conn:
        result = match_live(deal, snapshot=snapshot, local_connection=conn)
        assert result["slots"][0]["shortlisted"] == 1
        assert result["slots"][0]["judged"] == 1
        assert result["provider_details"]["test-provider"]["clauses"][1]["validated_at"] is None
        assert conn.info.transaction_status == TransactionStatus.IDLE
        for table in ("gaia.provider", "kb.mandate_clause", "run.deal", "run.match_run", "run.match_result"):
            assert conn.execute(f"SELECT count(*) FROM {table}").fetchone()[0] == 0
        conn.rollback()
        restriction["validated_at"] = "2026-11-23T00:00:00+00:00"
        validated = match_live(deal, snapshot=_make_snapshot(fixture, ttl_seconds=300), local_connection=conn)
        assert validated["slots"][0]["shortlisted"] == 0
        assert validated["slots"][0]["judged"] == 0
        assert validated["knowledge"]["version"] != result["knowledge"]["version"]
        assert conn.execute("SELECT count(*) FROM gaia.provider").fetchone()[0] == 0
        assert conn.execute("SELECT count(*) FROM run.deal").fetchone()[0] == 0
