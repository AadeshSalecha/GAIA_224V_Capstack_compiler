"""SatIR-style SQL pass: keep every provider that no validated restriction contradicts, and rank the rest.

A restriction can eliminate only if it is `only`/`excludes`, state = 'observed' and validated_at is not null.
Unresolved or missing information never eliminates (docs/04_mandate_layer.md).
"""

SQL = """
with facts as (            -- observed/imputed deal facts for this slot, plus the slot itself as the instrument fact
  select field, value_term, value_min, value_max from run.deal_fact
   where deal_id = %(deal)s and (slot is null or slot = %(slot)s) and state <> 'unresolved'
     and (value_term is not null or value_min is not null or value_max is not null)
  union all select 'instrument', %(slot)s, null, null
),
cl as (                    -- current clauses that apply to this slot
  select m.* from kb.mandate_clause_current m
   where (m.scope_type='institution' or (m.scope_type='branch' and exists (
            select 1 from facts f join kb.vocab_term t on t.term_id=f.value_term
            where f.field='geography' and lower(t.label)=lower(m.country_scope))))
     and (m.slot is null
      or exists (select 1 from kb.vocab_ancestor a where a.term_id = %(slot)s and a.ancestor_id = m.slot)
      or exists (select 1 from kb.vocab_ancestor a where a.term_id = m.slot and a.ancestor_id = %(slot)s))
),
restrict as (select * from cl where polarity in ('only', 'excludes') and state = 'observed'),
conflict as (
  -- excludes on a set field: the deal value is the excluded term or below it
  select r.canonical_id, r.clause_id, r.validated_at is not null as validated
    from restrict r join facts f on f.field = r.field
    join kb.vocab_ancestor a on a.term_id = f.value_term and a.ancestor_id = r.value_term
   where r.polarity = 'excludes' and r.value_term is not null
  union all
  -- only on a set field: the deal states a value and no `only` clause of that field is compatible with any stated value
  select r.canonical_id, r.clause_id, r.validated_at is not null
    from restrict r
   where r.polarity = 'only' and r.value_term is not null
     and exists (select 1 from facts f where f.field = r.field)
     and not exists (
       select 1 from restrict o join facts f on f.field = o.field
        where o.canonical_id = r.canonical_id and o.field = r.field and o.polarity = 'only'
          and o.value_term is not null
          and (o.validated_at is not null) = (r.validated_at is not null)
          and (exists (select 1 from kb.vocab_ancestor a where a.term_id = f.value_term and a.ancestor_id = o.value_term)
            or exists (select 1 from kb.vocab_ancestor a where a.term_id = o.value_term and a.ancestor_id = f.value_term)))
  union all
  -- only on a range field: the deal value falls outside every `only` range of that field. Several recorded ranges
  -- are read as alternatives (different products), the same way the solver reads them.
  select r.canonical_id, r.clause_id, r.validated_at is not null
    from restrict r join facts f on f.field = r.field
   where r.polarity = 'only' and r.value_term is null and r.field in ('ticket_usd', 'tenor_years')
     and not exists (
       select 1 from restrict o
        where o.canonical_id = r.canonical_id and o.field = r.field and o.polarity = 'only' and o.value_term is null
          and (o.validated_at is not null) = (r.validated_at is not null)
          and (o.value_min is null or coalesce(f.value_min, f.value_max) >= o.value_min)
          and (o.value_max is null or coalesce(f.value_max, f.value_min) <= o.value_max))
  union all
  -- excludes on a range field: the deal value falls inside the range
  select r.canonical_id, r.clause_id, r.validated_at is not null
    from restrict r join facts f on f.field = r.field
   where r.polarity = 'excludes' and r.value_term is null and r.field in ('ticket_usd', 'tenor_years')
     and coalesce(f.value_min, f.value_max) >= coalesce(r.value_min, '-infinity'::numeric)
     and coalesce(f.value_max, f.value_min) <= coalesce(r.value_max, 'infinity'::numeric)
),
support as (               -- fields of the deal that an observed clause supports
  select c.canonical_id, c.field,
         max(case c.confidence when 'high' then 3 when 'medium' then 2 else 1 end) as strength
    from cl c join facts f on f.field = c.field
   where c.state = 'observed' and c.polarity in ('allows', 'only')
     and ( (c.value_term is not null and exists (select 1 from kb.vocab_ancestor a
                                                 where a.term_id = f.value_term and a.ancestor_id = c.value_term))
        or (c.value_term is null and c.field in ('ticket_usd', 'tenor_years')
            and coalesce(f.value_min, f.value_max) >= coalesce(c.value_min, '-infinity'::numeric)
            and coalesce(f.value_max, f.value_min) <= coalesce(c.value_max, 'infinity'::numeric)) )
   group by 1, 2
),
agg as (
  select canonical_id, count(*) as n_supported, sum(strength) as strength,
         bool_or(field = 'geography') as geo_ok, bool_or(field = 'sector') as sector_ok
    from support group by 1
),
sector_p as (
  select s.canonical_id, max(s.p) as p
    from gaia.label_score s join kb.vocab_term t on t.gaia_label_id = s.label_id
    join facts f on f.field = 'sector'
    join kb.vocab_ancestor a on a.term_id = t.term_id and a.ancestor_id = f.value_term
   group by 1
),
deals as (
  select d.investor_id as canonical_id, count(*) as n
    from gaia.deal_history d
   where d.investor_id is not null
     and (d.instrument_term is null or d.instrument_term = %(slot)s
          or exists (select 1 from kb.vocab_ancestor a where a.term_id = %(slot)s and a.ancestor_id = d.instrument_term))
     and exists (select 1 from facts f join kb.vocab_term t on t.term_id = f.value_term
                  where f.field = 'geography' and lower(t.label) = lower(d.country))
   group by 1
)
select p.canonical_id,
       coalesce(bool_or(c.validated), false) as hard_conflict,
       count(c.clause_id) filter (where not c.validated) > 0 as soft_conflict,
       coalesce(max(a.n_supported), 0) as n_supported, coalesce(max(a.strength), 0) as strength,
       coalesce(bool_or(a.geo_ok), false) as geo_ok, coalesce(max(sp.p), 0) as sector_p,
       coalesce(max(dl.n), 0) as n_deals
  from gaia.provider p
  left join conflict c using (canonical_id)
  left join agg a using (canonical_id)
  left join sector_p sp using (canonical_id)
  left join deals dl using (canonical_id)
 where p.is_capital_provider
 group by p.canonical_id
"""


def shortlist(cur, deal_id, slot, keep_eliminated=False):
    """Return providers ranked for one slot. Each row: dict with flags and the rank inputs."""
    cols = ["canonical_id", "hard_conflict", "soft_conflict", "n_supported", "strength", "geo_ok", "sector_p", "n_deals"]
    rows = [dict(zip(cols, r)) for r in cur.execute(SQL, {"deal": deal_id, "slot": slot}).fetchall()]
    if not keep_eliminated:
        rows = [r for r in rows if not r["hard_conflict"]]
    rows.sort(key=lambda r: (r["hard_conflict"], -r["n_supported"], not r["geo_ok"], -float(r["strength"]),
                             -float(r["sector_p"]), -r["n_deals"], r["canonical_id"]))
    for i, r in enumerate(rows, 1):
        r["rank"] = i
        r["score"] = round(r["n_supported"] + float(r["strength"]) / 20 + float(r["sector_p"]) / 10
                           + min(r["n_deals"], 20) / 200, 4)
    return rows
