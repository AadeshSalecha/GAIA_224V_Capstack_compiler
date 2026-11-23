"""Seed kb.vocab_term, kb.vocab_ancestor and kb.confidence_rule. See docs/04_mandate_layer.md.

Sector terms mirror GAIA labels, so gaia.label must be loaded first (load_gaia.py does that
before calling seed()).
"""
from common import local

GEO_REGIONS = [  # (term, label, parent)
    ("geo:global", "Global", None),
    ("geo:emerging_markets", "Emerging markets", "geo:global"),
    ("geo:asia", "Asia", "geo:emerging_markets"),
    ("geo:africa", "Africa", "geo:emerging_markets"),
    ("geo:asean_plus_3", "ASEAN+3", "geo:asia"),
    ("geo:asean", "ASEAN", "geo:asean_plus_3"),
    ("geo:south_asia", "South Asia", "geo:asia"),
    ("geo:east_africa", "East Africa", "geo:africa"),
]
GEO_COUNTRIES = [  # (name, parent, extra ancestors)
    ("Indonesia", "geo:asean", []), ("Philippines", "geo:asean", []), ("Thailand", "geo:asean", []),
    ("Vietnam", "geo:asean", []), ("Cambodia", "geo:asean", []), ("Singapore", "geo:asean", []),
    ("Japan", "geo:asean_plus_3", []),
    ("Bangladesh", "geo:south_asia", []), ("Pakistan", "geo:south_asia", []), ("India", "geo:south_asia", []),
    ("Kenya", "geo:east_africa", []), ("Tanzania", "geo:east_africa", []),
    ("Uganda", "geo:east_africa", []), ("Rwanda", "geo:east_africa", []),
    # Other Asian countries, so deals there (DFI disclosures) count as geography evidence. Not Hyfin markets.
    ("Malaysia", "geo:asean", []), ("Myanmar", "geo:asean", []), ("Laos", "geo:asean", []),
    ("Timor-Leste", "geo:asean", []), ("China", "geo:asean_plus_3", []), ("South Korea", "geo:asean_plus_3", []),
    ("Hong Kong", "geo:asean_plus_3", []), ("Mongolia", "geo:asia", []),
    ("Sri Lanka", "geo:south_asia", []), ("Nepal", "geo:south_asia", []), ("Bhutan", "geo:south_asia", []),
    ("Maldives", "geo:south_asia", []), ("Afghanistan", "geo:south_asia", []),
]
# High-income: they sit under Asia but are not emerging markets.
NOT_EMERGING = {"geo:japan", "geo:singapore", "geo:south_korea", "geo:hong_kong"}

INSTRUMENTS = [
    ("instr:debt", "Debt", None, None),
    ("instr:senior_debt", "Senior debt", "instr:debt", None),
    ("instr:subordinated_debt", "Subordinated / mezzanine debt", "instr:debt", None),
    ("instr:equity", "Equity (direct)", None, None),
    ("instr:fund_equity", "Fund investment (LP commitment)", None, None),
    ("instr:guarantee", "Guarantee / credit enhancement", None, None),
    ("instr:grant_ta", "Grant / technical assistance", None, None),
    ("instr:insurance", "Insurance / reinsurance", None, None),
]

LOCAL_CCY = {"Indonesia": "idr", "Philippines": "php", "Thailand": "thb", "Vietnam": "vnd",
             "Bangladesh": "bdt", "Pakistan": "pkr", "Kenya": "kes", "Tanzania": "tzs",
             "Uganda": "ugx", "Rwanda": "rwf", "India": "inr", "Cambodia": "khr",
             "Singapore": "sgd", "Japan": "jpy"}

SECTOR_GROUP = {"power": "sector:power", "mobility": "sector:mobility",
                "adjacent": "sector:adjacent", "capability": "sector:asset_finance"}

CONFIDENCE_RULES = [
    ("stated_mandate", "high", "The provider's own published mandate or policy."),
    ("regulatory_rule", "high", "A regulator's rule binds the provider."),
    ("observed_deal", "high", "A disclosed deal shows the provider has done this."),
    ("interview", "medium", "One person's account at one point in time."),
    ("desk_research", "medium", "Web research with a cited URL; not confirmed by the provider."),
    ("pitchbook", "medium", "Marketing material shows capability, not live appetite."),
    ("gaia_field", "low", "Copied from a GAIA column with no fact date."),
    ("model_tag", "low", "A model probability; medium only when basis is web_research."),
    ("category_prior", "low", "A default for the category, not a fact about this provider."),
]


SECTOR_NAME = {
    "power_rooftop_residential": "Residential rooftop solar", "power_ci_solar": "Commercial and industrial solar",
    "power_shs_offgrid_paygo": "Solar home systems / pay-as-you-go", "power_minigrid": "Mini-grids",
    "power_btm_storage": "Behind-the-meter storage", "power_solar_irrigation_pue": "Solar irrigation / productive use",
    "power_energy_efficiency": "Energy efficiency", "power_utility_scale_re": "Utility-scale renewables",
    "mob_e2w": "Electric two-wheelers", "mob_e3w": "Electric three-wheelers", "mob_ebus": "Electric buses",
    "mob_ev_cars_fleets": "Electric cars and fleets", "mob_charging": "EV charging", "mob_battery_swap": "Battery swapping",
    "adj_clean_cooking": "Clean cooking", "adj_green_buildings": "Green buildings", "adj_agri": "Climate-smart agriculture",
    "cap_ice_moto_finance": "Motorcycle finance (any drivetrain)", "cap_consumer_durable_finance": "Consumer durable finance",
    "cap_msme_equipment_finance": "MSME equipment finance",
}


def geo_id(country):
    return "geo:" + country.lower().replace(" ", "_")


def seed(c):
    cur = c.cursor()
    terms = []      # (term_id, kind, label, parent, gaia_label, notes)
    extra = []      # (term_id, ancestor_id) beyond the parent chain
    for t, label, parent in GEO_REGIONS:
        terms.append((t, "geography", label, parent, None, None))
    for name, parent, _ in GEO_COUNTRIES:
        terms.append((geo_id(name), "geography", name, parent, None, None))
    for t, label, parent, notes in INSTRUMENTS:
        terms.append((t, "instrument", label, parent, None, notes))
    terms.append(("ccy:hard", "currency", "Hard currency", None, None, None))
    terms.append(("ccy:local", "currency", "Local currency", None, None, None))
    for code, label in (("usd", "US dollar"), ("eur", "Euro")):
        terms.append((f"ccy:{code}", "currency", label, "ccy:hard", None, None))
    for country, code in LOCAL_CCY.items():
        parent = "ccy:hard" if code == "jpy" else "ccy:local"
        terms.append((f"ccy:{code}", "currency", f"{country} local currency ({code.upper()})", parent, None,
                      "Hard currency, and local currency for Japan." if code == "jpy" else None))
    extra.append(("ccy:jpy", "ccy:local"))

    terms.append(("sector:climate_assets", "sector", "Climate assets", None, None, "Hyfin's whole scope."))
    for g, label in (("power", "Distributed and utility power"), ("mobility", "Electric mobility"),
                     ("asset_finance", "Asset finance capability"), ("adjacent", "Adjacent climate assets")):
        terms.append((f"sector:{g}", "sector", label, "sector:climate_assets", None, None))
    for label_id, group, desc in cur.execute(
            "select label_id, group_name, description from gaia.label where kind = 'sector'").fetchall():
        terms.append((f"sector:{label_id}", "sector", SECTOR_NAME.get(label_id, label_id), SECTOR_GROUP[group], label_id, desc))

    cur.executemany("insert into kb.vocab_term (term_id, kind, label, parent_id, gaia_label_id, notes) "
                    "values (%s,%s,%s,%s,%s,%s)", terms)

    # closure: every term is its own ancestor at depth 0, then walk parents
    parent = {t[0]: t[3] for t in terms}
    rows = set()
    def walk(t, start, depth):
        rows.add((start, t, depth))
        if parent.get(t):
            walk(parent[t], start, depth + 1)
    for t in parent:
        walk(t, t, 0)
    for t, anc in extra:
        base = {r[1]: r[2] for r in rows if r[0] == anc}
        for a, d in base.items():
            if not any(r[0] == t and r[1] == a for r in rows):
                rows.add((t, a, d + 1))
    rows = {r for r in rows if not (r[0] in NOT_EMERGING and r[1] == "geo:emerging_markets")}
    cur.executemany("insert into kb.vocab_ancestor (term_id, ancestor_id, depth) values (%s,%s,%s)", list(rows))
    cur.executemany("insert into kb.confidence_rule values (%s,%s,%s)", CONFIDENCE_RULES)
    return len(terms)


if __name__ == "__main__":
    with local() as c:
        print("vocab terms:", seed(c))
