-- Supabase cut-over: replace the GAIA tables in `public` with the focused `gaia` and `kb` schemas.
--
-- Run by scripts/supabase_cutover.sh, in the same transaction that loads `gaia` and `kb`, so it applies
-- completely or not at all. See docs/07_sync_back.md.
--
-- Kept as they are:
--   * the warm-introductions data: public.warm_intro_institutions, public.warm_intro_people, schema warm_private;
--   * public.runs and public.audit_log, which the warm app writes to;
--   * the functions the warm app calls: public.app_*, public.warm_billy_*, begin_run, rollback_run, audit_row_change.
-- Replaced: public.institutions, institution_aliases and institution_facts become read-only views over gaia/kb
-- with the old column names, so the warm functions and views run unchanged until the warm mapping pass repoints them.
-- Dropped: every other GAIA table, the v_* views and the GAIA curation functions.

set local search_path = public, extensions;
set local lock_timeout = '15s';  -- give up (and roll back) rather than queue the warm app behind the swap

-- 0. What must survive: counts checked again at the end.
create temp table _before on commit drop as
select (select count(*) from pg_class where relnamespace = 'warm_private'::regnamespace and relkind in ('r', 'v')) as warm_rels,
       (select count(*) from pg_proc where pronamespace = 'warm_private'::regnamespace) as warm_funcs,
       (select count(*) from pg_proc where pronamespace = 'public'::regnamespace and (proname like 'app\_%' or proname like 'warm\_%')) as app_funcs,
       (select count(*) from warm_private.institutions) as warm_institutions,
       (select count(*) from public.warm_intro_institutions) as warm_intro_institutions,
       (select count(*) from public.warm_intro_people) as warm_intro_people;

-- 1. The two warm views that read public.institutions; DROP ... CASCADE removes them, so save and recreate them.
create temp table _warm_views on commit drop as
select c.oid::regclass::text as name, pg_get_viewdef(c.oid) as def, c.reloptions, c.relacl,
       obj_description(c.oid, 'pg_class') as comment,
       case c.relname when 'institutions_legacy' then 1 else 2 end as ord
from pg_class c
where c.oid in ('warm_private.institutions_legacy'::regclass, 'warm_private.institutions'::regclass);

-- 2. GAIA views and curation functions.
drop view if exists public.v_focused, public.v_institution_profile, public.v_sector_scores_pivot,
                     public.v_institutions, public.v_category_resolved;

do $$
declare f regprocedure;
begin
  for f in select p.oid::regprocedure from pg_proc p
           where p.pronamespace = 'public'::regnamespace
             and p.proname in ('shortlist_capital_providers', 'match_institution', 'merge_institutions', 'rename_institution',
                               'exclude_institution', 'set_verdict', 'add_market')
  loop execute format('drop function %s', f); end loop;
end $$;

-- 3. GAIA tables. CASCADE removes the two warm views saved above and the foreign keys from
--    warm_intro_institutions and warm_private.institution_registry to public.institutions.
drop table public.institutions, public.institution_aliases, public.institution_facts, public.evidence,
           public.source_records, public.transactions, public.sector_scores, public.sector_research,
           public.search_trends, public.cefr_dossiers, public.cefr_role_tags, public.crosswalk,
           public.category_overrides, public.llm_classifications, public.labels, public.markets,
           public.review_items, public.fuzzy_pair_verdicts, public.url_checks
  cascade;

drop function if exists public.touch_updated_at();

-- 4. Read access to gaia and kb, at parity with the old GAIA tables (RLS on, read_all for anon and authenticated).
--    Neither schema is exposed through the Data API; these grants serve the security_invoker views below.
grant usage on schema gaia, kb to anon, authenticated, service_role;
do $$
declare t regclass;
begin
  for t in select c.oid::regclass from pg_class c
           where c.relnamespace in ('gaia'::regnamespace, 'kb'::regnamespace) and c.relkind = 'r'
  loop
    execute format('alter table %s enable row level security', t);
    execute format('create policy read_all on %s for select to anon, authenticated using (true)', t);
    execute format('grant select on %s to anon, authenticated, service_role', t);
  end loop;
  for t in select c.oid::regclass from pg_class c
           where c.relnamespace in ('gaia'::regnamespace, 'kb'::regnamespace) and c.relkind = 'v'
  loop
    execute format('alter view %s set (security_invoker = true)', t);
    execute format('grant select on %s to anon, authenticated, service_role', t);
  end loop;
end $$;

-- 5. Compatibility views with the old names and columns. Columns with no counterpart in gaia/kb are NULL;
--    contact and decision-maker columns are always NULL (no personal data in the knowledge layer).
create view public.institutions with (security_invoker = true) as
with rows as (
  select p.canonical_id as id, 'active'::text as status, null::text as merged_into, p.* from gaia.provider p
  union all
  select m.source_canonical_id, 'merged', m.canonical_id, p.*
  from gaia.provider_id_map m join gaia.provider p on p.canonical_id = m.canonical_id
  where m.source_canonical_id <> m.canonical_id
)
select r.id as canonical_id, r.name, r.name as imported_name, null::text as investor_type_raw,
       r.category as investor_type_mapped, r.description, r.preference_notes, r.structure_raw,
       null::text as structure_mapped, r.stage_raw, null::text as stage_mapped, r.sector_vertical_raw,
       null::text as sector_vertical_mapped, r.min_check_raw as min_check_size, r.max_check_raw as max_check_size,
       r.target_geography_raw, null::text as target_geography_mapped, null::text as hq_location_raw,
       null::text as hq_location_mapped, null::text as tech_stack, r.website, r.aum_raw as aum_usd_b,
       null::text as contact_name, null::text as contact_email, null::text as contact_phone, null::text as contact_role,
       r.pilot_tier::text as tier, null::text as engagement_notes, r.source_url, r.source_layer as source,
       null::text as internal_source_sheet, r.provenance, null::text as validation_status, r.source_layer as layer,
       r.mandate_text as investment_criteria_mandate, r.track_record as core_relevant_track_record,
       null::text as decision_makers, null::text as engagement_status, null::text as source_path,
       r.home_market as inferred_country, null::text as source_type, r.website_status, null::text as source_url_status,
       r.search_volume, (r.family_control ->> 'family') as family_controlled, r.consumer_facing,
       r.consumer_facing_conf, r.energy_climate, r.energy_climate_conf, r.registry_extras,
       null::text as website_provenance_raw, r.status, r.merged_into, null::text as exclusion_reason,
       null::bigint as import_run, r.captured_at as created_at, r.captured_at as updated_at,
       to_tsvector('english', coalesce(r.name, '') || ' ' || coalesce(r.website, '') || ' ' || coalesce(r.description, '')
                   || ' ' || coalesce(r.preference_notes, '') || ' ' || coalesce(r.mandate_text, '')
                   || ' ' || coalesce(r.track_record, '')) as search_tsv,
       r.family_control
from rows r;

create view public.institution_aliases with (security_invoker = true) as
select a.canonical_id, a.alias, a.alias_norm, a.kind, null::timestamptz as created_at
from gaia.provider_alias a;

-- Facts: dossier text (dossier., product., partner. prefixes, which the warm search reads) and current mandate clauses.
create view public.institution_facts with (security_invoker = true) as
with f as (
  select -abs(hashtextextended(d.country || '/' || d.dossier_id || '/' || x.k, 0)) as id, d.canonical_id, x.k as fact_key,
         x.content, null::jsonb as value, null::text as confidence, d.citations, 'dossier'::text as source_type,
         null::date as as_of, 'dossier'::text as layer, jsonb_build_object('dossier_id', d.dossier_id, 'country', d.country) as source_ref
  from gaia.dossier d
  cross join lateral (values ('dossier.summary', d.summary), ('dossier.writeup', d.writeup),
                             ('product.core_products', d.core_products::text),
                             ('partner.funding_and_partners', d.funding_and_partners::text)) as x(k, content)
  where d.canonical_id is not null and x.content is not null
  union all
  select c.clause_id, c.canonical_id, 'mandate.' || c.field, coalesce(c.evidence_quote, c.value_text, c.value_term),
         jsonb_build_object('polarity', c.polarity, 'value_term', c.value_term, 'value_min', c.value_min,
                            'value_max', c.value_max, 'value_text', c.value_text, 'slot', c.slot, 'state', c.state),
         c.confidence::text, case when c.evidence_url is null then null else jsonb_build_array(c.evidence_url) end,
         c.source_kind::text, c.as_of, 'mandate', jsonb_build_object('clause_id', c.clause_id)
  from kb.mandate_clause_current c
)
select f.id, f.canonical_id, f.fact_key, f.content, f.value, f.confidence, f.citations, f.source_type, f.as_of,
       null::timestamptz as created_at, null::timestamptz as updated_at, null::text as created_by, null::bigint as run_id,
       null::bigint as import_run, to_tsvector('english', coalesce(f.content, '')) as search_tsv, f.layer, f.source_ref
from f;

revoke all on public.institutions, public.institution_aliases, public.institution_facts from anon, authenticated, service_role;
grant select on public.institutions, public.institution_aliases, public.institution_facts to anon, authenticated, service_role;

comment on view public.institutions is 'Compatibility view over gaia.provider (+ merged ids from gaia.provider_id_map) for the warm-intro app. Read gaia.* directly in new code.';
comment on view public.institution_aliases is 'Compatibility view over gaia.provider_alias for the warm-intro app.';
comment on view public.institution_facts is 'Compatibility view over gaia.dossier and kb.mandate_clause_current for the warm-intro app.';

-- 6. Recreate the warm views with their old definitions, options, grants and comments.
do $$
declare v record; a record;
begin
  for v in select * from _warm_views order by ord loop
    execute format('create view %s %s as %s', v.name,
                   case when v.reloptions is null then '' else 'with (' || array_to_string(v.reloptions, ', ') || ')' end,
                   v.def);
    execute format('revoke all on %s from public, anon, authenticated, service_role', v.name);
    for a in select (aclexplode(v.relacl)).* loop
      execute format('grant %s on %s to %s', a.privilege_type, v.name,
                     case when a.grantee = 0 then 'public' else quote_ident(pg_get_userbyid(a.grantee)) end);
    end loop;
    if v.comment is not null then execute format('comment on view %s is %L', v.name, v.comment); end if;
  end loop;
end $$;

-- 7. Nothing of the warm app was lost.
do $$
declare b record; n_rels int; n_funcs int; n_app int; n_inst bigint;
begin
  select * into b from _before;
  select count(*) into n_rels from pg_class where relnamespace = 'warm_private'::regnamespace and relkind in ('r', 'v');
  select count(*) into n_funcs from pg_proc where pronamespace = 'warm_private'::regnamespace;
  select count(*) into n_app from pg_proc where pronamespace = 'public'::regnamespace and (proname like 'app\_%' or proname like 'warm\_%');
  select count(*) into n_inst from warm_private.institutions;
  if n_rels <> b.warm_rels or n_funcs <> b.warm_funcs or n_app <> b.app_funcs then
    raise exception 'warm objects changed: rels % -> %, funcs % -> %, app funcs % -> %',
      b.warm_rels, n_rels, b.warm_funcs, n_funcs, b.app_funcs, n_app;
  end if;
  if n_inst <> b.warm_institutions
     or (select count(*) from public.warm_intro_institutions) <> b.warm_intro_institutions
     or (select count(*) from public.warm_intro_people) <> b.warm_intro_people then
    raise exception 'warm rows changed (warm_private.institutions % -> %)', b.warm_institutions, n_inst;
  end if;
  if exists (select canonical_id from public.institutions group by 1 having count(*) > 1) then
    raise exception 'duplicate canonical_id in public.institutions';
  end if;
end $$;
