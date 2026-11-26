"""Keep human validations across rebuilds.

A rebuild reloads every clause and gives it a new id, so validations are also kept in
data/curation/validations.csv, keyed by what the clause says, and re-applied at the end of build_all.sh.
  python scripts/validations.py save    # write the file from the database (the web app does this on every validation)
  python scripts/validations.py apply   # mark matching clauses as validated again
"""
import csv, os, sys
from common import local, ROOT

PATH = os.path.join(ROOT, "data", "curation", "validations.csv")
KEY = ["canonical_id", "field", "polarity", "value_term", "value_min", "value_max", "value_text", "slot"]


def save(conn):
    rows = conn.execute(f"select {', '.join(KEY)}, validated_by, validated_at from kb.mandate_clause "
                        "where validated_at is not null and superseded_by is null order by 1, 2, 3").fetchall()
    with open(PATH, "w", newline="") as f:
        w = csv.writer(f); w.writerow(KEY + ["validated_by", "validated_at"]); w.writerows(rows)
    return len(rows)


def apply(conn):
    if not os.path.exists(PATH):
        return 0, 0
    n = miss = 0
    idmap = dict(conn.execute("select source_canonical_id,canonical_id from gaia.provider_id_map").fetchall())
    for r in csv.DictReader(open(PATH)):
        original_id = r["canonical_id"]
        r["canonical_id"] = idmap.get(original_id,original_id)
        cond = " and ".join(f"{k} is not distinct from %s" for k in KEY)
        vals = [r[k] if r[k] != "" else None for k in KEY]
        hit = conn.execute(f"update kb.mandate_clause set validated_by = %s, validated_at = %s where {cond} and superseded_by is null "
                           "and (scope_type='institution' or source_scope_key=%s)",
                           [r["validated_by"], r["validated_at"]] + vals+[original_id]).rowcount
        n += bool(hit); miss += not hit
    return n, miss


if __name__ == "__main__":
    with local() as c:
        if sys.argv[1:] == ["save"]:
            print("validations saved:", save(c))
        else:
            n, miss = apply(c)
            print(f"validations re-applied: {n}; no longer matching any clause: {miss}")
