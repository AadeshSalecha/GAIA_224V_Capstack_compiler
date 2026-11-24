"""Static privilege-scope checks; these never connect to production."""
from pathlib import Path
import re

from analyst.knowledge import QUERY_SPECS


SQL = re.sub(r'--[^\n]*', '', (Path(__file__).parents[1] / 'bootstrap_reader.sql').read_text())
BASE_TABLES = {spec.table for spec in QUERY_SPECS} - {'kb.mandate_clause_current'} | {'kb.mandate_clause'}


def test_reader_grants_match_engine_allowlist_without_writes_or_membership():
    grants = re.findall(r'GRANT\s+(.*?)\s+TO\s+(\w+)\s*;', SQL, re.I | re.S)
    assert len(grants) == 4 and all(role == 'gaia_analyst_ro' for _, role in grants)
    selected = set()
    for clause, _ in grants:
        if clause.upper().startswith('SELECT ON TABLE'):
            selected.update(re.findall(r'\b(?:gaia|kb)\.\w+', clause))
        else:
            assert re.fullmatch(r'CONNECT ON DATABASE postgres|USAGE ON SCHEMA gaia, kb', clause, re.I)
    assert selected == {spec.table for spec in QUERY_SPECS} | {'kb.mandate_clause'}
    assert not re.search(r'\b(?:INSERT|UPDATE|DELETE|TRUNCATE|REFERENCES|TRIGGER|EXECUTE|ALL)\s+ON\b|WITH\s+GRANT\s+OPTION|ALTER\s+DEFAULT\s+PRIVILEGES', SQL, re.I)


def test_select_policies_target_only_the_new_reader_and_exact_rls_bases():
    policies = re.findall(r'CREATE POLICY gaia_analyst_ro_select ON\s+([\w.]+)\s+FOR SELECT TO gaia_analyst_ro USING\s*\(true\)\s*;', SQL, re.I)
    assert len(policies) == len(BASE_TABLES) and set(policies) == BASE_TABLES
    assert len(re.findall(r'\bCREATE\s+POLICY\b', SQL, re.I)) == len(policies)
    assert not re.search(r'\b(?:ALTER|DROP)\s+(?:TABLE|VIEW|POLICY)|DISABLE\s+ROW\s+LEVEL\s+SECURITY|\bTO\s+(?:anon|authenticated|public)\b', SQL, re.I)


def test_role_starts_disabled_fails_on_existing_identity_and_has_no_committed_secret():
    assert re.search(r'CREATE ROLE gaia_analyst_ro NOLOGIN NOSUPERUSER NOBYPASSRLS NOCREATEDB\s+NOCREATEROLE NOREPLICATION NOINHERIT\s*;', SQL, re.I)
    assert re.search(r"IF EXISTS\s*\(SELECT 1 FROM pg_roles WHERE rolname = 'gaia_analyst_ro'\)\s*THEN\s+RAISE EXCEPTION", SQL, re.I)
    assert 'security_invoker=true' in SQL and 'relrowsecurity' in SQL
    assert re.search(r'\bBEGIN\s*;', SQL) and SQL.rstrip().endswith('COMMIT;')
    assert not re.search(r'\bPASSWORD\b|\bLOGIN\b|\bSECURITY\s+DEFINER\b|\bGRANT\s+gaia_analyst_ro\b', SQL, re.I)
