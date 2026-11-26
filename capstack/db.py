import os
import psycopg
from dotenv import load_dotenv

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
load_dotenv(os.path.join(ROOT, ".env"))
LOCAL_DB_URL = os.environ.get("LOCAL_DB_URL", "postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v")


def connect():
    from .local_upgrade import ensure_local_schema
    conn = psycopg.connect(LOCAL_DB_URL)
    try:
        ensure_local_schema(conn)
    except Exception:
        conn.close()
        raise
    return conn


class Vocab:
    """Vocabulary hierarchy held in memory: ancestors (incl. self) and descendants (incl. self) per term."""

    def __init__(self, cur):
        self.kind, self.label = {}, {}
        for t, k, lab in cur.execute("select term_id, kind, label from kb.vocab_term").fetchall():
            self.kind[t], self.label[t] = k, lab
        self.anc = {t: {} for t in self.kind}      # term -> {ancestor: depth}
        self.desc = {t: set() for t in self.kind}
        for t, a, d in cur.execute("select term_id, ancestor_id, depth from kb.vocab_ancestor").fetchall():
            self.anc[t][a] = d
            self.desc[a].add(t)

    def covers(self, clause_term, deal_term):
        """Depth if clause_term equals or is an ancestor of deal_term, else None."""
        return self.anc.get(deal_term, {}).get(clause_term)

    def related(self, a, b):
        return a in self.anc.get(b, {}) or b in self.anc.get(a, {})

    def terms(self, kind):
        return sorted(t for t, k in self.kind.items() if k == kind)

    def name(self, t):
        return self.label.get(t, t)
