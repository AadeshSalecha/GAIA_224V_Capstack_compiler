"""Build kb.mandate_clause from the non-LLM sources. See docs/04_mandate_layer.md.

Order (most trusted first; later steps never overwrite earlier ones, they add rows):
  2. regulatory map        -> sector `allows`, source_kind regulatory_rule
  3. deal history          -> instrument / geography / ticket `allows`, source_kind observed_deal
  4. GAIA fields and tags  -> geography / sector / instrument / ticket `allows`, gaia_field or model_tag
  6. category priors       -> `imputed`, only for fields a provider still has no clause for
Steps 1 (interviews) and 5 (LLM extraction) are separate scripts that add rows with their own
extractor value; this script deletes and rebuilds only rows with extractor = 'import'.

Everything here is `allows` (or imputed). Nothing in this script can eliminate a provider.
"""
import os, re, sys, statistics
import pandas as pd
from common import ROOT, local, snapshot_dir, clean

SNAP = snapshot_dir(sys.argv[1] if len(sys.argv) > 1 else None)

INSTRUMENT_PRIOR = {   # typical instruments by category; imputed, low confidence
    "Commercial Bank (Private Domestic)": ["instr:senior_debt"],
    "Commercial Bank (International)": ["instr:senior_debt"],
    "State-Owned / Policy Bank": ["instr:senior_debt"],
    "Rural / Community Bank": ["instr:senior_debt"],
    "Microfinance Institution (MFI)": ["instr:senior_debt"],
    "Non-Bank Financial Institution (NBFI)": ["instr:senior_debt"],
    "Apex / Wholesale Fund": ["instr:senior_debt"],
    "Asset Manager / Fund": ["instr:equity", "instr:debt"],
    "Insurance Company": ["instr:senior_debt"],
    "Pension Fund": ["instr:senior_debt", "instr:fund_equity"],
    "Sovereign Wealth Fund": ["instr:equity", "instr:fund_equity"],
    "Multilateral Development Bank (MDB)": ["instr:senior_debt", "instr:subordinated_debt", "instr:equity",
                                            "instr:guarantee", "instr:grant_ta"],
    "Bilateral Development Finance Institution": ["instr:senior_debt", "instr:subordinated_debt", "instr:equity",
                                                  "instr:fund_equity", "instr:guarantee"],
    "Credit Guarantor (non-DFI)": ["instr:guarantee"],
    "Strategic Corporate / Captive Finance": ["instr:equity"],
    "Foundation / Philanthropy": ["instr:grant_ta"],
    "Family Office": ["instr:equity"],
}
GEO_PRIOR = {
    "Multilateral Development Bank (MDB)": ["geo:emerging_markets"],
    "Bilateral Development Finance Institution": ["geo:emerging_markets"],
}
LCY = {"lcy_native": ["ccy:local"], "lcy_capable": ["ccy:local"], "mixed": ["ccy:local", "ccy:hard"]}

GEO_WORDS = [  # (regex on free text, term)
    (r"\bglobal\b|worldwide", "geo:global"), (r"emerging market", "geo:emerging_markets"),
    (r"\basean\b|south.?east asia", "geo:asean"), (r"south asia", "geo:south_asia"),
    (r"east africa", "geo:east_africa"), (r"\bafrica\b|sub.saharan", "geo:africa"),
    (r"\basia\b|asia.pacific|\bapac\b", "geo:asia"),
]

def instruments_from_structure(s):
    t = (s or "").lower()
    out = set()
    if re.search(r"guarant", t): out.add("instr:guarantee")
    if re.search(r"grant", t): out.add("instr:grant_ta")
    if re.search(r"mezz|subordinat|venture debt|revenue.based", t): out.add("instr:subordinated_debt")
    if re.search(r"equity|\bvc\b|venture capital", t): out.add("instr:equity")
    if re.search(r"project finance|debt.{0,3}project|bond|asset.based|on.lending|policy.driven lending|policy finance", t):
        out.add("instr:senior_debt")
    elif re.search(r"\bdebt\b|\bloan", t) and "instr:subordinated_debt" not in out:
        out.add("instr:debt")
    return out

def parse_usd(v):
    v = clean(v)
    if not v: return None
    m = re.fullmatch(r"(?:USD\s*|\$)?([\d,]+(?:\.\d+)?)(?:\s*USD)?", v, re.I)
    if not m: return None
    x = float(m.group(1).replace(",", ""))
    return x if x >= 1000 else None   # a bare small number has no reliable unit


def main():
    with local() as c:
        cur = c.cursor()
        cur.execute("delete from kb.mandate_clause where extractor = 'import'")
        cur.execute("delete from kb.source_document where kind = 'regulatory_rule'")
        cur.execute("truncate kb.category_prior restart identity")
        taken_at = cur.execute("select taken_at from gaia.snapshot order by snapshot_id desc limit 1").fetchone()[0]
        geo = {lab.lower(): t for t, lab in cur.execute("select term_id, label from kb.vocab_term where kind = 'geography'")}
        prov = pd.DataFrame(cur.execute("""select canonical_id, name, category, home_market, is_global, is_capital_provider,
            structure_raw, target_geography_raw, min_check_raw, max_check_raw, cefr_market_relevance
            from gaia.provider""").fetchall(),
            columns=["cid", "name", "category", "home", "is_global", "is_cp", "structure", "target_geo", "minc", "maxc", "rel"])
        prov = prov.astype(object).where(pd.notna(prov), None)
        prov = prov[prov.is_cp.astype(bool)]
        rows = []   # dicts
        def add(cid, field, value_term=None, vmin=None, vmax=None, vtext=None, slot=None, polarity="allows",
                state="observed", as_of=None, confidence="low", kind="gaia_field", doc=None, quote=None, url=None,
                source_scope_key=None,scope_type="institution",country_scope=None):
            rows.append((cid, field, polarity, value_term, vmin, vmax, vtext, slot, state, as_of, taken_at,
                         confidence, kind, doc, quote, url, "import",source_scope_key or cid,scope_type,country_scope))

        # --- category priors table -------------------------------------------------
        cp = pd.read_csv(os.path.join(SNAP, "extra", "category_priors.csv"), dtype=str, keep_default_na=False)
        license_of = dict(zip(cp.category, cp.license_class))
        priors = []
        for r in cp.itertuples():
            for t in LCY.get(r.lcy_capability_prior, []):
                priors.append((r.category, "currency", "allows", t, None, None,
                               f"Category default for currency ({r.lcy_capability_prior.replace('_', ' ')}). {r.rationale}"))
        for cat, terms in INSTRUMENT_PRIOR.items():
            for t in terms:
                priors.append((cat, "instrument", "allows", t, None, None,
                               "Typical instrument for this category; a default set by this project, not a fact about any one provider."))
        for cat, terms in GEO_PRIOR.items():
            for t in terms:
                priors.append((cat, "geography", "allows", t, None, None,
                               "Development finance institutions invest across emerging markets by mandate; a default, not a stated limit."))
        cur.executemany("insert into kb.category_prior (category, field, polarity, value_term, value_min, value_max, rationale) "
                        "values (%s,%s,%s,%s,%s,%s,%s)", priors)

        # --- 2. regulatory map -----------------------------------------------------
        rm = pd.read_csv(os.path.join(SNAP, "extra", "regulatory_mandate_map.csv"), dtype=str, keep_default_na=False)
        n_reg = 0
        for r in rm[rm.mandate_strength.isin(["binding", "comply_or_explain"])].itertuples():
            doc = cur.execute("""insert into kb.source_document (kind, title, ref, doc_date, captured_at, notes)
                                 values ('regulatory_rule', %s, %s, %s, %s, %s) returning source_document_id""",
                              (f"{r.regulator}: {r.regulation}", clean(r.citation_url), clean(r.effective_date),
                               (clean(r.citation_checked_at) or "2026-09-22") + "T00:00:00Z",
                               f"{r.country} / {r.license_class} / {r.mandate_strength}; citation status {r.citation_status}")
                              ).fetchone()[0]
            # The rule binds institutions licensed in that country. International DFIs and MDBs that GAIA
            # happens to file under the country are not licensed there, so they are skipped.
            hit = prov[(prov.home == r.country) & (prov.category.map(license_of) == r.license_class)
                       & ~prov.category.isin(["Multilateral Development Bank (MDB)", "Bilateral Development Finance Institution"])]
            for cid in hit.cid:
                add(cid, "sector", "sector:climate_assets", as_of=clean(r.effective_date),
                    confidence="high" if r.mandate_strength == "binding" else "medium", kind="regulatory_rule",
                    doc=doc, quote=r.obligation[:400], url=clean(r.citation_url))
                n_reg += 1

        # --- 3. deal history -------------------------------------------------------
        deals = pd.DataFrame(cur.execute("""select investor_id, source, country, instrument_term, amount_usd, amount_suspect,
                                            deal_date, deal_year from gaia.deal_history where investor_id is not null""").fetchall(),
                             columns=["cid", "source", "country", "instr", "usd", "suspect", "date", "year"])
        deals = deals[deals.cid.isin(set(prov.cid))]
        deals["usd"] = pd.to_numeric(deals.usd, errors="coerce")
        n_deal = 0
        def span(g):
            ys = [int(y) for y in g.year.dropna()]
            asof = max([d for d in g.date.dropna()], default=None)
            if asof is None and ys:
                asof = f"{max(ys)}-01-01"
            yrs = "undated" if not ys else (str(min(ys)) if min(ys) == max(ys) else f"{min(ys)}-{max(ys)}")
            return yrs, asof
        for cid, g in deals.groupby("cid"):
            conf = "high" if (g.source == "dfi_dashboard").any() else "medium"
            for instr, gi in g.dropna(subset=["instr"]).groupby("instr"):
                yrs, asof = span(gi)
                add(cid, "instrument", instr, as_of=asof, confidence=conf, kind="observed_deal",
                    quote=f"{len(gi)} recorded deal(s) using this instrument, {yrs}")
                n_deal += 1
                amounts = [float(a) for a, s in zip(gi.usd, gi.suspect) if a is not None and not pd.isna(a) and not s]
                if len(amounts) >= 3:
                    qs = statistics.quantiles(amounts, n=10, method="inclusive")
                    add(cid, "ticket_usd", vmin=round(qs[0]), vmax=round(qs[-1]), slot=instr, as_of=asof, confidence=conf,
                        kind="observed_deal",
                        quote=f"10th-90th percentile of {len(amounts)} deal amounts, {yrs}; observed range, not a stated limit")
                    n_deal += 1
            for country, gc in g.dropna(subset=["country"]).groupby("country"):
                t = geo.get(str(country).lower())
                if t:
                    yrs, asof = span(gc)
                    add(cid, "geography", t, as_of=asof, confidence=conf, kind="observed_deal",
                        quote=f"{len(gc)} recorded deal(s) in {country}, {yrs}")
                    n_deal += 1

        # --- 4. GAIA fields and model tags ----------------------------------------
        n_gaia = 0
        for r in prov.itertuples():
            if r.home and r.home.lower() in geo:
                add(r.cid, "geography", geo[r.home.lower()], quote=f"GAIA files this institution under {r.home}")
                n_gaia += 1
            tg = (r.target_geo or "").lower()
            seen = set()
            for name, t in geo.items():
                if t.count("_") == 0 and re.search(rf"\b{re.escape(name)}\b", tg) and name not in ("asia", "africa", "global"):
                    seen.add(t)
            for rx, t in GEO_WORDS:
                if re.search(rx, tg): seen.add(t)
            if "east africa" in tg: seen.discard("geo:africa")
            if re.search(r"south.?east asia|south asia|asean", tg) and not re.search(r"(?<!east )(?<!south )\basia\b(?!.pacific)", tg.replace("southeast asia", "")):
                seen.discard("geo:asia")
            for t in seen - ({geo[r.home.lower()]} if r.home and r.home.lower() in geo else set()):
                add(r.cid, "geography", t, quote=f"GAIA target geography: {r.target_geo[:200]}")
                n_gaia += 1
            for m, p in (r.rel or {}).items():
                if p is not None and float(p) >= 0.5 and m in geo and geo[m] != geo.get((r.home or "").lower()):
                    add(r.cid, "geography", geo[m], kind="model_tag", quote=f"GAIA role-tag model: relevance to {m.title()} p={float(p):.2f}")
                    n_gaia += 1
            for t in instruments_from_structure(r.structure):
                add(r.cid, "instrument", t, quote=f"GAIA structure field: {r.structure[:200]}")
                n_gaia += 1
            lo, hi = parse_usd(r.minc), parse_usd(r.maxc)
            if lo and hi and lo > hi: lo, hi = None, None
            if lo or hi:
                add(r.cid, "ticket_usd", vmin=lo, vmax=hi, quote=f"GAIA check size fields: min {r.minc or '-'}, max {r.maxc or '-'}")
                n_gaia += 1

        # dossier financing model
        for cid, fm, verified, source, scope, country in cur.execute("""select d.canonical_id,d.financing_model,
                    coalesce(d.web_verified,false),d.source_canonical_id,coalesce(s.scope_type,'institution'),s.country_scope
                    from gaia.dossier d left join gaia.provider_source_scope s on s.source_scope_key=d.source_canonical_id
                    where d.canonical_id is not null and d.financing_model is not null""").fetchall():
            if cid not in set(prov.cid): continue
            for t in instruments_from_structure(fm):
                add(cid, "instrument", t, confidence="medium" if verified else "low",
                    quote=f"GAIA research dossier financing model: {fm[:200]}",source_scope_key=source,
                    scope_type=scope,country_scope=country)
                n_gaia += 1

        # sector labels and the risk-mitigator role
        ev = {}
        for cid, lab, url, quote, asof in cur.execute("""select distinct on (canonical_id, label_id) canonical_id, label_id, url, quote, as_of
                from gaia.evidence where label_id is not null order by canonical_id, label_id, as_of desc nulls last""").fetchall():
            ev[(cid, lab)] = (url, quote, asof)
        cps = set(prov.cid)
        for cid, lab, kind, p, basis in cur.execute("""select s.canonical_id, s.label_id, l.kind, s.p, s.basis from gaia.label_score s
                join gaia.label l using (label_id) where s.p >= 0.5 and (l.kind = 'sector' or s.label_id = 'role_risk_mitigator')""").fetchall():
            if cid not in cps: continue
            url, quote, asof = ev.get((cid, lab), (None, None, None))
            conf = "medium" if basis == "web_research" else "low"
            q = (quote[:300] if quote else f"GAIA sector model ({basis}): p={float(p):.2f}")
            if kind == "sector":
                add(cid, "sector", f"sector:{lab}", as_of=asof, confidence=conf, kind="model_tag", quote=q, url=url)
            elif basis == "web_research":
                add(cid, "instrument", "instr:guarantee", as_of=asof, confidence="medium", kind="model_tag", quote=q, url=url)
            else:
                continue
            n_gaia += 1

        # Set iteration and physical query order cannot change regenerated clause IDs.
        rows.sort(key=lambda row: tuple("" if value is None else str(value) for value in row))
        cur.executemany("""insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max, value_text,
            slot, state, as_of, captured_at, confidence, source_kind, source_document_id, evidence_quote, evidence_url, extractor,
            source_scope_key,scope_type,country_scope)
            values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", rows)

        print(f"regulatory: {n_reg}, deal history: {n_deal}, GAIA fields and tags: {n_gaia}")
        apply_priors(cur, taken_at)


def apply_priors(cur, taken_at=None):
    """(Re)apply category priors: imputed clauses for fields a provider has no observed clause for.
    Called again after interview and LLM clauses are loaded."""
    if taken_at is None:
        taken_at = cur.execute("select taken_at from gaia.snapshot order by snapshot_id desc limit 1").fetchone()[0]
    cur.execute("delete from kb.mandate_clause where source_kind = 'category_prior'")
    cur.execute("""
        insert into kb.mandate_clause (canonical_id, field, polarity, value_term, value_min, value_max, state,
                                       captured_at, confidence, source_kind, evidence_quote, extractor)
        select p.canonical_id, cp.field, cp.polarity, cp.value_term, cp.value_min, cp.value_max, 'imputed',
               %s, 'low', 'category_prior', cp.rationale, 'import'
        from gaia.provider p join kb.category_prior cp on cp.category = p.category
        where p.is_capital_provider
          and not exists (select 1 from kb.mandate_clause m
                          where m.canonical_id = p.canonical_id and m.field = cp.field and m.superseded_by is null
                            and m.state = 'observed' and m.scope_type='institution')
        order by p.canonical_id,cp.category_prior_id""", (taken_at,))
    n = cur.rowcount
    print(f"category priors applied: {n} imputed clauses")
    return n


if __name__ == "__main__":
    main()
    with local() as c:
        for row in c.execute("""select source_kind, state, field, count(*), count(distinct canonical_id)
                                from kb.mandate_clause group by 1,2,3 order by 1,3""").fetchall():
            print("  ", *row)
