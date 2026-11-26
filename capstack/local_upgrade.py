"""In-place compatibility upgrade for this repository's local databases only.

The committed dump predates shared identity. Upgrade its schema and canonical
fact references without rebuilding facts or changing historical engine output.
Production deployment belongs to the separately reviewed publish workflow.
"""
import ipaddress
from pathlib import Path

from psycopg import sql
from psycopg.pq import TransactionStatus

from scripts import genesis

ROOT = Path(__file__).resolve().parents[1]


def _local_host(value):
    if not value:
        return True
    if value.startswith("/"):
        return "," not in value
    if value.casefold() == "localhost":
        return True
    try:
        return ipaddress.ip_address(value).is_loopback
    except ValueError:
        return False


def require_local(conn):
    """Reject remote hosts, multi-host/hostaddr bypasses and hosted DB markers."""
    params = conn.info.get_parameters()
    if not _local_host(params.get("host", "")) or not _local_host(params.get("hostaddr", "")):
        raise ValueError("Automatic schema upgrades require a Unix socket or loopback LOCAL_DB_URL; remote and Supabase targets are refused")
    database, hosted = conn.execute("""select current_database(),exists(
         select 1 from pg_namespace where nspname in ('auth','warm_private'))""").fetchone()
    if database == "postgres" or hosted:
        raise ValueError("Automatic local upgrade refused: database postgres or auth/warm_private schema indicates a shared or hosted project")


def schema_ready(conn):
    return conn.execute("""select
         to_regclass('gaia.institution') is not null
         and to_regclass('gaia.provider_source_scope') is not null
         and (select count(*)=3 from pg_attribute where attrelid=to_regclass('kb.mandate_clause')
              and not attisdropped and attname in ('source_scope_key','scope_type','country_scope'))
         and (select count(*)=3 from pg_attribute where attrelid=to_regclass('kb.mandate_clause_current')
              and not attisdropped and attname in ('source_scope_key','scope_type','country_scope'))
         and exists(select 1 from pg_attribute where attrelid=to_regclass('gaia.dossier')
                    and not attisdropped and attname='source_canonical_id')
         and (select count(*)=3 from pg_class c join pg_namespace n on n.oid=c.relnamespace
              where n.nspname='gaia' and c.relname in ('provider_alias','provider_id_map','provider_relation')
                and c.relkind='v')""").fetchone()[0]


def _prerequisites(conn):
    for role in ("anon", "authenticated", "service_role"):
        if not conn.execute("select 1 from pg_roles where rolname=%s", (role,)).fetchone():
            conn.execute(sql.SQL("create role {} nologin").format(sql.Identifier(role)))
    conn.execute("create schema if not exists extensions")
    conn.execute("create extension if not exists unaccent with schema extensions")


def _seed_registry(conn, data):
    redirects = {row["from_id"]:row["into_id"] for row in data["same_entity_merges"]}
    profiles = conn.execute("select canonical_id,name,home_market from gaia.provider").fetchall()
    metadata = {row["canonical_id"]:row["metadata"] for row in data["metadata"]}
    for cid,name,country in profiles:
        if cid in redirects:
            continue
        approved = metadata.get(cid,{})
        conn.execute("""insert into gaia.institution(canonical_id,canonical_name,entity_type,country)
                        values(%s,%s,%s,%s) on conflict(canonical_id) do nothing""",
                     (cid,approved.get("canonical_name",name),approved.get("entity_type","org"),approved.get("country",country or "")))
    old_map = dict(conn.execute("select source_canonical_id,canonical_id from gaia.provider_id_map").fetchall())
    old_map.update({cid:cid for cid,_,_ in profiles})
    for source,target in old_map.items():
        target = genesis.canonical(target,redirects)
        conn.execute("""insert into gaia.institution_source_identifier(source_system,source_id,canonical_id)
                        values('gaia_canonical_id',%s,%s) on conflict do nothing""", (source,target))
    aliases = [(genesis.canonical(cid,redirects),alias,kind)
               for cid,alias,kind in conn.execute("select canonical_id,alias,kind from gaia.provider_alias").fetchall()]
    aliases.extend((genesis.canonical(cid,redirects),name,"merged_row_name" if cid in redirects else "gaia")
                   for cid,name,_ in profiles)
    known = {row[0] for row in conn.execute("select canonical_id from gaia.institution")}
    aliases.extend((row["canonical_id"],row["alias"],row["kind"]) for row in data["aliases"] if row["canonical_id"] in known)
    genesis.upsert_aliases(conn.cursor(),aliases)
    genesis.apply_rejections(conn.cursor(),data)
    typed_pairs = {frozenset((row["subject_id"],row["object_id"])) for row in data["relations"]}
    for subject,obj,kind in conn.execute("select canonical_id,related_canonical_id,relation from gaia.provider_relation").fetchall():
        subject,obj = genesis.canonical(subject,redirects),genesis.canonical(obj,redirects)
        if subject != obj and frozenset((subject,obj)) not in typed_pairs:
            conn.execute("""insert into gaia.institution_relation(subject_id,relation_type,object_id)
                            values(%s,'related_to',%s) on conflict do nothing""", (subject,obj))
    for row in data["relations"]:
        if row["subject_id"] in known and row["object_id"] in known:
            conn.execute("insert into gaia.institution_relation values(%s,%s,%s) on conflict do nothing",
                         (row["subject_id"],row["relation_type"],row["object_id"]))
    return redirects


def _preserve_historical_runs(conn, redirects):
    losses = list(redirects)
    if not losses or not conn.execute("select to_regclass('run.match_result')").fetchone()[0]:
        return
    if not conn.execute("select exists(select 1 from run.match_result where canonical_id=any(%s))", (losses,)).fetchone()[0]:
        return
    # Historical results preserve the identity/PK/value recorded at that time.
    # Their source IDs remain resolvable through gaia.provider_id_map. Changing
    # them would collide with existing winner results from the same run/slot.
    for name, in conn.execute("""select conname from pg_constraint
             where conrelid='run.match_result'::regclass and confrelid='gaia.provider'::regclass and contype='f'
               and conkey=array[(select attnum from pg_attribute where attrelid='run.match_result'::regclass
                                  and attname='canonical_id')]::smallint[]""").fetchall():
        conn.execute(sql.SQL("alter table run.match_result drop constraint {}").format(sql.Identifier(name)))


def ensure_local_schema(conn, *, strict_local=False):
    """Own one transaction on a new connection; return whether it was upgraded.

    App connections may read a current remote schema, but never upgrade it.
    Startup/build commands use strict_local to reject even current remote DBs.
    """
    if conn.info.transaction_status != TransactionStatus.IDLE:
        raise ValueError("Local schema upgrade requires a new idle connection")
    with conn.transaction():
        if strict_local:
            require_local(conn)
        if schema_ready(conn):
            return False
        require_local(conn)
        conn.execute("set local lock_timeout='10s'")
        conn.execute("select pg_advisory_xact_lock(hashtextextended('gaia.institution.writer',0))")
        if schema_ready(conn):  # another startup may have completed while waiting
            return False
        _prerequisites(conn)
        if not conn.execute("select to_regclass('gaia.provider')").fetchone()[0]:
            text = (ROOT/"db/schema.sql").read_text().replace("\\ir institution_registry.sql",(ROOT/"db/institution_registry.sql").read_text())
            conn.execute(text)
            return True
        if conn.execute("select to_regclass('gaia.institution')").fetchone()[0]:
            raise ValueError("Partially upgraded local schema requires manual review; automatic upgrade made no changes")
        conn.execute((ROOT/"db/institution_registry.sql").read_text())
        data = genesis.load()
        redirects = _seed_registry(conn,data)
        _preserve_historical_runs(conn,redirects)
        conn.execute((ROOT/"db/upgrade_shared_identity.sql").read_text())
        conn.execute("create temp table genesis_institution_redirect(source_key text primary key,canonical_id text not null) on commit drop")
        for source,target in redirects.items():
            conn.execute("insert into genesis_institution_redirect values(%s,%s)",(source,target))
        conn.execute((ROOT/"db/genesis_current_data.sql").read_text())
        return True
