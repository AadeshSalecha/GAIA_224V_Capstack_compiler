"""Shared helpers: local DB connection, snapshot path, name normalisation."""
import os, re, unicodedata, json, glob
import psycopg
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT, ".env"))
LOCAL_DB_URL = os.environ.get("LOCAL_DB_URL", "postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v")

def local():
    return psycopg.connect(LOCAL_DB_URL)

def snapshot_dir(day=None):
    """Latest snapshot directory unless a date is given."""
    base = os.path.join(ROOT, "data", "snapshot")
    if day:
        return os.path.join(base, day)
    return sorted(glob.glob(os.path.join(base, "20*")))[-1]

def norm(name):
    """Normalise a name for matching. The same function builds gaia.provider_alias.alias_norm."""
    if name is None:
        return ""
    s = unicodedata.normalize("NFKD", str(name))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).replace("đ", "d").replace("Đ", "D")
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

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
