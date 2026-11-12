"""Read-only helper for Supabase. Usage: sb.py "<select ...>" """
import os, sys, psycopg
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))
def connect():
    return psycopg.connect(os.environ["SUPABASE_DB_URL"], connect_timeout=30,
                           options="-c default_transaction_read_only=on")
if __name__ == "__main__":
    with connect() as c:
        cur = c.execute(sys.argv[1])
        for r in cur.fetchall():
            print("|".join("" if v is None else str(v) for v in r))
