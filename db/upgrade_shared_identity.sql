-- Planned compiler upgrade after the shared registry/genesis seed and after
-- Warm has replaced its compatibility-view dependencies. Run transactionally.
-- No CASCADE: unknown dependencies abort rather than disappearing silently.
SET LOCAL lock_timeout='10s';

-- The coordinated genesis seed has already admitted the reviewed valid
-- associations. Never copy legacy stores again: that would resurrect rejected
-- aliases or replace typed links with generic relationships.
DO $upgrade$
BEGIN
 IF EXISTS(SELECT 1 FROM gaia.provider p
           WHERE gaia.resolve_institution_identifier(p.canonical_id,'gaia_canonical_id') IS NULL) THEN
  RAISE EXCEPTION 'Reviewed registry seed does not cover every legacy provider source ID';
 END IF;
 IF EXISTS(SELECT 1 FROM pg_class WHERE oid=to_regclass('gaia.provider_alias') AND relkind='r') THEN
  DROP TABLE gaia.provider_alias;
 END IF;
 IF EXISTS(SELECT 1 FROM pg_class WHERE oid=to_regclass('gaia.provider_id_map') AND relkind='r') THEN
  DROP TABLE gaia.provider_id_map;
 END IF;
 IF EXISTS(SELECT 1 FROM pg_class WHERE oid=to_regclass('gaia.provider_relation') AND relkind='r') THEN
  DROP TABLE gaia.provider_relation;
 END IF;
END $upgrade$;

CREATE OR REPLACE VIEW gaia.provider_id_map WITH(security_invoker=true) AS
 SELECT x.source_id AS source_canonical_id,x.canonical_id,
  CASE WHEN x.source_id=x.canonical_id THEN 'self' ELSE 'merged' END AS relation,
  NULL::text AS merge_cause,NULL::text AS note
 FROM gaia.institution_source_identifier x JOIN gaia.provider p USING(canonical_id)
 WHERE x.source_system='gaia_canonical_id';
CREATE OR REPLACE VIEW gaia.provider_relation WITH(security_invoker=true) AS
 SELECT r.subject_id AS canonical_id,r.object_id AS related_canonical_id,
  r.relation_type AS relation,NULL::text AS note
 FROM gaia.institution_relation r JOIN gaia.provider p ON p.canonical_id=r.subject_id;
CREATE OR REPLACE VIEW gaia.provider_alias WITH(security_invoker=true) AS
 SELECT DISTINCT a.canonical_id,a.alias,a.alias_norm,a.kind
 FROM gaia.institution_alias a JOIN gaia.provider p USING(canonical_id) WHERE a.context='{}'::jsonb;

CREATE TABLE IF NOT EXISTS gaia.provider_source_scope(
 source_scope_key text PRIMARY KEY,
 canonical_id text NOT NULL REFERENCES gaia.provider,
 scope_type text NOT NULL DEFAULT 'institution' CHECK(scope_type IN('institution','branch','program','fund','facility')),
 country_scope text,
 profile jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS provider_source_scope_canonical_id_idx
 ON gaia.provider_source_scope(canonical_id);
ALTER TABLE gaia.dossier ADD COLUMN IF NOT EXISTS source_canonical_id text;
ALTER TABLE kb.mandate_clause ADD COLUMN IF NOT EXISTS source_scope_key text;
ALTER TABLE kb.mandate_clause ADD COLUMN IF NOT EXISTS scope_type text NOT NULL DEFAULT 'institution'
 CHECK(scope_type IN('institution','branch','program','fund','facility'));
ALTER TABLE kb.mandate_clause ADD COLUMN IF NOT EXISTS country_scope text;

-- Existing merged-away profiles are removed by publication before validation.
DO $foreign_key$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_constraint WHERE conrelid='gaia.provider'::regclass
               AND contype='f' AND confrelid='gaia.institution'::regclass) THEN
  ALTER TABLE gaia.provider ADD CONSTRAINT provider_institution_fk
   FOREIGN KEY(canonical_id) REFERENCES gaia.institution(canonical_id) NOT VALID;
 END IF;
END $foreign_key$;

ALTER TABLE gaia.provider_source_scope ENABLE ROW LEVEL SECURITY;
DO $policy$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_policies WHERE schemaname='gaia' AND tablename='provider_source_scope'
               AND policyname='scope_service') THEN
  CREATE POLICY scope_service ON gaia.provider_source_scope TO service_role USING(true) WITH CHECK(true);
 END IF;
END $policy$;
GRANT SELECT,INSERT,UPDATE,DELETE ON gaia.provider_source_scope TO service_role;
GRANT SELECT ON gaia.provider_alias,gaia.provider_relation,gaia.provider_id_map TO service_role;

CREATE OR REPLACE VIEW kb.mandate_clause_current AS
 SELECT * FROM kb.mandate_clause WHERE superseded_by IS NULL AND state<>'quarantined';
CREATE OR REPLACE VIEW kb.provider_mandate_json AS
 SELECT canonical_id,jsonb_object_agg(field,clauses) AS mandate FROM (
  SELECT canonical_id,field,jsonb_agg(jsonb_build_object(
   'value',coalesce(value_term,value_text),'min',value_min,'max',value_max,
   'polarity',polarity,'slot',slot,'state',state,'as_of',as_of,'captured_at',captured_at,
   'confidence',confidence,'source_kind',source_kind,'quote',evidence_quote,
   'source_scope_key',source_scope_key,'scope_type',scope_type,'country_scope',country_scope)) AS clauses
  FROM kb.mandate_clause_current GROUP BY canonical_id,field
 ) grouped GROUP BY canonical_id;

-- Preserve the existing analyst's provider-alias read scope after replacing
-- the old physical provider_alias table with a security-invoker view.
-- The view needs backing-table SELECT; RLS keeps Warm-only institutions out.
-- No shared master, Warm, source-identifier, priority or writer access is added.
DO $analyst_alias_access$
BEGIN
 IF NOT EXISTS(SELECT 1 FROM pg_roles WHERE rolname='gaia_analyst_ro') THEN
  RETURN;
 END IF;
 IF to_regclass('gaia.institution_alias') IS NULL
 OR to_regclass('gaia.provider_alias') IS NULL
 OR to_regclass('gaia.provider') IS NULL THEN
  RAISE EXCEPTION 'Shared registry and provider alias view are required for analyst compatibility';
 END IF;

 ALTER TABLE gaia.institution_alias ENABLE ROW LEVEL SECURITY;
 DROP POLICY IF EXISTS institution_alias_analyst_provider_select ON gaia.institution_alias;
 CREATE POLICY institution_alias_analyst_provider_select ON gaia.institution_alias
  FOR SELECT TO gaia_analyst_ro
  USING(EXISTS(
   SELECT 1 FROM gaia.provider p WHERE p.canonical_id=institution_alias.canonical_id
  ));
 GRANT SELECT ON gaia.institution_alias,gaia.provider_alias TO gaia_analyst_ro;
END $analyst_alias_access$;
