-- Durable institution identity shared by Warm and the Capstack compiler.
-- This module contains schema/API only. The reviewed genesis seed and the
-- one-time Warm reference rewrite run in the same deployment transaction.
-- Provider facts are a profile of this master, never the owner of its IDs.
CREATE SCHEMA IF NOT EXISTS gaia;

CREATE FUNCTION gaia.institution_name_norm(value text) RETURNS text
 LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $f$
 SELECT btrim(regexp_replace(
  regexp_replace(extensions.unaccent(lower(pg_catalog.normalize(replace(coalesce(value,''),'&',' and '),'NFKC'))),
   '[!"#$%''()*+,./:;<=>?@\[\]\\^_`{|}~‐‑‒–—―‘’‚‛“”„‟…·•−-]+',' ','g'),
  '[[:space:][:cntrl:]]+',' ','g'));
$f$;

COMMENT ON FUNCTION gaia.institution_name_norm(text) IS
 'Shared Unicode-preserving exact-match key. Punctuation is explicit so Thai vowel/tone marks and other non-Latin letters are retained. Not a fuzzy or entity-merging rule.';

-- The single shared stop-label dictionary. Callers use the
-- predicate rather than maintaining their own country or legal-suffix lists.

CREATE FUNCTION gaia.institution_nonidentifying_labels() RETURNS SETOF text
 LANGUAGE sql IMMUTABLE SECURITY INVOKER SET search_path='' AS $f$
 -- Frozen normalized keys: normalization runs once when this dictionary is
 -- edited, never hundreds of times for every inserted institution/alias.
 SELECT unnest(ARRAY[
  'afghanistan','africa','aland islands','albania','algeria','american samoa',
  'andorra','angola','anguilla','antarctica','antigua and barbuda','apac',
  'arab republic of egypt','argentina','argentine republic','armenia','aruba','asean',
  'asia','asia pacific','australia','austria','azerbaijan','bahamas',
  'bahrain','bangladesh','bank','barbados','belarus','belgium',
  'belize','benin','bermuda','bhutan','bolivarian republic of venezuela','bolivia',
  'bolivia plurinational state of','bonaire sint eustatius and saba','bosnia and herzegovina','botswana','bouvet island','brazil',
  'britain','british indian ocean territory','british virgin islands','brunei','brunei darussalam','bulgaria',
  'burkina faso','burma','burundi','cabo verde','cambodia','cameroon',
  'canada','cape verde','caribbean','cayman islands','central africa','central african republic',
  'central america','central europe','chad','chile','china','christmas island',
  'climate','cocos keeling islands','colombia','commonwealth of dominica','commonwealth of the bahamas','commonwealth of the northern mariana islands',
  'comoros','company','congo','congo the democratic republic of the','cook islands','corporation',
  'costa rica','cote d ivoire','croatia','cuba','curacao','cyprus',
  'czechia','czech republic','democratic people s republic of korea','democratic republic of congo','democratic republic of sao tome and principe','democratic republic of timor leste',
  'democratic socialist republic of sri lanka','denmark','djibouti','dominica','dominican republic','drc',
  'dr congo','east africa','east asia','eastern europe','eastern republic of uruguay','east timor',
  'ecuador','egypt','el salvador','emea','energy','equatorial guinea',
  'eritrea','estonia','eswatini','ethiopia','europe','facility',
  'falkland islands malvinas','family office','faroe islands','federal democratic republic of ethiopia','federal democratic republic of nepal','federal republic of germany',
  'federal republic of nigeria','federal republic of somalia','federated states of micronesia','federative republic of brazil','fiji','finance',
  'finland','france','freelance','french guiana','french polynesia','french republic',
  'french southern territories','fund','gabon','gabonese republic','gambia','georgia',
  'germany','ghana','gibraltar','global','grand duchy of luxembourg','great britain',
  'greece','greenland','grenada','guadeloupe','guam','guatemala',
  'guernsey','guinea','guinea bissau','guyana','haiti','hashemite kingdom of jordan',
  'heard island and mcdonald islands','hellenic republic','holy see vatican city state','honduras','hong kong','hong kong special administrative region of china',
  'hungary','iceland','inc','independent','independent state of papua new guinea','independent state of samoa',
  'india','indonesia','international','investor','iran','iran islamic republic of',
  'iraq','ireland','islamic republic of afghanistan','islamic republic of iran','islamic republic of mauritania','islamic republic of pakistan',
  'isle of man','israel','italian republic','italy','ivory coast','jamaica',
  'japan','jersey','jordan','kazakhstan','kenya','kingdom of bahrain',
  'kingdom of belgium','kingdom of bhutan','kingdom of cambodia','kingdom of denmark','kingdom of eswatini','kingdom of lesotho',
  'kingdom of morocco','kingdom of norway','kingdom of saudi arabia','kingdom of spain','kingdom of sweden','kingdom of thailand',
  'kingdom of the netherlands','kingdom of tonga','kiribati','korea democratic people s republic of','korea republic of','kosovo',
  'kuwait','kyrgyz republic','kyrgyzstan','lao people s democratic republic','laos','latam',
  'latin america','latvia','lebanese republic','lebanon','lesotho','liberia',
  'libya','liechtenstein','limited','lithuania','llc','llp',
  'ltd','luxembourg','macao','macao special administrative region of china','macau','macedonia',
  'madagascar','malawi','malaysia','maldives','mali','malta',
  'marshall islands','martinique','mauritania','mauritius','mayotte','mena',
  'mexico','micronesia federated states of','middle east','moldova','moldova republic of','monaco',
  'mongolia','montenegro','montserrat','morocco','mozambique','myanmar',
  'n a','na','namibia','nauru','nepal','netherlands',
  'new caledonia','new zealand','nicaragua','niger','nigeria','nil',
  'niue','no institution recorded','none','norfolk island','north africa','north america',
  'northern mariana islands','north korea','north macedonia','norway','not applicable','null',
  'oceania','oman','organisation','organization','other','pacific',
  'pakistan','palau','palestine','palestine state of','panama','papua new guinea',
  'paraguay','people s democratic republic of algeria','people s republic of bangladesh','people s republic of china','peru','philippines',
  'pitcairn','plurinational state of bolivia','poland','portugal','portuguese republic','principality of andorra',
  'principality of liechtenstein','principality of monaco','private family office','private investor','program','programme',
  'pte ltd','puerto rico','qatar','republic of albania','republic of angola','republic of armenia',
  'republic of austria','republic of azerbaijan','republic of belarus','republic of benin','republic of bosnia and herzegovina','republic of botswana',
  'republic of bulgaria','republic of burundi','republic of cabo verde','republic of cameroon','republic of chad','republic of chile',
  'republic of colombia','republic of congo','republic of costa rica','republic of cote d ivoire','republic of croatia','republic of cuba',
  'republic of cyprus','republic of djibouti','republic of ecuador','republic of el salvador','republic of equatorial guinea','republic of estonia',
  'republic of fiji','republic of finland','republic of ghana','republic of guatemala','republic of guinea','republic of guinea bissau',
  'republic of guyana','republic of haiti','republic of honduras','republic of iceland','republic of india','republic of indonesia',
  'republic of iraq','republic of kazakhstan','republic of kenya','republic of kiribati','republic of latvia','republic of liberia',
  'republic of lithuania','republic of madagascar','republic of malawi','republic of maldives','republic of mali','republic of malta',
  'republic of mauritius','republic of moldova','republic of mozambique','republic of myanmar','republic of namibia','republic of nauru',
  'republic of nicaragua','republic of north macedonia','republic of palau','republic of panama','republic of paraguay','republic of peru',
  'republic of poland','republic of san marino','republic of senegal','republic of serbia','republic of seychelles','republic of sierra leone',
  'republic of singapore','republic of slovenia','republic of south africa','republic of south sudan','republic of suriname','republic of tajikistan',
  'republic of the congo','republic of the gambia','republic of the marshall islands','republic of the niger','republic of the philippines','republic of the sudan',
  'republic of trinidad and tobago','republic of tunisia','republic of turkiye','republic of uganda','republic of uzbekistan','republic of vanuatu',
  'republic of yemen','republic of zambia','republic of zimbabwe','reunion','romania','russia',
  'russian federation','rwanda','rwandese republic','saint barthelemy','saint helena ascension and tristan da cunha','saint kitts and nevis',
  'saint lucia','saint martin french part','saint pierre and miquelon','saint vincent and the grenadines','samoa','san marino',
  'sao tome and principe','saudi arabia','self employed','senegal','serbia','seychelles',
  'sierra leone','singapore','sint maarten dutch part','slovakia','slovak republic','slovenia',
  'socialist republic of viet nam','solomon islands','somalia','south africa','south america','south asia',
  'south east asia','southeast asia','southern africa','south georgia and the south sandwich islands','south korea','south sudan',
  'spain','sri lanka','state of israel','state of kuwait','state of qatar','sub saharan africa',
  'sudan','sultanate of oman','suriname','svalbard and jan mayen','swaziland','sweden',
  'swiss confederation','switzerland','syria','syrian arab republic','taiwan','taiwan province of china',
  'tajikistan','tanzania','tanzania united republic of','thailand','the state of eritrea','the state of palestine',
  'timor leste','togo','togolese republic','tokelau','tonga','trinidad and tobago',
  'tunisia','turkey','turkiye','turkmenistan','turks and caicos islands','tuvalu',
  'u a e','uae','uganda','u k','uk','ukraine',
  'union of the comoros','united arab emirates','united kingdom','united kingdom of great britain and northern ireland','united mexican states','united republic of tanzania',
  'united states','united states minor outlying islands','united states of america','unknown','unknown institution','uruguay',
  'u s','us','u s a','usa','uzbekistan','vanuatu',
  'venezuela','venezuela bolivarian republic of','viet nam','vietnam','virgin islands british','virgin islands of the united states',
  'virgin islands u s','wallis and futuna','west africa','western europe','western sahara','yemen',
  'zambia','zimbabwe'
 ]::text[]);
$f$;

CREATE FUNCTION gaia.institution_alias_is_identifying(value text) RETURNS boolean
 LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $f$
 WITH normalized AS MATERIALIZED(SELECT gaia.institution_name_norm(value) n), stripped AS MATERIALIZED(
  SELECT n, btrim(regexp_replace(n,
   '([[:space:]]*(public|private|limited|ltd|incorporated|inc|corporation|corp|company|co|plc|llc|llp|lp|pte|pvt|gmbh|s a s|s a|sas|sa|bv|nv|ag))+$','','g')) base
  FROM normalized
 ) SELECT n<>'' AND n ~ '[[:alnum:]]' AND base<>'' AND NOT EXISTS(
  SELECT 1 FROM gaia.institution_nonidentifying_labels() generic(label)
  WHERE generic.label=n OR generic.label=base
 ) FROM stripped;
$f$;

CREATE FUNCTION gaia.normalize_institution_alias_context(value jsonb) RETURNS jsonb
 LANGUAGE plpgsql IMMUTABLE SECURITY INVOKER SET search_path='' AS $f$
DECLARE item record; result jsonb:='{}'; normalized text;
BEGIN
 IF value IS NULL OR jsonb_typeof(value)<>'object' THEN
  RAISE EXCEPTION 'Institution alias context must be a JSON object' USING ERRCODE='22023';
 END IF;
 FOR item IN SELECT entries.key,entries.item_value AS value FROM jsonb_each($1) AS entries(key,item_value) LOOP
  IF item.key NOT IN('country','parent_id','entity_type','domain','source_system')
    OR jsonb_typeof(item.value)<>'string' THEN
   RAISE EXCEPTION 'Unsupported institution alias context key or value: %',item.key USING ERRCODE='22023';
  END IF;
  normalized:=btrim(item.value#>>'{}');
  IF normalized='' OR octet_length(normalized)>256 THEN
   RAISE EXCEPTION 'Institution alias context values must be nonempty, bounded identity hints' USING ERRCODE='22023';
  END IF;
  IF item.key='country' THEN normalized:=upper(normalized);
  ELSIF item.key IN('domain','source_system','entity_type') THEN normalized:=lower(normalized);END IF;
  IF item.key='entity_type' AND normalized NOT IN('org','program','fund','facility') THEN
   RAISE EXCEPTION 'Unsupported institution entity type in alias context' USING ERRCODE='22023';
  END IF;
  result:=result||jsonb_build_object(item.key,normalized);
 END LOOP;
 IF octet_length(result::text)>1000 THEN
  RAISE EXCEPTION 'Institution alias context is too large' USING ERRCODE='22023';
 END IF;
 RETURN result;
END $f$;

CREATE TABLE gaia.institution (
 canonical_id text PRIMARY KEY CHECK(canonical_id=btrim(canonical_id) AND canonical_id<>'' AND octet_length(canonical_id)<=256),
 canonical_name text NOT NULL CHECK(btrim(canonical_name)<>''),
 entity_type text NOT NULL DEFAULT 'org' CHECK(entity_type IN('org','program','fund','facility')),
 country text NOT NULL DEFAULT '',
 created_at timestamptz NOT NULL DEFAULT now()
);
COMMENT ON COLUMN gaia.institution.country IS 'Display/source geography hint; not a verified legal jurisdiction.';

CREATE TABLE gaia.institution_alias (
 canonical_id text NOT NULL REFERENCES gaia.institution(canonical_id),
 alias text NOT NULL CHECK(btrim(alias)<>'' AND octet_length(alias)<=1000),
 alias_norm text NOT NULL CHECK(alias_norm<>'' AND octet_length(alias_norm)<=1000),
 kind text NOT NULL DEFAULT 'alias' CHECK(btrim(kind)<>'' AND octet_length(kind)<=64),
 context jsonb NOT NULL DEFAULT '{}' CHECK(context=gaia.normalize_institution_alias_context(context)),
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(canonical_id,alias_norm,context),
 CHECK(gaia.institution_alias_is_identifying(alias))
);
CREATE INDEX institution_alias_lookup ON gaia.institution_alias(alias_norm);
COMMENT ON TABLE gaia.institution_alias IS 'Shared identity spellings only. Multiple targets are valid; ambiguity never selects the first row. Scope contains public identity hints, never Warm notes or people.';

CREATE TABLE gaia.institution_source_identifier (
 source_system text NOT NULL CHECK(source_system=btrim(source_system) AND source_system<>''),
 source_id text NOT NULL CHECK(source_id=btrim(source_id) AND source_id<>''),
 canonical_id text NOT NULL REFERENCES gaia.institution(canonical_id),
 PRIMARY KEY(source_system,source_id)
);
CREATE INDEX institution_source_identifier_target ON gaia.institution_source_identifier(canonical_id);
CREATE INDEX institution_source_identifier_lookup ON gaia.institution_source_identifier(source_id);
COMMENT ON TABLE gaia.institution_source_identifier IS 'Bridge for external identifiers in active input sources, including current compiler merges. Not a ledger of retired Warm keys or reversible identity history.';

CREATE TABLE gaia.institution_relation (
 subject_id text NOT NULL REFERENCES gaia.institution(canonical_id),
 relation_type text NOT NULL CHECK(relation_type IN('managed_by','program_of','fund_of','branch_of','subsidiary_of','owned_by','sponsored_by','operated_by','implemented_by','funded_by','partner_of','related_to','successor_of')),
 object_id text NOT NULL REFERENCES gaia.institution(canonical_id),
 PRIMARY KEY(subject_id,relation_type,object_id),
 CHECK(subject_id<>object_id)
);
CREATE INDEX institution_relation_object ON gaia.institution_relation(object_id);
COMMENT ON TABLE gaia.institution_relation IS 'Typed entity relationships preserve programs, funds, facilities and branches as distinct institutions. These edges never imply an identity merge.';

CREATE TABLE gaia.institution_priority_membership (
 list_key text NOT NULL CHECK(list_key=btrim(list_key) AND list_key<>''),
 canonical_id text NOT NULL REFERENCES gaia.institution(canonical_id),
 rank integer CHECK(rank>0),
 PRIMARY KEY(list_key,canonical_id)
);
CREATE UNIQUE INDEX institution_priority_rank ON gaia.institution_priority_membership(list_key,rank) WHERE rank IS NOT NULL;
CREATE INDEX institution_priority_target ON gaia.institution_priority_membership(canonical_id);

CREATE FUNCTION gaia.normalize_institution_alias() RETURNS trigger
 LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $f$
BEGIN
 NEW.alias:=btrim(NEW.alias);
 NEW.alias_norm:=gaia.institution_name_norm(NEW.alias);
 NEW.context:=gaia.normalize_institution_alias_context(NEW.context);
 RETURN NEW;
END $f$;
CREATE TRIGGER institution_alias_normalize BEFORE INSERT OR UPDATE OF alias,alias_norm,context
 ON gaia.institution_alias FOR EACH ROW EXECUTE FUNCTION gaia.normalize_institution_alias();

CREATE FUNCTION gaia.register_institution_canonical_alias() RETURNS trigger
 LANGUAGE plpgsql SECURITY INVOKER SET search_path='' AS $f$
BEGIN
 IF TG_OP='UPDATE' AND NEW.canonical_id IS DISTINCT FROM OLD.canonical_id THEN
  RAISE EXCEPTION 'Institution canonical IDs are permanent' USING ERRCODE='22023';
 END IF;
 IF gaia.institution_alias_is_identifying(NEW.canonical_name) THEN
  INSERT INTO gaia.institution_alias(canonical_id,alias,kind)
   VALUES(NEW.canonical_id,NEW.canonical_name,'canonical') ON CONFLICT DO NOTHING;
 END IF;
 RETURN NEW;
END $f$;
CREATE TRIGGER institution_canonical_alias AFTER INSERT OR UPDATE OF canonical_id,canonical_name
 ON gaia.institution FOR EACH ROW EXECUTE FUNCTION gaia.register_institution_canonical_alias();

CREATE FUNCTION gaia.resolve_institution_identifier(value text,source_system text DEFAULT NULL) RETURNS text
 LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $f$
 SELECT coalesce(
  (SELECT i.canonical_id FROM gaia.institution i WHERE i.canonical_id=btrim(value)),
  (SELECT CASE WHEN count(DISTINCT x.canonical_id)=1 THEN min(x.canonical_id) END
   FROM gaia.institution_source_identifier x WHERE x.source_id=btrim(value)
    AND ($2 IS NULL OR x.source_system=$2))
 );
$f$;

CREATE FUNCTION gaia.resolve_institution_alias(alias_text text,context jsonb DEFAULT '{}') RETURNS text
 LANGUAGE sql STABLE SECURITY INVOKER SET search_path='' AS $f$
 WITH query AS MATERIALIZED(
  SELECT gaia.institution_name_norm(alias_text) n,gaia.normalize_institution_alias_context(context) scope
 ), matches AS (
  SELECT DISTINCT a.canonical_id FROM gaia.institution_alias a CROSS JOIN query q
  WHERE a.alias_norm=q.n AND gaia.institution_alias_is_identifying(alias_text) AND a.context <@ q.scope
 ) SELECT CASE WHEN count(*)=1 THEN min(canonical_id) END FROM matches;
$f$;
COMMENT ON FUNCTION gaia.resolve_institution_alias(text,jsonb) IS 'Exact shared alias resolution. All keys on a scoped alias must be supplied and match. Zero or multiple distinct institution IDs return NULL.';

CREATE VIEW gaia.shared_institution_aliases WITH(security_invoker=true) AS
 SELECT a.canonical_id,i.canonical_name,i.entity_type,i.country,a.alias,a.alias_norm,a.kind,a.context
 FROM gaia.institution_alias a JOIN gaia.institution i USING(canonical_id);

CREATE FUNCTION gaia.ensure_institution(name text,preferred_id text DEFAULT NULL) RETURNS text
 LANGUAGE plpgsql VOLATILE SECURITY INVOKER SET search_path='' AS $f$
DECLARE normalized text:=gaia.institution_name_norm(name); known_id text; matched text[]; result text;
BEGIN
 IF normalized='' THEN RETURN NULL;END IF;
 IF nullif(btrim(preferred_id),'') IS NOT NULL THEN
  known_id:=gaia.resolve_institution_identifier(preferred_id);
  IF known_id IS NULL THEN
   RAISE EXCEPTION 'Preferred institution identifier is not registered: %',preferred_id USING ERRCODE='22023';
  END IF;
 END IF;
 IF NOT gaia.institution_alias_is_identifying(name) THEN
  IF known_id IS NOT NULL THEN RETURN known_id;END IF;
  RAISE EXCEPTION 'A generic label cannot register an institution: %',name USING ERRCODE='22023';
 END IF;
 -- One transaction-wide writer lock gives multirow imports a common order.
 -- Per-spelling transaction locks deadlock when concurrent imports encounter
 -- the same institutions in opposite orders, including already known names.
 -- Reviewed seed/publisher operations have their own deployment transaction.
 PERFORM pg_catalog.pg_advisory_xact_lock(pg_catalog.hashtextextended('gaia.institution.writer',0));
 SELECT array_agg(DISTINCT a.canonical_id ORDER BY a.canonical_id) INTO matched
  FROM gaia.institution_alias a WHERE a.alias_norm=normalized;
 IF known_id IS NOT NULL THEN
  IF matched IS NOT NULL AND NOT known_id=ANY(matched) THEN
   RAISE EXCEPTION 'Institution name conflicts with its preferred identifier' USING ERRCODE='22023';
  END IF;
  -- An explicit source ID may disambiguate, but must not promote an existing
  -- scoped spelling into a global alias.
  IF matched IS NULL THEN
   INSERT INTO gaia.institution_alias(canonical_id,alias) VALUES(known_id,name) ON CONFLICT DO NOTHING;
  END IF;
  RETURN known_id;
 END IF;
 result:=gaia.resolve_institution_alias(name);
 IF result IS NOT NULL THEN RETURN result;END IF;
 IF matched IS NOT NULL THEN
  RAISE EXCEPTION 'Institution name is ambiguous or requires alias context: %',name USING ERRCODE='22023';
 END IF;
 result:='ORG-'||pg_catalog.gen_random_uuid()::text;
 INSERT INTO gaia.institution(canonical_id,canonical_name) VALUES(result,btrim(name));
 RETURN result;
END $f$;

-- Warm-only company spellings are not automatically public. Existing private
-- RPC definers can use the shared API with their own authentication checks;
-- compiler/service writers receive no ownership or TRUNCATE privileges.
ALTER TABLE gaia.institution ENABLE ROW LEVEL SECURITY;
ALTER TABLE gaia.institution_alias ENABLE ROW LEVEL SECURITY;
ALTER TABLE gaia.institution_source_identifier ENABLE ROW LEVEL SECURITY;
ALTER TABLE gaia.institution_relation ENABLE ROW LEVEL SECURITY;
ALTER TABLE gaia.institution_priority_membership ENABLE ROW LEVEL SECURITY;
CREATE POLICY institution_service ON gaia.institution TO service_role USING(true) WITH CHECK(true);
CREATE POLICY institution_alias_service ON gaia.institution_alias TO service_role USING(true) WITH CHECK(true);
CREATE POLICY institution_source_service ON gaia.institution_source_identifier TO service_role USING(true) WITH CHECK(true);
CREATE POLICY institution_relation_service ON gaia.institution_relation TO service_role USING(true) WITH CHECK(true);
CREATE POLICY institution_priority_service ON gaia.institution_priority_membership TO service_role USING(true) WITH CHECK(true);
REVOKE ALL ON gaia.institution,gaia.institution_alias,gaia.institution_source_identifier,
 gaia.institution_relation,gaia.institution_priority_membership,gaia.shared_institution_aliases FROM PUBLIC,anon,authenticated;
GRANT USAGE ON SCHEMA gaia TO service_role;
GRANT USAGE ON SCHEMA extensions TO service_role;
GRANT EXECUTE ON FUNCTION extensions.unaccent(text) TO service_role;
GRANT SELECT,INSERT,UPDATE ON gaia.institution TO service_role;
GRANT SELECT,INSERT,UPDATE,DELETE ON gaia.institution_alias,gaia.institution_source_identifier,
 gaia.institution_relation,gaia.institution_priority_membership TO service_role;
GRANT SELECT ON gaia.shared_institution_aliases TO service_role;
REVOKE ALL ON FUNCTION gaia.institution_name_norm(text),gaia.institution_nonidentifying_labels(),
 gaia.institution_alias_is_identifying(text),gaia.normalize_institution_alias_context(jsonb),
 gaia.normalize_institution_alias(),gaia.register_institution_canonical_alias(),
 gaia.resolve_institution_identifier(text,text),gaia.resolve_institution_alias(text,jsonb),
 gaia.ensure_institution(text,text) FROM PUBLIC,anon,authenticated;
GRANT EXECUTE ON FUNCTION gaia.institution_name_norm(text),gaia.institution_nonidentifying_labels(),
 gaia.institution_alias_is_identifying(text),gaia.normalize_institution_alias_context(jsonb),
 gaia.normalize_institution_alias(),gaia.register_institution_canonical_alias(),
 gaia.resolve_institution_identifier(text,text),gaia.resolve_institution_alias(text,jsonb),
 gaia.ensure_institution(text,text) TO service_role;
