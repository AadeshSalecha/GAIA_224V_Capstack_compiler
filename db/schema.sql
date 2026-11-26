-- GAIA compiler schema. PostgreSQL 17. Apply with psql -f on an empty database.
-- gaia (shared identity and provider facts), kb (mandates), run (local engine output).
-- Design notes live in docs/; this file is the single source of truth for table shapes.

create schema gaia;
create schema kb;
create schema run;

-- Shared stable identity module; never truncated by rebuild or publish.
create schema if not exists extensions;
create extension if not exists unaccent with schema extensions;
\ir institution_registry.sql

-- Shared enums ---------------------------------------------------------------

create type kb.confidence as enum ('high', 'medium', 'low');

-- Where a fact came from. kb.confidence_rule maps each kind to a default confidence.
create type kb.source_kind as enum (
  'stated_mandate',   -- the provider's own published mandate or policy
  'regulatory_rule',  -- a regulator's rule about what the provider may hold or do
  'observed_deal',    -- derived from gaia.deal_history
  'interview',        -- live interview transcript or notes
  'pitchbook',        -- marketing material: capability, not live appetite
  'desk_research',    -- web research with a cited URL
  'gaia_field',       -- copied from a GAIA column or dossier
  'model_tag',        -- GAIA sector/role probability
  'category_prior'    -- default for the provider's category (kb.category_prior)
);

-- gaia: the GAIA snapshot (data/snapshot/), scoped and merged -----------------

create table gaia.snapshot (
  snapshot_id   int generated always as identity primary key,
  taken_at      timestamptz not null,
  source        text not null,          -- e.g. 'supabase:mpraefffesshegofgfbr'
  notes         text
);

create table gaia.provider (
  canonical_id          text primary key references gaia.institution(canonical_id),
  name                  text not null,
  category              text not null,   -- v_institutions.investor_type_resolved (18 values incl. REVIEW), or 'Ecosystem Organisation'
  is_capital_provider   boolean not null default true,    -- false = kept for reference (e.g. a think tank); never returned by matching
  category_source       text,
  home_market           text,            -- one of the 11 markets; null for global-layer rows
  is_global             boolean not null default false,   -- inferred_country in ('Spine','Global')
  in_focus_cohort       boolean not null default false,   -- see docs/01_import.md
  scope_reason          text not null check (scope_reason in ('core', 'global', 'evidence', 'tail_signal', 'curated_new')),
  source_layer          text,
  description           text,
  mandate_text          text,            -- investment_criteria_mandate
  preference_notes      text,
  track_record          text,            -- core_relevant_track_record
  research_summary      text,            -- sector_research.summary
  structure_raw         text,            -- structure_mapped; messy, never gate on it
  stage_raw             text,
  sector_vertical_raw   text,
  target_geography_raw  text,            -- mostly repeats home market
  min_check_raw         text,
  max_check_raw         text,
  aum_raw               text,
  website               text,
  website_status        text,
  search_volume         numeric,
  consumer_facing       text,
  consumer_facing_conf  text,
  energy_climate        text,            -- 'no-signal' means no evidence found, not absence
  energy_climate_conf   text,
  cefr_role             text,
  cefr_role_confidence  numeric,
  cefr_market_relevance jsonb,           -- {market: p} for the 7 Asian markets
  is_verified           boolean not null default false,  -- derived from validation_status; see docs/01_import.md
  category_confidence   text,            -- from category_overrides / llm_classifications / review_categories.csv
  pilot_tier            smallint,        -- 1-3 from TARA pilot sheets only; not a Hyfin priority, do not rank on it
  family_control        jsonb,           -- {family, control, confidence}; 71 rows
  registry_extras       jsonb,           -- regulator register fields (licence numbers etc.), kept verbatim
  provenance            text,
  source_url            text,
  merged_from           text[] not null default '{}',     -- canonical_ids folded into this row
  captured_at           timestamptz not null,             -- snapshot time; GAIA has no per-field fact dates
  snapshot_id           int not null references gaia.snapshot
);
create index on gaia.provider (category);
create index on gaia.provider (home_market);

create table gaia.provider_source_scope (
 source_scope_key text primary key,
 canonical_id text not null references gaia.provider,
 scope_type text not null default 'institution' check(scope_type in ('institution','branch','program','fund','facility')),
 country_scope text,
 profile jsonb not null
);
create index if not exists provider_source_scope_canonical_id_idx
 on gaia.provider_source_scope(canonical_id);

-- Every canonical_id seen in the snapshot scope, pointing at the surviving row.
create view gaia.provider_id_map with (security_invoker=true) as
 select x.source_id as source_canonical_id,x.canonical_id,
        case when x.source_id=x.canonical_id then 'self' else 'merged' end as relation,
        null::text as merge_cause,null::text as note
 from gaia.institution_source_identifier x join gaia.provider p using(canonical_id)
 where x.source_system='gaia_canonical_id';

-- Logical provider subsets of the shared registry, never independent stores.
create view gaia.provider_relation with (security_invoker=true) as
 select r.subject_id as canonical_id,r.object_id as related_canonical_id,
        r.relation_type as relation,null::text as note
 from gaia.institution_relation r join gaia.provider p on p.canonical_id=r.subject_id;

create view gaia.provider_alias with (security_invoker=true) as
 select distinct a.canonical_id,a.alias,a.alias_norm,a.kind
 from gaia.institution_alias a join gaia.provider p using(canonical_id)
 where a.context='{}'::jsonb;

create table gaia.label (
  label_id    text primary key,
  kind        text not null,            -- sector | role | generalist
  group_name  text,
  description text
);

create table gaia.label_score (
  canonical_id text not null references gaia.provider,
  label_id     text not null references gaia.label,
  p            numeric not null check (p between 0 and 1),
  basis        text not null check (basis in ('web_research', 'gaia_text')),
  run          text not null,           -- '2026-10'
  primary key (canonical_id, label_id)
);

create table gaia.evidence (
  evidence_id  bigint generated always as identity primary key,
  canonical_id text not null references gaia.provider,
  label_id     text references gaia.label,
  url          text not null,
  quote        text not null,
  source_type  text,
  as_of        date,                    -- null when the source row has no parseable date
  as_of_raw    text
);
create index on gaia.evidence (canonical_id);

create table gaia.dossier (
  dossier_id           text not null,
  country              text not null,
  canonical_id         text references gaia.provider,   -- 103 source rows have none
  source_canonical_id  text,            -- unchanged source identity before canonicalisation
  name                 text not null,
  role_hint            text,
  financing_model      text,
  summary              text,
  writeup              text,
  core_products        jsonb,
  funding_and_partners jsonb,
  funding_gap_evidence text,
  citations            jsonb,
  web_verified         boolean,
  non_traditional      boolean,
  exclude_reason       text,            -- researcher's note on weak CORE relevance; a soft flag, never an exclusion
  tara_outbound        jsonb,           -- vehicles the institution runs in other markets
  primary key (country, dossier_id)
);
create index on gaia.dossier (canonical_id);

-- Past deals. Two sources share one shape: GAIA dossier transactions and public DFI disclosures.
create table gaia.deal_history (
  deal_history_id      bigint generated always as identity primary key,
  source               text not null check (source in ('gaia_dossier', 'dfi_dashboard')),
  source_ref           text,                            -- txn_key or dfi project_id
  investor_id          text references gaia.provider,
  investor_name        text not null,
  counterparty_id      text references gaia.provider,
  counterparty_name    text,
  country              text,
  sector_raw           text,
  role_raw             text,                            -- lender / equity / arranger / guarantor (dossier rows)
  instrument_raw       text,
  instrument_term      text,                            -- kb.vocab_term id; FK added below
  amount_usd           numeric,                         -- null if unknown, unparseable or zero
  amount_raw           text,
  currency_raw         text,
  deal_date            date,
  deal_year            int,
  status               text,
  source_url           text,
  amount_suspect       boolean not null default false,  -- above the sanity cap; excluded from ticket statistics
  confidence           kb.confidence not null,
  captured_at          timestamptz not null
);
create index on gaia.deal_history (investor_id);
create index on gaia.deal_history (counterparty_id);

-- kb: vocabulary and mandates -------------------------------------------------

-- One hierarchy per kind. A term matches a deal value if it equals it or is an ancestor of it.
create table kb.vocab_term (
  term_id   text primary key,            -- 'geo:vietnam', 'geo:asean', 'sector:mob_e2w', 'instr:senior_debt'
  kind      text not null check (kind in ('geography', 'sector', 'instrument', 'currency')),
  label     text not null,
  parent_id text references kb.vocab_term,
  gaia_label_id text references gaia.label,   -- sector terms that mirror a GAIA label
  notes     text
);
alter table gaia.deal_history
  add constraint deal_history_instrument_fk foreign key (instrument_term) references kb.vocab_term;

-- Closure table, rebuilt after vocab edits, so SQL can test ancestry without recursion.
create table kb.vocab_ancestor (
  term_id     text not null references kb.vocab_term,
  ancestor_id text not null references kb.vocab_term,
  depth       int not null,
  primary key (term_id, ancestor_id)
);

create table kb.source_document (
  source_document_id bigint generated always as identity primary key,
  kind        kb.source_kind not null,
  title       text not null,
  ref         text,                      -- Drive file id, URL or repo path. Never the document body.
  doc_date    date,                      -- when the statement was made; null if unknown
  captured_at timestamptz not null,
  is_private  boolean not null default false,
  notes       text
);

create table kb.confidence_rule (
  source_kind kb.source_kind primary key,
  default_confidence kb.confidence not null,
  rationale   text not null
);

create table kb.category_prior (
  category_prior_id int generated always as identity primary key,
  category   text not null,              -- gaia.provider.category
  field      text not null,
  polarity   text not null,
  value_term text references kb.vocab_term,
  value_min  numeric,
  value_max  numeric,
  rationale  text not null
);

-- One row = one typed condition on one provider. See docs/04_mandate_layer.md for semantics.
create table kb.mandate_clause (
  clause_id    bigint generated always as identity primary key,
  canonical_id text not null references gaia.provider,
  source_scope_key text,                -- provenance only; no scope inferred from an ID remap
  scope_type text not null default 'institution' check(scope_type in ('institution','branch','program','fund','facility')),
  country_scope text,                   -- explicit branch/programme geography only; NULL = institution-wide
  field        text not null check (field in
                 ('geography', 'sector', 'instrument', 'currency', 'ticket_usd', 'tenor_years', 'exclusion')),
  polarity     text not null check (polarity in ('allows', 'only', 'excludes')),
  value_term   text references kb.vocab_term,   -- set-valued fields
  value_min    numeric,                         -- range fields
  value_max    numeric,
  value_text   text,                            -- free-text exclusions
  slot         text references kb.vocab_term,   -- instrument this clause applies to; null = all
  state        text not null check (state in ('observed', 'imputed', 'searched_not_found', 'quarantined')),
  -- provenance: the four keys every fact carries
  as_of        date,                            -- when the fact was true or stated; null if unknown
  captured_at  timestamptz not null,
  confidence   kb.confidence not null,
  source_kind  kb.source_kind not null,
  -- evidence
  source_document_id bigint references kb.source_document,
  evidence_quote text,
  evidence_url   text,
  -- lifecycle
  extractor    text not null,                   -- 'import', 'llm:<model>', 'human:<initials>'
  validated_by text,
  validated_at timestamptz,
  superseded_by bigint references kb.mandate_clause,
  check (num_nonnulls(value_term, value_min, value_max, value_text) >= 1)
);
create index on kb.mandate_clause (canonical_id, field);
create index on kb.mandate_clause (field, value_term);

-- One row per provider the LLM extractor has processed, so a re-run skips them.
-- One row per attempt to read mandate facts for a provider: LLM extraction over GAIA text, or web research.
-- An attempt that kept nothing is a record that we looked and found nothing usable, so a later pass can skip or
-- retry it on purpose. Fields searched but not found = the six solver fields minus fields_found.
create table kb.extraction_log (
  attempt_id    bigint generated always as identity primary key,
  canonical_id  text not null,
  extractor     text,                -- llm:<model> (GAIA text), llm:<model>:web (web, API), llm:<model>:web-subagent
  n_findings    int,                 -- web research: findings returned (quote plus URL); null for GAIA text
  n_kept        int,                 -- clauses kept
  n_rejected    int,                 -- web: findings whose quote was not found on the page; text: clauses dropped
  fields_found  text[],              -- fields with at least one kept clause from this attempt
  input_tokens  int,
  output_tokens int,
  note          text,                -- e.g. 'nothing found', 'findings, none usable'
  ran_at        timestamptz default now()
);
create index on kb.extraction_log (canonical_id);

-- Current clauses only.
create view kb.mandate_clause_current as
  select * from kb.mandate_clause where superseded_by is null and state <> 'quarantined';

-- JSON shape for the LLM and the front end: per provider, per field, a list of
-- {value, polarity, state, as_of, captured_at, confidence, source_kind}.
create view kb.provider_mandate_json as
  select canonical_id,
         jsonb_object_agg(field, clauses) as mandate
  from (
    select canonical_id, field,
           jsonb_agg(jsonb_build_object(
             'value', coalesce(value_term, value_text),
             'min', value_min, 'max', value_max,
             'polarity', polarity, 'slot', slot, 'state', state,
             'as_of', as_of, 'captured_at', captured_at,
             'confidence', confidence, 'source_kind', source_kind,
             'quote', evidence_quote,'source_scope_key',source_scope_key,'scope_type',scope_type,'country_scope',country_scope)) as clauses
    from kb.mandate_clause_current
    group by canonical_id, field
  ) t
  group by canonical_id;

-- run: deals and results ------------------------------------------------------

create table run.deal (
  deal_id    bigint generated always as identity primary key,
  name       text not null,
  brief      text not null,              -- exactly what the analyst pasted
  created_at timestamptz not null default now()
);

create table run.deal_fact (
  deal_fact_id bigint generated always as identity primary key,
  deal_id      bigint not null references run.deal,
  slot         text references kb.vocab_term,   -- capital-stack slot; null = whole deal
  field        text not null,
  value_term   text references kb.vocab_term,
  value_min    numeric,
  value_max    numeric,
  value_text   text,
  state        text not null check (state in ('observed', 'imputed', 'unresolved')),
  evidence_quote text                           -- span of the brief
);

create table run.match_run (
  match_run_id bigint generated always as identity primary key,
  system       text not null,            -- 'satir_verdict', 'rules_only', 'llm_judge', ...
  config       jsonb not null,
  model        text,
  started_at   timestamptz not null default now()
);

create table run.match_result (
  match_run_id bigint not null references run.match_run,
  deal_id      bigint not null references run.deal,
  slot         text not null references kb.vocab_term,
  canonical_id text not null references gaia.provider,
  stage        text not null check (stage in ('shortlist', 'verdict')),
  verdict      text check (verdict in ('eligible', 'ineligible', 'inconclusive')),
  rank         int,
  score        numeric,
  assumptions  jsonb,                    -- unresolved or imputed conditions the verdict relied on
  pivotal      jsonb,                    -- fewest facts that would flip the verdict
  rationale    text,
  cost_usd     numeric,
  latency_ms   int,
  primary key (match_run_id, deal_id, slot, canonical_id)
);

-- Added after the first evaluation runs: without these, deleting clauses and writing verdicts scan whole tables.
create index if not exists mandate_clause_superseded_by_idx on kb.mandate_clause (superseded_by);
create index if not exists match_result_run_idx on run.match_result (match_run_id, slot, canonical_id);
