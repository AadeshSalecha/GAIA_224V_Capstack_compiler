"""Read a bounded, consistent knowledge snapshot from production without writing it.

The app credential is separate from the connector used by developers. No dump or
local database is a fallback for this module. Only institution-level fields used
by matching are selected; contact, warm-intro and raw-document tables are absent.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime, timezone
from decimal import Decimal
import hashlib
import json
import os
import threading
from types import MappingProxyType
from typing import Any, Callable, Mapping

import psycopg
from psycopg import sql
from psycopg.conninfo import conninfo_to_dict
from psycopg.rows import dict_row


PROJECT_ID = "mpraefffesshegofgfbr"
MAX_CACHE_TTL = 300
MAX_SNAPSHOT_BYTES = 64 * 1024 * 1024


class KnowledgeUnavailable(RuntimeError):
    """An actionable, credential-free failure that is safe to show in the app."""


@dataclass(frozen=True)
class QuerySpec:
    table: str
    columns: tuple[str, ...]
    order_by: tuple[str, ...]
    max_rows: int

    def select_sql(self) -> sql.Composed:
        schema, relation = self.table.split(".")
        return sql.SQL("SELECT {} FROM {}.{} ORDER BY {} LIMIT %s").format(
            sql.SQL(", ").join(map(sql.Identifier, self.columns)),
            sql.Identifier(schema), sql.Identifier(relation),
            sql.SQL(", ").join(map(sql.Identifier, self.order_by)),
        )


# Every remote identifier comes from this fixed allowlist, never a request value.
QUERY_SPECS = (
    QuerySpec("gaia.snapshot", ("snapshot_id", "taken_at", "source"), ("snapshot_id",), 10000),
    QuerySpec("gaia.label", ("label_id", "kind", "group_name", "description"), ("label_id",), 10000),
    QuerySpec("gaia.provider", (
        "canonical_id", "name", "category", "is_capital_provider", "home_market", "is_global",
        "in_focus_cohort", "scope_reason", "description", "mandate_text", "website", "is_verified",
        "captured_at", "snapshot_id",
    ), ("canonical_id",), 25000),
    QuerySpec("kb.vocab_term", (
        "term_id", "kind", "label", "parent_id", "gaia_label_id",
    ), ("term_id",), 10000),
    QuerySpec("kb.vocab_ancestor", ("term_id", "ancestor_id", "depth"), ("term_id", "ancestor_id"), 100000),
    QuerySpec("gaia.provider_alias", (
        "canonical_id", "alias", "alias_norm", "kind",
    ), ("canonical_id", "alias_norm"), 100000),
    QuerySpec("gaia.label_score", (
        "canonical_id", "label_id", "p", "basis", "run",
    ), ("canonical_id", "label_id"), 250000),
    QuerySpec("gaia.deal_history", (
        "deal_history_id", "source", "investor_id", "investor_name", "country", "instrument_term",
        "amount_usd", "deal_date", "deal_year", "source_url", "amount_suspect", "confidence", "captured_at",
    ), ("deal_history_id",), 100000),
    QuerySpec("kb.mandate_clause_current", (
        "clause_id", "canonical_id", "field", "polarity", "value_term", "value_min", "value_max",
        "value_text", "slot", "state", "as_of", "captured_at", "confidence", "source_kind",
        "evidence_quote", "evidence_url", "extractor", "validated_at",
    ), ("clause_id",), 100000),
)

MINIMUM_GRANTS = (
    "Required grants: CONNECT on the source database; USAGE on schemas gaia and kb; "
    "SELECT on " + ", ".join(spec.table for spec in QUERY_SPECS) + ". "
    "Use a dedicated role without superuser, BYPASSRLS, CREATE or table-write privileges."
)


def _json_value(value: Any) -> Any:
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        if not value.is_finite():
            raise ValueError("Non-finite knowledge value")
        return str(value)
    if isinstance(value, Mapping):
        return {str(k): _json_value(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_value(v) for v in value]
    return value


def _iso_timestamp(value: Any) -> str:
    try:
        parsed = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            raise ValueError("Timezone required")
        return parsed.astimezone(timezone.utc).isoformat()
    except (TypeError, ValueError):
        raise KnowledgeUnavailable("Live knowledge returned an invalid snapshot timestamp.") from None


@dataclass(frozen=True)
class KnowledgeSnapshot:
    tables: Mapping[str, tuple[Mapping[str, Any], ...]]
    version: str
    fetched_at: str
    snapshot_at: str
    data_as_of: str | None
    cache_ttl_seconds: int

    def provenance(self, *, now: datetime | None = None) -> dict[str, Any]:
        now = now or datetime.now(timezone.utc)
        age = max(0, (now - datetime.fromisoformat(self.fetched_at)).total_seconds())
        return {
            "source": "supabase", "project_id": PROJECT_ID,
            "version": self.version, "fetched_at": self.fetched_at,
            "snapshot_at": self.snapshot_at, "data_as_of": self.data_as_of,
            "age_seconds": round(age, 1), "cache_ttl_seconds": self.cache_ttl_seconds,
            # TTL0 disables caching, but a just-fetched snapshot can still be
            # handed directly to a match without expiring within microseconds.
            "stale": age > max(1, self.cache_ttl_seconds),
            "row_counts": {table: len(rows) for table, rows in self.tables.items()},
        }

    @property
    def vocab(self) -> dict[str, Any]:
        rows = self.tables["kb.vocab_term"]
        return {
            "kind": {r["term_id"]: r["kind"] for r in rows},
            "label": {r["term_id"]: r["label"] for r in rows},
            "terms": {kind: [r["term_id"] for r in rows if r["kind"] == kind]
                      for kind in ("geography", "sector", "instrument", "currency")},
        }


def _validate_source_url(connection_url: str) -> dict[str, str]:
    try:
        params = conninfo_to_dict(connection_url)
    except Exception:
        raise KnowledgeUnavailable("The read-only Supabase connection secret is not a valid PostgreSQL connection string.") from None
    host, user = params.get("host", ""), params.get("user", "")
    direct = host == f"db.{PROJECT_ID}.supabase.co"
    pooled = host.endswith(".pooler.supabase.com") and user.endswith(f".{PROJECT_ID}")
    if not direct and not pooled:
        raise KnowledgeUnavailable("The knowledge connection must identify the configured GAIA Supabase project.")
    if params.get("sslmode") and params["sslmode"] not in {"require", "verify-ca", "verify-full"}:
        raise KnowledgeUnavailable("The knowledge connection must require TLS (sslmode=require or verify-full).")
    params["sslmode"] = params.get("sslmode", "require")
    params["connect_timeout"] = "15"
    # Do not let a supplied options string weaken the transaction safeguards.
    params["options"] = "-c default_transaction_read_only=on -c statement_timeout=20000 -c lock_timeout=3000"
    return params


def _read_source(connection_url: str, connection_factory: Callable = psycopg.connect) -> dict:
    params = _validate_source_url(connection_url)
    tables: dict[str, list[dict]] = {}
    try:
        with connection_factory(**params, row_factory=dict_row) as conn:
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY")
            safeguards = conn.execute(
                "SELECT current_setting('transaction_read_only') AS read_only, "
                "current_setting('transaction_isolation') AS isolation, "
                "transaction_timestamp() AS snapshot_at, rolsuper, rolbypassrls, "
                "EXISTS (SELECT 1 FROM pg_namespace WHERE nspname IN ('gaia', 'kb') "
                "AND has_schema_privilege(current_user, oid, 'CREATE')) AS schema_write, "
                "EXISTS (SELECT 1 FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace "
                "WHERE n.nspname || '.' || c.relname = ANY(%s) "
                "AND has_table_privilege(current_user, c.oid, "
                "'INSERT,UPDATE,DELETE,TRUNCATE,REFERENCES,TRIGGER')) AS table_write "
                "FROM pg_roles WHERE rolname = current_user",
                ([spec.table for spec in QUERY_SPECS],),
            ).fetchone()
            if (not safeguards or safeguards["read_only"] != "on"
                    or safeguards["isolation"] != "repeatable read"):
                raise KnowledgeUnavailable("Supabase did not establish the required read-only consistent transaction.")
            if (safeguards["rolsuper"] or safeguards["rolbypassrls"]
                    or safeguards["schema_write"] or safeguards["table_write"]):
                raise KnowledgeUnavailable("Configure a dedicated SELECT-only Supabase role; this role has unsafe privileges. " + MINIMUM_GRANTS)
            for spec in QUERY_SPECS:
                # +1 detects truncation instead of silently matching an incomplete universe.
                rows = conn.execute(spec.select_sql(), (spec.max_rows + 1,)).fetchall()
                if len(rows) > spec.max_rows:
                    raise KnowledgeUnavailable("The live knowledge snapshot exceeds the configured row limit.")
                tables[spec.table] = [dict(row) for row in rows]
            conn.rollback()
        return {"tables": tables, "metadata": {
            "source": "supabase", "project_id": PROJECT_ID,
            "snapshot_at": safeguards["snapshot_at"],
            "transaction_read_only": True, "isolation": "repeatable read",
        }}
    except KnowledgeUnavailable:
        raise
    except Exception:
        # In particular, do not relay driver errors containing connection details.
        raise KnowledgeUnavailable("Live Supabase knowledge is unavailable. Check the read-only credential and network access, then retry. " + MINIMUM_GRANTS) from None


def _make_snapshot(payload: Mapping, *, ttl_seconds: int) -> KnowledgeSnapshot:
    if not isinstance(payload, Mapping):
        raise KnowledgeUnavailable("The live knowledge transport returned an invalid response.")
    metadata, tables = payload.get("metadata", {}), payload.get("tables", {})
    if (metadata.get("source") != "supabase" or metadata.get("project_id") != PROJECT_ID
            or metadata.get("transaction_read_only") is not True
            or metadata.get("isolation") != "repeatable read"):
        raise KnowledgeUnavailable("The knowledge transport did not attest the expected read-only GAIA snapshot.")
    snapshot_at = _iso_timestamp(metadata.get("snapshot_at"))
    expected = {spec.table for spec in QUERY_SPECS}
    if not isinstance(tables, Mapping) or set(tables) != expected:
        raise KnowledgeUnavailable("Live knowledge is missing a required matching table or contains an unexpected table.")
    normalized: dict[str, tuple[Mapping[str, Any], ...]] = {}
    size = 0
    digest = hashlib.sha256()
    for spec in QUERY_SPECS:
        rows = tables[spec.table]
        if not isinstance(rows, (list, tuple)) or len(rows) > spec.max_rows:
            raise KnowledgeUnavailable("Live knowledge returned an invalid or oversized table.")
        clean = []
        for row in rows:
            if not isinstance(row, Mapping) or set(row) != set(spec.columns):
                raise KnowledgeUnavailable("The live knowledge schema does not match the allowlisted matching columns.")
            value = {column: _json_value(row[column]) for column in spec.columns}
            if any(isinstance(v, (dict, list)) for v in value.values()):
                raise KnowledgeUnavailable("An unexpected structured value appeared in live knowledge.")
            encoded = json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(",", ":")).encode()
            size += len(encoded)
            if size > MAX_SNAPSHOT_BYTES:
                raise KnowledgeUnavailable("The live knowledge snapshot exceeds the configured size limit.")
            digest.update(spec.table.encode() + b"\0" + encoded + b"\n")
            clean.append(MappingProxyType(value))
        normalized[spec.table] = tuple(clean)
    if not normalized["gaia.provider"] or not normalized["kb.vocab_term"]:
        raise KnowledgeUnavailable("The live provider universe or vocabulary is empty; matching was not run.")
    if not normalized["kb.mandate_clause_current"]:
        raise KnowledgeUnavailable("The live mandate table is empty; matching was not run.")
    dates = [str(row["taken_at"]) for row in normalized["gaia.snapshot"] if row.get("taken_at")]
    return KnowledgeSnapshot(
        tables=MappingProxyType(normalized), version="sha256:" + digest.hexdigest(),
        fetched_at=datetime.now(timezone.utc).isoformat(), snapshot_at=snapshot_at,
        data_as_of=max(dates) if dates else None, cache_ttl_seconds=ttl_seconds,
    )


@dataclass(frozen=True)
class _CacheEntry:
    snapshot: KnowledgeSnapshot
    # Keep the callback alive while its identity is a cache key. Otherwise
    # Python can reuse an expired callback's id for a different transport.
    transport: Callable | None


_cache: dict[str, _CacheEntry] = {}
_cache_lock = threading.RLock()


def clear_snapshot_cache() -> None:
    with _cache_lock:
        _cache.clear()


def get_snapshot(
    connection_url: str | None = None, *, force: bool = False,
    load_remote_rows: Callable[[tuple[QuerySpec, ...]], Mapping] | None = None,
    ttl_seconds: int = MAX_CACHE_TTL, connection_factory: Callable = psycopg.connect,
) -> KnowledgeSnapshot:
    """Fetch canonical live knowledge, or reuse a still-current memory cache.

    ``load_remote_rows`` is a trusted server-side Hyperdrive transport, not a
    client-provided JSON snapshot. It must return ``tables`` plus metadata with
    source, project_id, snapshot_at, transaction_read_only and isolation.
    Any attempted refresh failure invalidates the cached entry and propagates.
    """
    if type(ttl_seconds) is not int or not 0 <= ttl_seconds <= MAX_CACHE_TTL:
        raise ValueError("Knowledge cache TTL must be an integer from 0 to 300 seconds.")
    connection_url = connection_url or os.environ.get("SUPABASE_READONLY_DB_URL")
    if load_remote_rows is None and not connection_url:
        raise KnowledgeUnavailable("Live knowledge is not configured. Set SUPABASE_READONLY_DB_URL to a dedicated SELECT-only GAIA connection, or configure a trusted Hyperdrive loader.")
    identity = ("transport:" + str(id(load_remote_rows))) if load_remote_rows else "connection:" + str(connection_url)
    key = hashlib.sha256(identity.encode()).hexdigest()
    with _cache_lock:
        entry = _cache.get(key)
        previous = entry.snapshot if entry else None
        if previous is not None and not force:
            age = (datetime.now(timezone.utc) - datetime.fromisoformat(previous.fetched_at)).total_seconds()
            if age <= min(ttl_seconds, previous.cache_ttl_seconds):
                return previous
        _cache.pop(key, None)
        try:
            payload = (load_remote_rows(QUERY_SPECS) if load_remote_rows is not None
                       else _read_source(str(connection_url), connection_factory))
            snapshot = _make_snapshot(payload, ttl_seconds=ttl_seconds)
        except KnowledgeUnavailable:
            raise
        except Exception:
            raise KnowledgeUnavailable("Live knowledge refresh failed. No previous snapshot was used; check the server-side data connection and retry.") from None
        _cache[key] = _CacheEntry(snapshot, load_remote_rows)
        # A process normally has one source. Bound accidental credential/loader churn.
        while len(_cache) > 4:
            _cache.pop(next(iter(_cache)))
        return snapshot


def provider_details(snapshot: KnowledgeSnapshot, canonical_id: str) -> dict:
    """Institution-level details from exactly the snapshot used for a match."""
    provider = next((dict(r) for r in snapshot.tables["gaia.provider"]
                     if r["canonical_id"] == canonical_id), None)
    if provider is None:
        raise KeyError(canonical_id)
    provider["aliases"] = [r["alias"] for r in snapshot.tables["gaia.provider_alias"]
                           if r["canonical_id"] == canonical_id]
    provider["clauses"] = [dict(r) for r in snapshot.tables["kb.mandate_clause_current"]
                           if r["canonical_id"] == canonical_id]
    provider["knowledge_version"] = snapshot.version
    return provider
