"""Point every capstack / scripts import at the evaluation copy of the database.

Import this module first. The evaluation database (gaia224v_eval) is a dump-and-restore copy of the local
database in which the held-out deals are removed; the database the web app uses is never touched.
Create it with:
  docker exec gaia224v-db psql -U gaia -d postgres -c "create database gaia224v_eval template template0"
  docker exec gaia224v-db sh -c "pg_dump -U gaia -d gaia224v | psql -q -U gaia -d gaia224v_eval"
"""
import os, sys
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT, ".env"))
EVAL_DB_URL = os.environ.get("EVAL_DB_URL", "postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v_eval")
assert EVAL_DB_URL.rstrip("/").endswith("_eval"), "refusing to run an evaluation against a non-eval database"
# EVAL_USE_MAIN=1: tests that hold nothing out (data-room case studies) read the full local database instead.
# They only write run.* rows there.
if os.environ.get("EVAL_USE_MAIN") != "1":
    os.environ["LOCAL_DB_URL"] = EVAL_DB_URL
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
RESULTS = os.path.join(ROOT, "eval", "results")
# OFFLINE_SCRATCH=1 (or a directory): tests write results, top lists and case-study runs under a scratch directory
# (default data/private/offline_scratch/) instead of eval/results and the caches. Inputs are still read from the real places.
SCRATCH = os.environ.get("OFFLINE_SCRATCH") or None
if SCRATCH:
    SCRATCH = os.path.join(ROOT, "data", "private", "offline_scratch") if SCRATCH == "1" else os.path.abspath(SCRATCH)
OUTPUT = os.path.join(SCRATCH, "results") if SCRATCH else RESULTS
os.makedirs(OUTPUT, exist_ok=True)
