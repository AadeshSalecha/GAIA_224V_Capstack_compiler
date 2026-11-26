"""Identity curation and shared publisher guarantees. No production connections."""
import json
from pathlib import Path
import sys

import pytest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0,str(SCRIPTS))
import genesis
from common import norm
import publish_knowledge


def test_unicode_name_comparison_keeps_non_latin_identity():
    assert norm("กู้") != norm("กุ")
    assert norm("株式会社東京") == "株式会社東京"
    assert norm("Café & ＡＢＣ") == "cafe and abc"


def test_reviewed_curation_has_no_prose_or_source_notes():
    data = genesis.load()
    assert len(data["same_entity_merges"]) == 6
    for row in data["same_entity_merges"]:
        assert set(row) <= {"from_id","into_id","scope_type","country_scope"}
    for row in data["aliases"]:
        assert set(row) == {"canonical_id","alias","kind"}
        assert "assumed" not in row["alias"].casefold()
    text = json.dumps(data).casefold()
    assert "[person" not in text
    assert '"basis"' not in text and '"note"' not in text


def test_only_reviewed_identity_merges_are_transitive():
    assert genesis.canonical("old",{"old":"mid","mid":"new"}) == "new"
    with pytest.raises(ValueError,match="Cycle"):
        genesis.canonical("old",{"old":"mid","mid":"old"})
    data = genesis.load()
    # Typed ownership/fund/programme edges never enter the identity map.
    relation = next(r for r in data["relations"] if r["relation_type"] == "subsidiary_of")
    assert genesis.resolve_map({relation["subject_id"]:(relation["subject_id"],"self",None,None)},data)[relation["subject_id"]][0] == relation["subject_id"]


def test_publisher_has_explicit_knowledge_allowlist():
    tables = publish_knowledge.SHARED + publish_knowledge.BASE + publish_knowledge.FACTS
    assert len(tables) == len(set(tables))
    assert all(t.startswith(("gaia.","kb.")) for t in tables)
    assert "gaia.institution" not in publish_knowledge.FACTS
    assert "gaia.provider_alias" not in tables  # logical view, not duplicate storage


def test_publisher_refuses_same_database():
    with pytest.raises(ValueError,match="must differ"):
        publish_knowledge.publish("synthetic://same","synthetic://same")
