"""Render bounded offline SQL transport for a reviewed MCP publication.

Each stage file is independent DML into an unexposed staging schema. The final
file publishes in one transaction; refresh.sql must run as a separate call after
that commits. Source row_to_json text keeps PostgreSQL numeric precision intact.
No Warm data is read, staged or written except the final refresh function call.
"""
import argparse
import hashlib
import json
from pathlib import Path

import psycopg
from psycopg import sql

from common import LOCAL_DB_URL
import genesis
from publish_knowledge import SHARED, BASE, FACTS, KEYS, columns, qualified

MAX_BYTES = 500_000
STAGE_SCHEMA = "compiler_publish_stage"


def export(output, source_url=LOCAL_DB_URL):
    output = Path(output)
    output.mkdir(parents=True,exist_ok=True)
    if list(output.glob("*.sql")):
        raise ValueError("Use an empty output directory; never mix publication batches")
    manifest = {"schema_version":1,"max_file_bytes":MAX_BYTES,"tables":{},"files":[]}

    def write(name, body):
        encoded = body.encode("utf-8")
        if len(encoded)>MAX_BYTES:
            raise ValueError(f"SQL transport file exceeds {MAX_BYTES} bytes: {name}")
        (output/name).write_bytes(encoded)
        manifest["files"].append({"name":name,"bytes":len(encoded),"sha256":hashlib.sha256(encoded).hexdigest()})

    write("0000_stage_init.sql", """CREATE SCHEMA compiler_publish_stage;
REVOKE ALL ON SCHEMA compiler_publish_stage FROM PUBLIC,anon,authenticated;
CREATE TABLE compiler_publish_stage.rows(
 table_name text NOT NULL,ordinal bigint NOT NULL,payload jsonb NOT NULL,
 PRIMARY KEY(table_name,ordinal)
);
REVOKE ALL ON compiler_publish_stage.rows FROM PUBLIC,anon,authenticated;
""")
    with psycopg.connect(source_url) as source:
        source.execute("set transaction isolation level repeatable read read only")
        quote = lambda value: sql.Literal(value).as_string(source)
        field_names = {}
        file_index = 1
        for table in SHARED + BASE + FACTS:
            field_names[table] = columns(source.cursor(),table)
            # Deterministic transport ordering; row JSON remains PostgreSQL text.
            reader = source.cursor()
            reader.execute(sql.SQL("select row_to_json(t)::text from {} t order by to_jsonb(t)::text").format(qualified(table)))
            chunk, chunk_bytes, ordinal = [],0,0

            def flush():
                nonlocal file_index,ordinal,chunk,chunk_bytes
                if not chunk:
                    return
                payload = "["+",".join(chunk)+"]"
                tag = "$gpub_"+hashlib.sha256(payload.encode()).hexdigest()[:16]+"$"
                if tag in payload:
                    raise ValueError("Unexpected SQL delimiter in source JSON")
                statement = ("INSERT INTO compiler_publish_stage.rows(table_name,ordinal,payload)\n"
                             f"SELECT {quote(table)},{ordinal}+n,payload FROM jsonb_array_elements(\n"
                             f"{tag}{payload}{tag}::jsonb) WITH ORDINALITY AS incoming(payload,n);\n")
                write(f"{file_index:04d}_stage_{table.replace('.','_')}.sql",statement)
                file_index += 1
                ordinal += len(chunk)
                chunk,chunk_bytes = [],0

            for (row,) in reader:
                size = len(row.encode("utf-8"))+1
                if chunk_bytes+size>MAX_BYTES-1200:
                    flush()
                chunk.append(row)
                chunk_bytes += size
            flush()
            manifest["tables"][table] = ordinal

        lines = ["BEGIN;", "SET LOCAL lock_timeout='10s';", "SELECT pg_advisory_xact_lock(hashtextextended('gaia.institution.writer',0));",
                 "LOCK TABLE gaia.institution_source_identifier IN SHARE ROW EXCLUSIVE MODE;",
                 "CREATE TEMP TABLE prior_institution_ids ON COMMIT DROP AS SELECT canonical_id FROM gaia.institution;"]
        data = genesis.load()
        # Preflight completeness before mutating any knowledge object.
        checks = []
        for table,count in manifest["tables"].items():
            checks.append(f"IF (SELECT count(*) FROM compiler_publish_stage.rows WHERE table_name={quote(table)})<>{count} THEN RAISE EXCEPTION 'Incomplete staged table: {table}'; END IF;")
        lines.append("DO $checks$ BEGIN\n"+"\n".join(checks)+"\nEND $checks$;")

        def incoming(table):
            return (f"FROM compiler_publish_stage.rows staged CROSS JOIN LATERAL "
                    f"jsonb_populate_record(NULL::{table},staged.payload) incoming "
                    f"WHERE staged.table_name={quote(table)}")

        allowed = " OR ".join(f"(old.canonical_id={quote(r['from_id'])} AND incoming.canonical_id={quote(r['into_id'])})" for r in data["same_entity_merges"]) or "false"
        lines.append("DO $identifiers$ BEGIN IF EXISTS(SELECT 1 "+incoming("gaia.institution_source_identifier")+
                     " AND EXISTS(SELECT 1 FROM gaia.institution_source_identifier old WHERE old.source_system=incoming.source_system "
                     "AND old.source_id=incoming.source_id AND old.canonical_id<>incoming.canonical_id AND NOT("+allowed+"))) "
                     "THEN RAISE EXCEPTION 'Unreviewed institution source identifier reassignment'; END IF; END $identifiers$;")
        for table in SHARED + BASE:
            fields = field_names[table]
            keys = KEYS[table]
            updates = [field for field in fields if field not in keys]
            action = "DO NOTHING" if table in ("gaia.institution","gaia.institution_alias","gaia.institution_relation") else "DO UPDATE SET "+",".join(f'"{field}"=excluded."{field}"' for field in updates)
            lines.append(f"INSERT INTO {table} ("+",".join(f'"{f}"' for f in fields)+") OVERRIDING SYSTEM VALUE SELECT "+
                         ",".join(f'incoming."{f}"' for f in fields)+" "+incoming(table)+
                         " ON CONFLICT ("+",".join(f'"{key}"' for key in keys)+") "+action+";")
        for row in data["metadata"]:
            for field,value in row["metadata"].items():
                lines.append(f'UPDATE gaia.institution SET "{field}"={quote(value)} WHERE canonical_id={quote(row["canonical_id"])};')
        for row in data["invalid_aliases"]:
            norm = quote(row["alias_norm"]) if row.get("alias_norm") else "gaia.institution_name_norm("+quote(row["alias"])+")"
            lines.append(f"DELETE FROM gaia.institution_alias WHERE canonical_id={quote(row['canonical_id'])} AND alias_norm={norm};")
        for row in data.get("legacy_label_exclusions",[]):
            lines.append(f"DELETE FROM gaia.institution_alias WHERE canonical_id={quote(row['canonical_id'])} "
                         f"AND encode(sha256(convert_to(alias,'UTF8')),'hex')={quote(row['label_sha256'])};")
        lines.append("TRUNCATE "+",".join(FACTS)+" RESTART IDENTITY;")
        for table in FACTS:
            fields = field_names[table]
            lines.append(f"INSERT INTO {table} ("+",".join(f'"{f}"' for f in fields)+") OVERRIDING SYSTEM VALUE SELECT "+
                         ",".join(f'incoming."{f}"' for f in fields)+" "+incoming(table)+";")
        lines.append("DELETE FROM gaia.provider p WHERE NOT EXISTS(SELECT 1 FROM compiler_publish_stage.rows s "
                     "WHERE s.table_name='gaia.provider' AND s.payload->>'canonical_id'=p.canonical_id);")
        lines.append("""DO $fk$ DECLARE constraint_name text; BEGIN
 FOR constraint_name IN SELECT conname FROM pg_constraint WHERE conrelid='gaia.provider'::regclass
  AND contype='f' AND confrelid='gaia.institution'::regclass AND NOT convalidated LOOP
  EXECUTE format('ALTER TABLE gaia.provider VALIDATE CONSTRAINT %I',constraint_name);
 END LOOP;
 IF EXISTS(SELECT 1 FROM prior_institution_ids old LEFT JOIN gaia.institution now USING(canonical_id) WHERE now.canonical_id IS NULL)
 THEN RAISE EXCEPTION 'Publication removed a stable institution'; END IF;
END $fk$;""")
        for table in BASE + FACTS:
            if table not in ("gaia.snapshot","gaia.label","kb.vocab_term"):
                lines.append(f"DO $count$ BEGIN IF (SELECT count(*) FROM {table})<>{manifest['tables'][table]} THEN RAISE EXCEPTION 'Published row count differs: {table}'; END IF; END $count$;")
        lines.append("""DO $sequences$ DECLARE item record; BEGIN
 FOR item IN SELECT n.nspname,c.relname,a.attname,pg_get_serial_sequence(format('%I.%I',n.nspname,c.relname),a.attname) seq
 FROM pg_attribute a JOIN pg_class c ON c.oid=a.attrelid JOIN pg_namespace n ON n.oid=c.relnamespace
 WHERE a.attidentity<>'' AND n.nspname IN('gaia','kb') LOOP
 EXECUTE format('SELECT setval(%L,coalesce((SELECT max(%I) FROM %I.%I),1),exists(SELECT 1 FROM %I.%I))',
 item.seq,item.attname,item.nspname,item.relname,item.nspname,item.relname);
 END LOOP;
END $sequences$;""")
        lines.append("COMMIT;")
        write("9997_publish.sql","\n".join(lines)+"\n")
        write("9998_refresh.sql","SELECT warm_private.after_knowledge_sync(true);\n")
        write("9999_stage_cleanup.sql","DROP TABLE compiler_publish_stage.rows;\nDROP SCHEMA compiler_publish_stage;\n")
    (output/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    result = export(args.output)
    print(f"Rendered {len(result['files'])} SQL files, each <= {MAX_BYTES} bytes; inspect manifest.json.")
