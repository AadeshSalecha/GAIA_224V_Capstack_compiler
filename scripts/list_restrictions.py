"""List every restriction (`only` / `excludes` clause) with its evidence, for a person to validate.

Prints a table and writes data/private/restrictions_to_validate.csv (git-ignored, because some quotes
come from interviews). Run: .venv/bin/python scripts/list_restrictions.py
"""
import csv, os
from common import local

Q = """
select c.clause_id, p.canonical_id, p.name, c.field, c.polarity,
       coalesce(v.label, nullif(concat_ws(' to ', c.value_min, c.value_max), ''), c.value_text) as value,
       c.field <> 'exclusion' and (c.value_term is not null or c.value_min is not null or c.value_max is not null) as solver_checks,
       c.source_kind, c.confidence, c.as_of, c.validated_by, c.evidence_quote, c.evidence_url
from kb.mandate_clause_current c
join gaia.provider p using (canonical_id)
left join kb.vocab_term v on v.term_id = c.value_term
where c.polarity in ('only', 'excludes')
order by solver_checks desc, c.field, p.name
"""

with local() as c:
    cur = c.execute(Q)
    cols = [d.name for d in cur.description]
    rows = cur.fetchall()

out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "private", "restrictions_to_validate.csv")
with open(out, "w", newline="") as f:
    w = csv.writer(f); w.writerow(cols); w.writerows(rows)

n = sum(1 for r in rows if r[6])
print(f"{len(rows)} restrictions: {n} the solver can check, {len(rows) - n} free-text. Full evidence in {out}\n")
for r in rows:
    d = dict(zip(cols, r))
    print(f"{d['clause_id']:>6} {'solver' if d['solver_checks'] else 'text  '} {d['name'][:38]:<38} {d['field']:<11} {d['polarity']:<8} "
          f"{str(d['value'])[:44]:<44} {d['source_kind']}/{d['confidence']}{' VALIDATED' if d['validated_by'] else ''}")
