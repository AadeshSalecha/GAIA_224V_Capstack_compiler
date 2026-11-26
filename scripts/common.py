"""Shared helpers: local DB connection, snapshot path, name normalisation."""
import os, re, unicodedata, json, glob, sys
import psycopg
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT, ".env"))
LOCAL_DB_URL = os.environ.get("LOCAL_DB_URL", "postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v")

def local():
    if ROOT not in sys.path:
        sys.path.insert(0,ROOT)
    from capstack.local_upgrade import ensure_local_schema
    conn = psycopg.connect(LOCAL_DB_URL)
    try:
        ensure_local_schema(conn,strict_local=True)
    except Exception:
        conn.close()
        raise
    return conn

def snapshot_dir(day=None):
    """Latest snapshot directory unless a date is given."""
    base = os.path.join(ROOT, "data", "snapshot")
    if day:
        return os.path.join(base, day)
    return sorted(glob.glob(os.path.join(base, "20*")))[-1]

def norm(name):
    """Unicode-preserving local text comparison; SQL owns registry alias keys.

    Strip Latin accents only: Thai vowel/tone marks and non-Latin letters carry
    identity and must survive. This helper never decides an institution merge.
    """
    if name is None:
        return ""
    s = unicodedata.normalize("NFKC", str(name))
    s = "".join("".join(c for c in unicodedata.normalize("NFKD", ch) if not unicodedata.combining(c))
                if unicodedata.name(ch, "").startswith("LATIN") else ch for ch in s)
    s = s.casefold().replace("đ", "d").replace("&", " and ")
    s = "".join(ch if ch.isalnum() or unicodedata.category(ch).startswith("M") else " " for ch in s)
    return re.sub(r"\s+", " ", s).strip()

def build_log_path():
    base = os.path.join(ROOT, "data", "private", "build")
    os.makedirs(base, exist_ok=True)
    return os.path.join(base, "import_log.md")

EMPTY = {"", "nan", "none", "null", "n/a", "na", "-"}
def clean(v):
    """Empty-ish strings become None."""
    if v is None:
        return None
    if isinstance(v, float) and v != v:
        return None
    s = str(v).strip()
    return None if s.lower() in EMPTY else s

MARKETS = ["Japan", "Indonesia", "Philippines", "Thailand", "Vietnam", "Bangladesh", "Pakistan",
           "Kenya", "Tanzania", "Uganda", "Rwanda"]
