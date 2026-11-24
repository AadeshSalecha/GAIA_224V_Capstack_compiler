-- Production access-only change; first back up the affected role memberships,
-- table/schema ACLs and policies outside Git. This is not a data migration.
-- Inspected against project mpraefffesshegofgfbr on 2026-11-24. This script
-- creates a NEW disabled-login reader; it deliberately refuses an existing role.
-- No password belongs here. The operator enables login and sets a random secret
-- separately through a private operator channel, then verifies live reads.
BEGIN;
SET LOCAL lock_timeout = '5s';
SET LOCAL statement_timeout = '30s';

DO $preconditions$
DECLARE
    base_tables constant text[] := ARRAY[
        'gaia.snapshot', 'gaia.label', 'gaia.provider',
        'gaia.provider_alias', 'gaia.label_score', 'gaia.deal_history',
        'kb.vocab_term', 'kb.vocab_ancestor', 'kb.mandate_clause'
    ];
    item text;
    current_view oid := to_regclass('kb.mandate_clause_current');
BEGIN
    IF current_database() <> 'postgres' THEN
        RAISE EXCEPTION 'Expected the GAIA Supabase postgres database.';
    END IF;
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'gaia_analyst_ro') THEN
        RAISE EXCEPTION 'Role gaia_analyst_ro already exists; inspect it before planning a separate change.';
    END IF;
    FOREACH item IN ARRAY base_tables LOOP
        IF NOT EXISTS (
            SELECT 1 FROM pg_class
            WHERE oid = to_regclass(item) AND relkind = 'r' AND relrowsecurity
        ) THEN
            RAISE EXCEPTION 'Required RLS-protected base relation is missing or changed: %', item;
        END IF;
    END LOOP;
    IF NOT EXISTS (
        SELECT 1 FROM pg_class
        WHERE oid = current_view AND relkind = 'v'
          AND 'security_invoker=true' = ANY(coalesce(reloptions, ARRAY[]::text[]))
    ) THEN
        RAISE EXCEPTION 'Expected kb.mandate_clause_current to remain a security_invoker view.';
    END IF;
    -- The inspected current view reads only mandate_clause. Do not silently
    -- extend this role if a future view gains another relation dependency.
    IF ARRAY(
        SELECT DISTINCT dependency.refobjid
        FROM pg_rewrite rewrite
        JOIN pg_depend dependency ON dependency.classid = 'pg_rewrite'::regclass
          AND dependency.objid = rewrite.oid
          AND dependency.refclassid = 'pg_class'::regclass
        WHERE rewrite.ev_class = current_view AND dependency.refobjid <> current_view
        ORDER BY dependency.refobjid
    ) <> ARRAY['kb.mandate_clause'::regclass::oid] THEN
        RAISE EXCEPTION 'Current mandate view dependencies changed; review reader access again.';
    END IF;
END;
$preconditions$;

CREATE ROLE gaia_analyst_ro NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB
    NOCREATEROLE NOREPLICATION NOINHERIT;
ALTER ROLE gaia_analyst_ro SET default_transaction_read_only = 'on';
ALTER ROLE gaia_analyst_ro SET statement_timeout = '20s';
ALTER ROLE gaia_analyst_ro SET lock_timeout = '3s';
ALTER ROLE gaia_analyst_ro SET search_path = pg_catalog, gaia, kb;

GRANT CONNECT ON DATABASE postgres TO gaia_analyst_ro;
GRANT USAGE ON SCHEMA gaia, kb TO gaia_analyst_ro;
-- Nine public-to-the-engine relations, exactly matching knowledge.QUERY_SPECS.
GRANT SELECT ON TABLE
    gaia.snapshot,
    gaia.label,
    gaia.provider,
    gaia.provider_alias,
    gaia.label_score,
    gaia.deal_history,
    kb.vocab_term,
    kb.vocab_ancestor,
    kb.mandate_clause_current
TO gaia_analyst_ro;
-- Required by the existing security_invoker view; no view alteration needed.
GRANT SELECT ON TABLE kb.mandate_clause TO gaia_analyst_ro;

-- Eight direct base facts plus the view's ninth base relation require policies.
-- Policies affect only the new role; existing anon/authenticated policies stay.
CREATE POLICY gaia_analyst_ro_select ON gaia.snapshot
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON gaia.label
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON gaia.provider
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON gaia.provider_alias
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON gaia.label_score
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON gaia.deal_history
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON kb.vocab_term
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON kb.vocab_ancestor
    FOR SELECT TO gaia_analyst_ro USING (true);
CREATE POLICY gaia_analyst_ro_select ON kb.mandate_clause
    FOR SELECT TO gaia_analyst_ro USING (true);

COMMIT;

-- Rollback instructions (operator writes/runs a separate private SQL file):
-- Stop the internal compute workload and disable this role's login first.
-- BEGIN;
-- DROP POLICY gaia_analyst_ro_select ON gaia.snapshot;
-- DROP POLICY gaia_analyst_ro_select ON gaia.label;
-- DROP POLICY gaia_analyst_ro_select ON gaia.provider;
-- DROP POLICY gaia_analyst_ro_select ON gaia.provider_alias;
-- DROP POLICY gaia_analyst_ro_select ON gaia.label_score;
-- DROP POLICY gaia_analyst_ro_select ON gaia.deal_history;
-- DROP POLICY gaia_analyst_ro_select ON kb.vocab_term;
-- DROP POLICY gaia_analyst_ro_select ON kb.vocab_ancestor;
-- DROP POLICY gaia_analyst_ro_select ON kb.mandate_clause;
-- REVOKE SELECT ON TABLE gaia.snapshot, gaia.label, gaia.provider,
--   gaia.provider_alias, gaia.label_score, gaia.deal_history,
--   kb.vocab_term, kb.vocab_ancestor, kb.mandate_clause_current,
--   kb.mandate_clause FROM gaia_analyst_ro;
-- REVOKE USAGE ON SCHEMA gaia, kb FROM gaia_analyst_ro;
-- REVOKE CONNECT ON DATABASE postgres FROM gaia_analyst_ro;
-- DROP ROLE gaia_analyst_ro;
-- COMMIT;
-- No CASCADE: unexpected dependencies require review, not automatic deletion.
