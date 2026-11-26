"""Upgrade only a local compiler database; never a shared/Supabase project."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from capstack.db import LOCAL_DB_URL
from capstack.local_upgrade import ensure_local_schema
import psycopg

if __name__ == "__main__":
    with psycopg.connect(LOCAL_DB_URL) as conn:
        changed = ensure_local_schema(conn,strict_local=True)
    print("Local institution schema upgraded; facts and historical run rows retained." if changed else "Local institution schema is current.")
