"""Solver semantics, with a tiny in-memory vocabulary (no database needed). Run: .venv/bin/python -m pytest tests"""
from capstack import verdict


class V:
    """Minimal stand-in for capstack.db.Vocab."""
    parent = {"geo:global": None, "geo:asia": "geo:global", "geo:asean_plus_3": "geo:asia", "geo:vietnam": "geo:asean_plus_3",
              "geo:pakistan": "geo:asia", "instr:debt": None, "instr:senior_debt": "instr:debt", "instr:equity": None,
              "instr:guarantee": None, "sector:climate_assets": None, "sector:mob_e2w": "sector:climate_assets"}
    def __init__(self):
        self.anc, self.desc = {}, {t: set() for t in self.parent}
        for t in self.parent:
            d, a, self.anc[t] = 0, t, {}
            while a:
                self.anc[t][a] = d; self.desc[a].add(t); a = self.parent[a]; d += 1
    def covers(self, c, d): return self.anc.get(d, {}).get(c)
    def related(self, a, b): return a in self.anc.get(b, {}) or b in self.anc.get(a, {})
    def name(self, t): return t


def clause(field, polarity="allows", term=None, lo=None, hi=None, state="observed", validated=False, conf="medium", slot=None, text=None):
    return {"clause_id": 1, "field": field, "polarity": polarity, "value_term": term, "value_min": lo, "value_max": hi,
            "value_text": text, "slot": slot, "state": state, "as_of": None, "confidence": conf, "source_kind": "interview",
            "evidence_quote": "q", "evidence_url": None, "validated_at": "2026-11-12" if validated else None}


def facts(country="geo:vietnam", slot="instr:guarantee", ticket=10e6):
    f = [{"slot": None, "field": "geography", "value_term": country, "value_min": None, "value_max": None},
         {"slot": slot, "field": "instrument", "value_term": slot, "value_min": None, "value_max": None}]
    if ticket:
        f.append({"slot": slot, "field": "ticket_usd", "value_term": None, "value_min": ticket, "value_max": ticket})
    return f


v = V()
ONLY_ASEAN3 = clause("geography", "only", "geo:asean_plus_3")


def test_no_clauses_is_eligible_with_assumptions():
    r = verdict.decide([], facts(), "instr:guarantee", v)
    assert r["verdict"] == "eligible" and r["n_assumptions"] == 3


def test_branch_and_programme_mandates_do_not_become_global_restrictions():
    c = clause("instrument","excludes","instr:guarantee",validated=True)
    c.update(scope_type="branch",country_scope="geo:vietnam",source_scope_key="source-branch")
    assert verdict.decide([c],facts("geo:pakistan"),"instr:guarantee",v)["verdict"] == "eligible"
    assert verdict.decide([c],facts("geo:vietnam"),"instr:guarantee",v)["verdict"] == "ineligible"
    c["scope_type"] = "program"
    assert verdict.decide([c],facts("geo:vietnam"),"instr:guarantee",v)["verdict"] == "eligible"


def test_same_entity_source_id_does_not_narrow_mandate_scope():
    c = clause("geography","only","geo:asean_plus_3",validated=True)
    c.update(scope_type="institution",source_scope_key="old-duplicate-id",country_scope=None)
    assert verdict.decide([c],facts("geo:pakistan"),"instr:guarantee",v)["verdict"] == "ineligible"


def test_only_clause_covers_descendant():
    r = verdict.decide([ONLY_ASEAN3], facts("geo:vietnam"), "instr:guarantee", v)
    assert r["verdict"] == "eligible" and r["fields"]["geography"]["status"] == "supported"


def test_unvalidated_restriction_is_inconclusive_not_ineligible():
    r = verdict.decide([ONLY_ASEAN3], facts("geo:pakistan"), "instr:guarantee", v)
    assert r["verdict"] == "inconclusive" and r["pivotal"][0]["field"] == "geography"


def test_validated_restriction_is_ineligible():
    r = verdict.decide([clause("geography", "only", "geo:asean_plus_3", validated=True)], facts("geo:pakistan"), "instr:guarantee", v)
    assert r["verdict"] == "ineligible" and "geo:asean_plus_3" in r["pivotal"][0]["text"]


def test_trust_unvalidated_flag():
    r = verdict.decide([ONLY_ASEAN3], facts("geo:pakistan"), "instr:guarantee", v, {"trust_unvalidated": True})
    assert r["verdict"] == "ineligible"


def test_unresolved_deal_field_never_conflicts():
    f = [x for x in facts() if x["field"] != "geography"]
    r = verdict.decide([clause("geography", "only", "geo:asean_plus_3", validated=True)], f, "instr:guarantee", v)
    assert r["verdict"] == "eligible" and any(a["kind"] == "deal_unresolved" for a in r["assumptions"])


def test_ticket_only_range_and_pivot():
    c = clause("ticket_usd", "only", lo=20e6, hi=50e6, validated=True)
    assert verdict.decide([c], facts(ticket=10e6), "instr:guarantee", v)["verdict"] == "ineligible"
    assert verdict.decide([c], facts(ticket=30e6), "instr:guarantee", v)["verdict"] == "eligible"


def test_allows_range_outside_is_only_an_assumption():
    r = verdict.decide([clause("ticket_usd", "allows", lo=20e6, hi=50e6)], facts(ticket=10e6), "instr:guarantee", v)
    assert r["verdict"] == "eligible" and r["fields"]["ticket_usd"]["status"] == "missing"


def test_excludes_instrument_and_slot_scoping():
    ex = clause("instrument", "excludes", "instr:equity", validated=True)
    assert verdict.decide([ex], facts(slot="instr:equity"), "instr:equity", v)["verdict"] == "ineligible"
    assert verdict.decide([ex], facts(slot="instr:guarantee"), "instr:guarantee", v)["verdict"] == "eligible"
    # a ticket limit recorded for equity does not apply to the guarantee slot
    t = clause("ticket_usd", "only", lo=20e6, hi=50e6, validated=True, slot="instr:equity")
    assert verdict.decide([t], facts(ticket=10e6), "instr:guarantee", v)["verdict"] == "eligible"


def test_imputed_counts_as_assumption_and_ranks_below_observed():
    imp = verdict.decide([clause("instrument", term="instr:guarantee", state="imputed")], facts(), "instr:guarantee", v)
    obs = verdict.decide([clause("instrument", term="instr:guarantee")], facts(), "instr:guarantee", v)
    assert imp["fields"]["instrument"]["status"] == "imputed" and obs["fields"]["instrument"]["status"] == "supported"
    imp["canonical_id"], obs["canonical_id"] = "a", "b"
    assert verdict.rank_key(obs) < verdict.rank_key(imp)


def test_no_missing_policy_ablation():
    r = verdict.decide([], facts(), "instr:guarantee", v, {"no_missing_policy": True})
    assert r["verdict"] == "ineligible"


def test_ranking_weights_can_be_overridden():
    # A knows the geography but not the ticket; B knows the ticket but not the geography.
    f = facts()
    a = verdict.decide([clause("geography", term="geo:vietnam"), clause("instrument", term="instr:guarantee")], f, "instr:guarantee", V())
    b = verdict.decide([clause("ticket_usd", lo=1e6, hi=50e6), clause("instrument", term="instr:guarantee")], f, "instr:guarantee", V())
    assert a["assumption_weight"] < b["assumption_weight"]          # default: geography matters more than ticket
    cfg = {"weights": {"geography": 0.5, "ticket_usd": 3}}
    a2 = verdict.decide([clause("geography", term="geo:vietnam"), clause("instrument", term="instr:guarantee")], f, "instr:guarantee", V(), cfg)
    b2 = verdict.decide([clause("ticket_usd", lo=1e6, hi=50e6), clause("instrument", term="instr:guarantee")], f, "instr:guarantee", V(), cfg)
    assert b2["assumption_weight"] < a2["assumption_weight"]
    import pytest
    with pytest.raises(ValueError):
        verdict.field_weights({"weights": {"tenor": 1}})


def test_deal_count_bonus_breaks_ties():
    w = verdict.field_weights({"weights": {"deal_count": 0.2}})
    assert verdict.rank_burden(1.0, 7, w) < verdict.rank_burden(1.0, 1, w) < verdict.rank_burden(1.0, 0, w) == 1.0
    assert abs(verdict.rank_burden(1.0, 7, verdict.field_weights()) - (1.0 - verdict.DEAL_COUNT_W * 3)) < 1e-6
