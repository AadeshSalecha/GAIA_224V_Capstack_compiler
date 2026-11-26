"""Publish compiler facts in place, preserving the shared institution registry.

Rehearse against a restored backup first. Default is read-only planning. Writes
require --apply and an existing full backup outside this repository. A successful
fact transaction is followed by a separate Warm cache-refresh transaction.
"""
import argparse
import os
from pathlib import Path

import psycopg
from psycopg import sql
from psycopg.types.json import Jsonb

from common import LOCAL_DB_URL, ROOT
import genesis

SHARED = ("gaia.institution", "gaia.institution_source_identifier", "gaia.institution_alias", "gaia.institution_relation")
BASE = ("gaia.snapshot", "gaia.label", "kb.vocab_term", "gaia.provider")
FACTS = ("gaia.provider_source_scope", "gaia.label_score", "gaia.evidence", "gaia.dossier", "gaia.deal_history",
         "kb.vocab_ancestor", "kb.source_document", "kb.confidence_rule", "kb.category_prior", "kb.mandate_clause",
         "kb.extraction_log")
KEYS = {"gaia.institution": ("canonical_id",),
        "gaia.institution_source_identifier": ("source_system", "source_id"),
        "gaia.institution_alias": ("canonical_id", "alias_norm", "context"),
        "gaia.institution_relation": ("subject_id", "relation_type", "object_id"),
        "gaia.snapshot": ("snapshot_id",), "gaia.label": ("label_id",),
        "kb.vocab_term": ("term_id",), "gaia.provider": ("canonical_id",)}


def qualified(name):
    schema, table = name.split(".")
    return sql.Identifier(schema, table)


def columns(cur, table):
    return [r[0] for r in cur.execute("""select attname from pg_attribute
           where attrelid=%s::regclass and attnum>0 and not attisdropped order by attnum""", (table,))]


def stage(source, target, table, index):
    """Only allowlisted knowledge tables cross the connection boundary."""
    fields = columns(source, table)
    if set(fields) != set(columns(target, table)):
        raise RuntimeError(f"Schema differs for {table}; apply db/upgrade_shared_identity.sql first")
    temp = sql.Identifier(f"publish_stage_{index}")
    target.execute(sql.SQL("create temp table {} (like {} including defaults) on commit drop").format(temp, qualified(table)))
    with target.copy(sql.SQL("copy {} ({}) from stdin").format(temp, sql.SQL(",").join(map(sql.Identifier, fields)))) as writer:
        source.execute(sql.SQL("select {} from {}").format(sql.SQL(",").join(map(sql.Identifier, fields)), qualified(table)))
        json_columns = {i for i,d in enumerate(source.description) if d.type_code in (114,3802)}
        while rows := source.fetchmany(1000):
            for row in rows:
                writer.write_row([Jsonb(value) if i in json_columns and value is not None else value for i,value in enumerate(row)])
    return temp, fields


def publish(source_url, target_url, *, refresh_warm=True):
    if source_url == target_url:
        raise ValueError("Source and target databases must differ")
    data = genesis.load()
    counts = {}
    with psycopg.connect(source_url) as source, psycopg.connect(target_url) as target:
        source.execute("set transaction read only")
        source.execute("set transaction isolation level repeatable read")
        cur = target.cursor()
        cur.execute("set local lock_timeout='10s'")
        cur.execute("select pg_advisory_xact_lock(hashtextextended('gaia.institution.writer',0))")
        cur.execute("lock table gaia.institution_source_identifier in share row exclusive mode")
        stages = {table: stage(source.cursor(), cur, table, i) for i, table in enumerate(SHARED + BASE + FACTS)}
        before = {r[0] for r in cur.execute("select canonical_id from gaia.institution")}

        # Reject unreviewed source-ID reassignment instead of silently merging.
        temp, _ = stages["gaia.institution_source_identifier"]
        approved = {(r["from_id"], r["into_id"]) for r in data["same_entity_merges"]}
        collisions = cur.execute(sql.SQL("""select old.source_id,old.canonical_id,new.canonical_id
                  from gaia.institution_source_identifier old join {} new using(source_system,source_id)
                  where old.canonical_id<>new.canonical_id""").format(temp)).fetchall()
        for source_id, old, new in collisions:
            if (old, new) not in approved:
                raise RuntimeError("Unreviewed institution source identifier reassignment")

        for table in SHARED + BASE:
            temp, fields = stages[table]
            key = KEYS[table]
            # The registry controls canonical metadata. The compiler adds missing
            # stable IDs; only the explicit approved overrides below change names.
            updates = [f for f in fields if f not in key]
            action = sql.SQL("do nothing") if table in ("gaia.institution", "gaia.institution_alias", "gaia.institution_relation") else sql.SQL("do update set {} ").format(
                sql.SQL(",").join(sql.SQL("{}=excluded.{}").format(sql.Identifier(f),sql.Identifier(f)) for f in updates))
            cur.execute(sql.SQL("insert into {} ({}) overriding system value select {} from {} where true on conflict ({}) {} ").format(
                qualified(table),sql.SQL(",").join(map(sql.Identifier,fields)),sql.SQL(",").join(map(sql.Identifier,fields)),temp,
                sql.SQL(",").join(map(sql.Identifier,key)),action))
        for override in data["metadata"]:
            for field,value in override["metadata"].items():
                cur.execute(sql.SQL("update gaia.institution set {}=%s where canonical_id=%s").format(sql.Identifier(field)),
                            (value,override["canonical_id"]))
        genesis.apply_rejections(cur,data)

        # Explicit table list, no CASCADE. Any unexpected dependent object aborts
        # publication rather than deleting another application's rows.
        cur.execute(sql.SQL("truncate {} restart identity").format(sql.SQL(",").join(map(qualified,FACTS))))
        for table in FACTS:
            temp, fields = stages[table]
            cur.execute(sql.SQL("insert into {} ({}) overriding system value select {} from {}").format(
                qualified(table),sql.SQL(",").join(map(sql.Identifier,fields)),sql.SQL(",").join(map(sql.Identifier,fields)),temp))
        provider_stage,_ = stages["gaia.provider"]
        cur.execute(sql.SQL("delete from gaia.provider p where not exists(select 1 from {} s where s.canonical_id=p.canonical_id)").format(provider_stage))
        for constraint, in cur.execute("""select conname from pg_constraint where conrelid='gaia.provider'::regclass
                   and contype='f' and confrelid='gaia.institution'::regclass and not convalidated""").fetchall():
            cur.execute(sql.SQL("alter table gaia.provider validate constraint {}").format(sql.Identifier(constraint)))
        if before - {r[0] for r in cur.execute("select canonical_id from gaia.institution")}:
            raise RuntimeError("Publication removed a stable institution")
        for table in BASE + FACTS:
            temp,_ = stages[table]
            incoming = cur.execute(sql.SQL("select count(*) from {}").format(temp)).fetchone()[0]
            actual = cur.execute(sql.SQL("select count(*) from {}").format(qualified(table))).fetchone()[0]
            if table not in ("gaia.snapshot","gaia.label","kb.vocab_term") and actual != incoming:
                raise RuntimeError(f"Row count mismatch for {table}")
            counts[table] = incoming
        # Set sequence heads after explicit identity copies.
        for table in BASE + FACTS:
            for field,seq in cur.execute("""select a.attname,pg_get_serial_sequence(%s,a.attname)
                    from pg_attribute a where a.attrelid=%s::regclass and a.attidentity<>''""", (table,table)).fetchall():
                cur.execute(sql.SQL("select setval(%s,coalesce((select max({}) from {}),1),exists(select 1 from {}))").format(
                    sql.Identifier(field),qualified(table),qualified(table)), (seq,))
    # Deliberately a new connection/transaction. Readers and the fingerprint see
    # the committed knowledge state before Warm refreshes its dependent caches.
    if refresh_warm:
        try:
            with psycopg.connect(target_url) as target:
                target.execute("select warm_private.after_knowledge_sync(true)")
        except Exception as exc:
            raise RuntimeError("Knowledge committed; Warm refresh failed. Retry after_knowledge_sync(true) in a new transaction.") from exc
    return counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-url-env", default="SUPABASE_DB_URL")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--backup-file", type=Path)
    args = parser.parse_args()
    target = os.environ.get(args.target_url_env)
    if not target:
        parser.error(f"Set {args.target_url_env}; connection URLs are never printed")
    if not args.apply:
        with psycopg.connect(LOCAL_DB_URL) as c:
            c.execute("set transaction read only")
            for table in SHARED + BASE + FACTS:
                print(f"{table}: {c.execute(sql.SQL('select count(*) from {}').format(qualified(table))).fetchone()[0]}")
        print("Plan only. Shared identities are upserted; derived facts reload; Warm refresh follows commit.")
        return
    backup = args.backup_file.resolve() if args.backup_file else None
    if not backup or not backup.is_file() or backup.stat().st_size == 0 or Path(ROOT) in backup.parents:
        parser.error("--apply requires a nonempty full --backup-file outside this repository")
    print("Publishing the reviewed institution identities and derived gaia/kb facts; Warm refresh follows commit.")
    counts = publish(LOCAL_DB_URL,target)
    print(f"Published {len(counts)} fact tables; Warm refreshed.")


if __name__ == "__main__":
    main()
