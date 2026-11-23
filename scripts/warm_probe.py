"""Smoke test for the warm-intro app's database functions in Supabase (or a restored copy of it).

Calls read-only warm functions, each in a transaction that is rolled back, and records only whether it succeeded,
the result's length and an md5 fingerprint (never the content: the results hold personal data).
Run it before and after a schema change and compare the two files. See docs/warm_unification.md.

Usage: .venv/bin/python scripts/warm_probe.py <db-url> <out.json> [before.json]
Against production, member-only functions refuse ("Sign in with your Hyfin Google account"); that is expected.
"""
import hashlib, json, sys, time
import psycopg

CALLS = [
    ("search", "select warm_private.search(%s, '{}'::jsonb)", ("solar",)),
    ("search_bank", "select warm_private.search(%s, '{}'::jsonb)", ("bank",)),
    ("search_empty", "select warm_private.search('', '{}'::jsonb)", ()),
    ("lookup", "select warm_private.lookup()", ()),
    ("coverage", "select warm_private.coverage()", ()),
    ("classification_providers", "select warm_private.classification_providers()", ()),
    ("resolve_company", "select warm_private.resolve_company(%s)", ("Asian Development Bank",)),
    ("graph", "select warm_private.graph('{}'::jsonb)", ()),
    ("network", "select warm_private.network()", ()),
    ("view_institutions", "select count(*), count(nullif(website, '')), count(nullif(description, '')) from warm_private.institutions", ()),
    ("view_legacy", "select count(*) from warm_private.institutions_legacy", ()),
]


def main(url, out, before=None):
    conn = psycopg.connect(url)
    cur = conn.cursor()
    keys = [r[0] for r in cur.execute("select key from warm_private.institutions where canonical_id is not null order by key limit 3")]
    conn.rollback()
    calls = CALLS + [("institution_summaries", "select warm_private.institution_summaries(%s)", (keys,)),
                     ("institution_paths_bulk", "select warm_private.institution_paths_bulk(%s, '{}'::jsonb)", (keys,))]
    for i, k in enumerate(keys):
        calls += [(f"institution[{i}]", "select warm_private.institution(%s)", (k,)),
                  (f"institution_summary[{i}]", "select warm_private.institution_summary(%s)", (k,)),
                  (f"evidence[{i}]", "select warm_private.evidence('institution', %s)", (k,))]
    res = {}
    for name, sql, args in calls:
        t = time.time()
        try:
            s = json.dumps(cur.execute(sql, args).fetchall(), default=str, sort_keys=True)
            res[name] = {"ok": True, "len": len(s), "md5": hashlib.md5(s.encode()).hexdigest()[:8]}
        except Exception as e:
            res[name] = {"ok": False, "err": str(e).splitlines()[0][:200]}
        res[name]["ms"] = int((time.time() - t) * 1000)
        conn.rollback()
    json.dump(res, open(out, "w"), indent=1)
    prev = json.load(open(before)) if before else {}
    for name, r in res.items():
        p = prev.get(name)
        cmp = "" if p is None else (" same" if p.get("md5") == r.get("md5") else " CHANGED")
        print(f"{name:28} {'ok ' if r['ok'] else 'ERR'} {r.get('len', r.get('err'))} {r['ms']} ms{cmp}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
