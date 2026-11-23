"""List source_records names whose canonical_id has no institution row, with the closest providers.

Output: data/curation/orphan_candidates.csv, for a human or subagent to judge (docs/01_import.md).
"""
import csv, difflib, os
import pandas as pd
from common import ROOT, local, snapshot_dir, norm

snap = snapshot_dir()
sr = pd.read_csv(os.path.join(snap, "source_records.csv"), dtype=str, keep_default_na=False)
st = pd.read_csv(os.path.join(snap, "institution_status.csv"), dtype=str, keep_default_na=False)
orph = sr[~sr.canonical_id.isin(st.canonical_id)].drop_duplicates("canonical_id")
with local() as c:
    prov = c.execute("select canonical_id, name, category, coalesce(home_market,'global') from gaia.provider").fetchall()
    al = c.execute("select canonical_id, alias_norm from gaia.provider_alias").fetchall()
by_norm = {}
for cid, name, cat, hm in prov:
    by_norm.setdefault(norm(name), []).append(cid)
for cid, an in al:
    by_norm.setdefault(an, []).append(cid)
info = {p[0]: p for p in prov}
keys = list(by_norm)
rows = []
for r in orph.itertuples():
    n = norm(r.name)
    exact = by_norm.get(n, [])
    close = [] if exact else difflib.get_close_matches(n, keys, n=3, cutoff=0.72)
    cands = exact or [by_norm[k][0] for k in close]
    rows.append([r.canonical_id, r.name, r.inferred_country, "exact" if exact else ("close" if close else "none"),
                 " || ".join(f"{c} | {info[c][1]} | {info[c][2]} | {info[c][3]}" for c in dict.fromkeys(cands))])
out = os.path.join(ROOT, "data", "curation", "orphan_candidates.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(["orphan_id", "orphan_name", "country", "match", "candidates"]); w.writerows(rows)
print(pd.Series([r[3] for r in rows]).value_counts().to_dict(), "->", out)
