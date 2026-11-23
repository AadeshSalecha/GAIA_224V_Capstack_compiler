"""Run the existing SQL/Z3 engine only in an isolated, rollback-only local DB."""
from __future__ import annotations

import os
from datetime import datetime, timezone
from pathlib import Path
import threading
from typing import Callable

import psycopg
from psycopg import sql
from psycopg.pq import TransactionStatus

from capstack import pipeline
from .knowledge import (
    QUERY_SPECS, KnowledgeSnapshot, KnowledgeUnavailable, get_snapshot, provider_details,
)

_lock = threading.RLock()
_ADVISORY_LOCK = 224693017
_MARKER = "gaia-analyst-scratch-v1"
_DESTINATION = {"kb.mandate_clause_current": "kb.mandate_clause"}
_SCHEMA = Path(__file__).resolve().parents[1] / "db" / "schema.sql"


def _check_local_destination(conn) -> None:
    database = getattr(conn.info, "dbname", "") or ""
    host = getattr(conn.info, "host", "") or ""
    if not database.endswith("_analyst_scratch") or not (
        host in {"localhost", "127.0.0.1", "::1", ""} or host.startswith("/")
    ):
        raise KnowledgeUnavailable("Matching requires a dedicated loopback PostgreSQL database whose name ends in _analyst_scratch. Production and demo databases are not matching scratch space.")


def initialize_scratch(conn) -> None:
    """Initialize a new app-owned scratch DB; never adopts an existing schema."""
    _check_local_destination(conn)
    exists = conn.execute("SELECT to_regclass('public.analyst_scratch_state')").fetchone()[0]
    if exists:
        marker = conn.execute("SELECT application FROM public.analyst_scratch_state WHERE singleton = true").fetchone()
        if not marker or marker[0] != _MARKER:
            raise KnowledgeUnavailable("The scratch database ownership marker is invalid.")
        conn.commit()
        return
    if conn.execute("SELECT to_regclass('gaia.provider')").fetchone()[0]:
        raise KnowledgeUnavailable("The database already contains a knowledge schema and is not marked as analyst scratch space.")
    conn.execute(_SCHEMA.read_text())
    conn.execute("CREATE TABLE public.analyst_scratch_state (singleton boolean PRIMARY KEY CHECK(singleton), application text NOT NULL)")
    conn.execute("INSERT INTO public.analyst_scratch_state (singleton, application) VALUES (true, %s)", (_MARKER,))
    conn.commit()


def hydrate_snapshot(conn, snapshot: KnowledgeSnapshot) -> None:
    """Replace scratch rows inside the current local transaction; never commits."""
    _check_local_destination(conn)
    if not isinstance(snapshot, KnowledgeSnapshot):
        raise TypeError("A validated server-side KnowledgeSnapshot is required.")
    marker = conn.execute("SELECT application FROM public.analyst_scratch_state WHERE singleton = true").fetchone()
    if not marker or marker[0] != _MARKER:
        raise KnowledgeUnavailable("The scratch database ownership marker is invalid.")
    tables = [_DESTINATION.get(spec.table, spec.table) for spec in QUERY_SPECS]
    identifiers = [sql.Identifier(*table.split(".")) for table in tables]
    conn.execute(sql.SQL("TRUNCATE {} CASCADE").format(sql.SQL(", ").join(identifiers)))
    for spec in QUERY_SPECS:
        destination = _DESTINATION.get(spec.table, spec.table)
        statement = sql.SQL("COPY {} ({}) FROM STDIN").format(
            sql.Identifier(*destination.split(".")),
            sql.SQL(", ").join(map(sql.Identifier, spec.columns)),
        )
        with conn.cursor().copy(statement) as copy:
            for row in snapshot.tables[spec.table]:
                copy.write_row(tuple(row[column] for column in spec.columns))


def match_live(
    deal: dict, weights: dict | None = None, *, local_db_url: str | None = None,
    local_connection=None, snapshot: KnowledgeSnapshot | None = None,
    force_refresh: bool = False, connection_url: str | None = None,
    load_remote_rows: Callable | None = None, on_progress: Callable[[str], None] | None = None,
    top_k: int = 300,
) -> dict:
    """Match confirmed deal facts against a real, versioned Supabase snapshot.

    Caller-owned snapshots must come from ``get_snapshot`` and remain server-side.
    App storage for results is separate; no request or knowledge rows are committed
    by the matching engine. ``LOCAL_SCRATCH_DB_URL`` must name a separate local DB.
    """
    if type(top_k) is not int or not 1 <= top_k <= 300:
        raise ValueError("top_k must be an integer between 1 and 300.")
    progress = on_progress or (lambda stage: None)
    progress("loading_knowledge")
    snapshot = snapshot or get_snapshot(connection_url, force=force_refresh, load_remote_rows=load_remote_rows)
    if snapshot.provenance()["stale"]:
        raise KnowledgeUnavailable("The selected knowledge snapshot expired. Refresh live knowledge before matching.")
    matched_at = datetime.now(timezone.utc).isoformat()
    own = local_connection is None
    if own:
        local_db_url = local_db_url or os.environ.get("LOCAL_SCRATCH_DB_URL")
        if not local_db_url:
            raise KnowledgeUnavailable("Set LOCAL_SCRATCH_DB_URL to a dedicated local gaia_analyst_scratch database.")
        try:
            conn = psycopg.connect(local_db_url, connect_timeout=10)
        except Exception:
            raise KnowledgeUnavailable("The local matching database is unavailable. Start the dedicated analyst scratch PostgreSQL database and retry.") from None
    else:
        conn = local_connection
    locked = False
    started = False
    try:
        _check_local_destination(conn)
        if conn.info.transaction_status != TransactionStatus.IDLE:
            raise KnowledgeUnavailable("Matching requires an idle dedicated scratch connection; no caller transaction was changed.")
        with _lock:
            started = True
            conn.execute("SET LOCAL statement_timeout = '60000'")
            conn.execute("SET LOCAL lock_timeout = '5000'")
            conn.execute("SELECT pg_advisory_lock(%s)", (_ADVISORY_LOCK,))
            locked = True
            initialize_scratch(conn)
            progress("preparing_match")
            conn.execute("SET LOCAL statement_timeout = '60000'")
            conn.execute("SET LOCAL lock_timeout = '5000'")
            hydrate_snapshot(conn, snapshot)
            progress("screening_and_solving")
            result = pipeline.run(
                deal=deal, config={"weights": weights} if weights else {},
                top_k=top_k, llm_explain=False, conn=conn, commit=False,
            )
            progress("assembling_evidence")
            ids = {row["canonical_id"] for slot in result["slots"] for row in slot["results"]}
            result["provider_details"] = {cid: provider_details(snapshot, cid) for cid in ids}
            result["knowledge"] = snapshot.provenance()
            result["knowledge"]["matched_at"] = matched_at
            result["knowledge"]["fresh_at_match_start"] = True
            result["notes"].append("Matched against a read-only Supabase snapshot; scratch writes were rolled back. Missing evidence remains an assumption.")
            return result
    finally:
        if started:
            try:
                conn.rollback()
                if locked:
                    conn.execute("SELECT pg_advisory_unlock(%s)", (_ADVISORY_LOCK,))
                    conn.rollback()
            except Exception:
                pass  # A closed connection releases its session lock on the server.
        if own:
            conn.close()
