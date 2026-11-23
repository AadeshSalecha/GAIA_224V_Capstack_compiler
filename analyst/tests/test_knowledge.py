from datetime import datetime, timezone

import pytest

from analyst.knowledge import (
    PROJECT_ID, QUERY_SPECS, KnowledgeUnavailable, _make_snapshot, _read_source,
    clear_snapshot_cache, get_snapshot, provider_details,
)


def payload():
    """Small, explicit unit fixture; never passed off as production data."""
    rows = {spec.table: [] for spec in QUERY_SPECS}
    rows["gaia.snapshot"] = [{"snapshot_id": 1, "taken_at": "2026-11-12T00:00:00+00:00", "source": "test"}]
    rows["gaia.provider"] = [{
        "canonical_id": "test-provider", "name": "Test institution", "category": "Asset Manager / Fund",
        "is_capital_provider": True, "home_market": "Vietnam", "is_global": False,
        "in_focus_cohort": True, "scope_reason": "core", "description": "Unit test fixture",
        "mandate_text": None, "website": "https://example.invalid", "is_verified": False,
        "captured_at": "2026-11-12T00:00:00+00:00", "snapshot_id": 1,
    }]
    rows["kb.vocab_term"] = [{"term_id": "instr:senior_debt", "kind": "instrument", "label": "Senior debt", "parent_id": None, "gaia_label_id": None}]
    rows["kb.vocab_ancestor"] = [{"term_id": "instr:senior_debt", "ancestor_id": "instr:senior_debt", "depth": 0}]
    rows["gaia.provider_alias"] = [{"canonical_id": "test-provider", "alias": "Test fund", "alias_norm": "test fund", "kind": "acronym"}]
    rows["kb.mandate_clause_current"] = [{
        "clause_id": 1, "canonical_id": "test-provider", "field": "instrument", "polarity": "allows",
        "value_term": "instr:senior_debt", "value_min": None, "value_max": None, "value_text": None,
        "slot": None, "state": "observed", "as_of": None, "captured_at": "2026-11-12T00:00:00+00:00",
        "confidence": "high", "source_kind": "stated_mandate", "evidence_quote": "We provide senior debt.",
        "evidence_url": "https://example.invalid/mandate", "extractor": "test", "validated_at": None,
    }]
    return {"tables": rows, "metadata": {
        "source": "supabase", "project_id": PROJECT_ID,
        "snapshot_at": datetime.now(timezone.utc).isoformat(),
        "transaction_read_only": True, "isolation": "repeatable read",
    }}


@pytest.fixture(autouse=True)
def no_cache():
    clear_snapshot_cache()
    yield
    clear_snapshot_cache()


def test_missing_runtime_credential_fails_without_local_fallback(monkeypatch):
    monkeypatch.delenv("SUPABASE_READONLY_DB_URL", raising=False)
    with pytest.raises(KnowledgeUnavailable, match="not configured"):
        get_snapshot()


def test_fixed_allowlist_excludes_personal_raw_and_runtime_tables():
    names = {spec.table for spec in QUERY_SPECS}
    assert names <= {"gaia.snapshot", "gaia.label", "gaia.provider", "kb.vocab_term", "kb.vocab_ancestor", "gaia.provider_alias", "gaia.label_score", "gaia.deal_history", "kb.mandate_clause_current"}
    assert all(not any(word in column for word in ("contact", "decision_maker", "counterparty"))
               for spec in QUERY_SPECS for column in spec.columns)


def test_trusted_transport_produces_immutable_versioned_snapshot():
    source = payload()
    snapshot = get_snapshot(load_remote_rows=lambda specs: source)
    assert snapshot.provenance()["source"] == "supabase"
    assert snapshot.version.startswith("sha256:")
    assert snapshot.vocab["terms"]["instrument"] == ["instr:senior_debt"]
    assert provider_details(snapshot, "test-provider")["clauses"][0]["validated_at"] is None
    assert provider_details(snapshot, "test-provider")["aliases"] == ["Test fund"]
    with pytest.raises(TypeError):
        snapshot.tables["gaia.provider"][0]["name"] = "mutated"
    source["tables"]["gaia.provider"][0]["name"] = "changed after read"
    assert snapshot.tables["gaia.provider"][0]["name"] == "Test institution"


def test_cache_reuses_content_without_inventing_new_fetched_timestamp():
    calls = []
    def transport(specs):
        calls.append(specs)
        return payload()
    first = get_snapshot(load_remote_rows=transport)
    second = get_snapshot(load_remote_rows=transport)
    assert second is first and second.fetched_at == first.fetched_at and len(calls) == 1
    fresh = get_snapshot(load_remote_rows=transport, force=True)
    assert fresh is not first and fresh.version == first.version and len(calls) == 2


def test_zero_ttl_disables_cache_but_not_immediate_matching():
    def transport(specs): return payload()
    first = get_snapshot(load_remote_rows=transport, ttl_seconds=0)
    assert not first.provenance()["stale"]
    assert get_snapshot(load_remote_rows=transport, ttl_seconds=0) is not first


def test_failed_explicit_refresh_invalidates_previous_cache_and_redacts_error():
    state = {"broken": False}
    def transport(specs):
        if state["broken"]:
            raise RuntimeError("postgres://secret-user:secret-password@private-host/db")
        return payload()
    get_snapshot(load_remote_rows=transport)
    state["broken"] = True
    for force in (True, False):
        with pytest.raises(KnowledgeUnavailable) as error:
            get_snapshot(load_remote_rows=transport, force=force)
        assert "secret" not in str(error.value)


@pytest.mark.parametrize("change", [
    lambda p: p["metadata"].update(project_id="wrong-project"),
    lambda p: p["metadata"].update(transaction_read_only=False),
    lambda p: p["metadata"].update(isolation="read committed"),
    lambda p: p["metadata"].update(snapshot_at="not-a-timestamp"),
    lambda p: p["tables"].pop("kb.vocab_term"),
    lambda p: p["tables"].update({"warm_private.people": []}),
    lambda p: p["tables"]["gaia.provider"][0].update(contact_email="must-not-be-loaded"),
    lambda p: p["tables"].update({"gaia.provider": []}),
])
def test_bad_source_metadata_schema_or_empty_universe_fails_closed(change):
    data = payload(); change(data)
    with pytest.raises(KnowledgeUnavailable):
        get_snapshot(load_remote_rows=lambda specs: data)


def test_contents_change_version_but_retrieval_time_does_not():
    p = payload(); a = _make_snapshot(p, ttl_seconds=300)
    p["metadata"]["snapshot_at"] = datetime.now(timezone.utc).isoformat()
    b = _make_snapshot(p, ttl_seconds=300)
    assert a.version == b.version
    p["tables"]["kb.mandate_clause_current"][0]["validated_at"] = "2026-11-23T00:00:00+00:00"
    c = _make_snapshot(p, ttl_seconds=300)
    assert a.version != c.version


class Cursor:
    def __init__(self, rows): self.rows = rows
    def fetchone(self): return self.rows[0] if self.rows else None
    def fetchall(self): return self.rows


class SourceConnection:
    def __init__(self, data, *, privileged=False, schema_write=False, table_write=False):
        self.data, self.privileged, self.calls, self.rolled_back = data, privileged, [], False
        self.schema_write, self.table_write = schema_write, table_write
    def __enter__(self): return self
    def __exit__(self, *args): pass
    def execute(self, query, params=None):
        text = query if isinstance(query, str) else query.as_string()
        self.calls.append((text, params))
        if "FROM pg_roles" in text:
            return Cursor([{"read_only": "on", "isolation": "repeatable read", "snapshot_at": datetime.now(timezone.utc), "rolsuper": self.privileged, "rolbypassrls": False, "schema_write":self.schema_write, "table_write":self.table_write}])
        if text.startswith("SELECT") and "FROM \"" in text:
            table = text.split('FROM "',1)[1].split(' ORDER',1)[0].replace('"','')
            return Cursor(self.data["tables"][table])
        return Cursor([])
    def rollback(self): self.rolled_back = True


def test_direct_source_transaction_is_read_only_consistent_bounded_and_tls():
    conn = SourceConnection(payload()); options = {}
    def factory(**kwargs): options.update(kwargs); return conn
    result = _read_source(f"postgresql://runtime:private@db.{PROJECT_ID}.supabase.co/postgres", factory)
    assert conn.calls[0][0] == "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
    assert conn.rolled_back
    assert "default_transaction_read_only=on" in options["options"]
    assert options["sslmode"] == "require"
    assert all("LIMIT %s" in q and parameters[0] > 0 for q,parameters in conn.calls if "FROM \"" in q)
    assert set(result["tables"]) == {spec.table for spec in QUERY_SPECS}


def test_direct_source_rejects_privileged_role_without_reading_tables():
    conn = SourceConnection(payload(), privileged=True)
    with pytest.raises(KnowledgeUnavailable, match="SELECT-only"):
        _read_source(f"postgresql://postgres:private@db.{PROJECT_ID}.supabase.co/postgres", lambda **kwargs: conn)
    assert not any('FROM "gaia"' in q for q,_ in conn.calls)


@pytest.mark.parametrize("privilege", ["schema_write", "table_write"])
def test_source_requires_effective_select_only_grants(privilege):
    conn = SourceConnection(payload(), **{privilege:True})
    with pytest.raises(KnowledgeUnavailable, match="Required grants: CONNECT") as error:
        _read_source(f"postgresql://runtime:private@db.{PROJECT_ID}.supabase.co/postgres", lambda **kwargs: conn)
    assert "kb.mandate_clause_current" in str(error.value)
    assert "private" not in str(error.value)
    assert not any('FROM "gaia"' in q for q,_ in conn.calls)


def test_source_timeout_cannot_be_removed_by_supplied_connection_options():
    conn = SourceConnection(payload()); options = {}
    def factory(**kwargs): options.update(kwargs); return conn
    _read_source(f"postgresql://runtime:private@db.{PROJECT_ID}.supabase.co/postgres?connect_timeout=0", factory)
    assert options["connect_timeout"] == "15"


@pytest.mark.parametrize("url", [
    "postgresql://u:secret@localhost/gaia224v", "postgresql://u:secret@db.other.supabase.co/postgres",
    f"postgresql://u:secret@db.{PROJECT_ID}.supabase.co/postgres?sslmode=disable",
])
def test_wrong_project_or_insecure_connection_is_rejected_without_connecting(url):
    with pytest.raises(KnowledgeUnavailable) as error:
        _read_source(url, lambda **kwargs: pytest.fail("Must reject before connecting"))
    assert "secret" not in str(error.value)
