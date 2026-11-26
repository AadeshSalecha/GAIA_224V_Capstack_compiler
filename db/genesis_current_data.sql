-- Minimal production fact rewrite after the reviewed registry seed and
-- upgrade_shared_identity.sql. Run inside the coordinated migration transaction.
-- pg_temp.genesis_institution_redirect(source_key PRIMARY KEY, canonical_id)
-- is the reviewed redirect map, never a fuzzy name match.
SET LOCAL lock_timeout='10s';

CREATE TEMP TABLE genesis_fact_counts ON COMMIT DROP AS
 SELECT 'gaia.evidence'::text name,count(*) n FROM gaia.evidence UNION ALL
 SELECT 'gaia.dossier',count(*) FROM gaia.dossier UNION ALL
 SELECT 'gaia.deal_history',count(*) FROM gaia.deal_history UNION ALL
 SELECT 'kb.mandate_clause',count(*) FROM kb.mandate_clause UNION ALL
 SELECT 'kb.extraction_log',count(*) FROM kb.extraction_log;

DO $coverage$
BEGIN
 IF EXISTS(SELECT 1 FROM gaia.provider p
           LEFT JOIN pg_temp.genesis_institution_redirect r ON r.source_key=p.canonical_id
           LEFT JOIN gaia.institution i ON i.canonical_id=coalesce(r.canonical_id,p.canonical_id)
           WHERE i.canonical_id IS NULL) THEN
  RAISE EXCEPTION 'Reviewed institution map misses a provider';
 END IF;
END $coverage$;

-- Provenance is the original source institution ID; it is independent of the
-- canonical FK and does not itself create a country/branch restriction.
UPDATE kb.mandate_clause SET source_scope_key=canonical_id WHERE source_scope_key IS NULL;
UPDATE gaia.dossier SET source_canonical_id=canonical_id WHERE source_canonical_id IS NULL;
INSERT INTO gaia.provider_source_scope(source_scope_key,canonical_id,scope_type,country_scope,profile)
 SELECT p.canonical_id,coalesce(r.canonical_id,p.canonical_id),'institution',NULL,
  jsonb_build_object('name',p.name,'home_market',p.home_market,'mandate_text',p.mandate_text,
   'structure_raw',p.structure_raw,'target_geography_raw',p.target_geography_raw,
   'min_check_raw',p.min_check_raw,'max_check_raw',p.max_check_raw,'stage_raw',p.stage_raw)
 FROM gaia.provider p LEFT JOIN pg_temp.genesis_institution_redirect r ON r.source_key=p.canonical_id
 ON CONFLICT(source_scope_key) DO NOTHING;

-- The label score PK is (canonical_id,label_id), so merge its collisions first.
-- Keep the largest recorded score; retain the winning row's basis/run, using
-- web research only to break a score tie. This is probability evidence, no gate.
CREATE TEMP TABLE genesis_affected_provider_merges ON COMMIT DROP AS
 SELECT r.source_key,r.canonical_id FROM pg_temp.genesis_institution_redirect r
 JOIN gaia.provider p ON p.canonical_id=r.source_key WHERE r.source_key<>r.canonical_id;
CREATE TEMP TABLE genesis_label_score ON COMMIT DROP AS
 SELECT DISTINCT ON(target,label_id) target AS canonical_id,label_id,p,basis,run FROM (
  SELECT coalesce(r.canonical_id,s.canonical_id) target,s.*
  FROM gaia.label_score s LEFT JOIN pg_temp.genesis_institution_redirect r ON r.source_key=s.canonical_id
  WHERE coalesce(r.canonical_id,s.canonical_id) IN(SELECT canonical_id FROM genesis_affected_provider_merges)
 ) scored ORDER BY target,label_id,p DESC,(basis='web_research') DESC,canonical_id,run;
DELETE FROM gaia.label_score WHERE canonical_id IN(
 SELECT source_key FROM genesis_affected_provider_merges UNION
 SELECT canonical_id FROM genesis_affected_provider_merges);
INSERT INTO gaia.label_score(canonical_id,label_id,p,basis,run)
 SELECT canonical_id,label_id,p,basis,run FROM genesis_label_score;

UPDATE gaia.evidence e SET canonical_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE e.canonical_id=r.source_key AND e.canonical_id<>r.canonical_id;
UPDATE gaia.dossier d SET canonical_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE d.canonical_id=r.source_key AND d.canonical_id<>r.canonical_id;
UPDATE gaia.deal_history d SET investor_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE d.investor_id=r.source_key AND d.investor_id<>r.canonical_id;
UPDATE gaia.deal_history d SET counterparty_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE d.counterparty_id=r.source_key AND d.counterparty_id<>r.canonical_id;
UPDATE kb.mandate_clause m SET canonical_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE m.canonical_id=r.source_key AND m.canonical_id<>r.canonical_id;
UPDATE kb.extraction_log l SET canonical_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE l.canonical_id=r.source_key AND l.canonical_id<>r.canonical_id;
UPDATE gaia.provider_source_scope s SET canonical_id=r.canonical_id FROM pg_temp.genesis_institution_redirect r
 WHERE s.canonical_id=r.source_key AND s.canonical_id<>r.canonical_id;

-- Provider profile prose stays on its surviving profile; the source profile
-- JSON above retains every original mandate field without pooling constraints.
DELETE FROM gaia.provider p USING pg_temp.genesis_institution_redirect r
 WHERE p.canonical_id=r.source_key AND p.canonical_id<>r.canonical_id;

DO $assertions$
DECLARE expected record; actual bigint; fk_name text;
BEGIN
 FOR expected IN SELECT * FROM genesis_fact_counts LOOP
  EXECUTE format('SELECT count(*) FROM %s',expected.name) INTO actual;
  IF actual<>expected.n THEN RAISE EXCEPTION 'Genesis lost facts from %',expected.name;END IF;
 END LOOP;
 IF EXISTS(SELECT 1 FROM gaia.provider p JOIN pg_temp.genesis_institution_redirect r ON r.source_key=p.canonical_id
           WHERE p.canonical_id<>r.canonical_id) THEN
  RAISE EXCEPTION 'Genesis left a duplicate provider identity';
 END IF;
 FOR fk_name IN SELECT conname FROM pg_constraint WHERE conrelid='gaia.provider'::regclass
  AND contype='f' AND confrelid='gaia.institution'::regclass AND NOT convalidated LOOP
  EXECUTE format('ALTER TABLE gaia.provider VALIDATE CONSTRAINT %I',fk_name);
 END LOOP;
END $assertions$;
