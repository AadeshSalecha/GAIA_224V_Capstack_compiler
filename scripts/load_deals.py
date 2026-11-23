"""Load gaia.deal_history from GAIA dossier transactions and the public DFI deal file.

Follows docs/03_deal_history.md. Run after load_gaia.py.
DFI deals: first the seven-market file (extra/dfi_transactions_tara.csv), then, from the full dashboard download
(extra/dfi_unified_dataset_2026-07-12.csv), single-country deals in EXTRA_COUNTRIES. The extra rows are appended last so
the ids of the earlier deals do not change (the held-out evaluation refers to them by id).
"""
import os, re, sys, json
import pandas as pd
from common import ROOT, local, snapshot_dir, norm, clean

SNAP = snapshot_dir(sys.argv[1] if len(sys.argv) > 1 else None)
CUR = os.path.join(ROOT, "data", "curation")
FLOOR_YEAR, CAP_USD = 2000, 1_000_000_000
FULL_DFI = "dfi_unified_dataset_2026-07-12.csv"
# Hyfin's East African markets, and the rest of South, South-East and East Asia (not in the seven-market file).
EXTRA_COUNTRIES = ["Kenya", "Tanzania", "Uganda", "Rwanda",
                   "India", "Sri Lanka", "Nepal", "Bhutan", "Maldives", "Afghanistan",
                   "Cambodia", "Myanmar", "Malaysia", "Singapore", "Laos", "Timor-Leste",
                   "China", "Mongolia", "South Korea", "Hong Kong"]
NOT_VERIFIED = {"not verified", "not disclosed", "undisclosed", "n/a", ""}

def nv(v):
    v = clean(v)
    return None if v is None or v.lower() in NOT_VERIFIED else v

def instrument_from_text(instr, role):
    t = (instr or "").lower()
    r = (role or "").lower()
    if re.search(r"guarant|risk.shar|first.loss", t): return "instr:guarantee"
    if re.search(r"subordinat|mezz|convertible|quasi", t): return "instr:subordinated_debt"
    if re.search(r"\bfund\b|\blp\b|limited partner", t): return "instr:fund_equity"
    if re.search(r"equity|venture|shares|stake|ownership", t): return "instr:equity"
    if re.search(r"grant|technical assistance", t) and "loan" not in t: return "instr:grant_ta"
    if re.search(r"senior", t): return "instr:senior_debt"
    if re.search(r"loan|debt|credit|facility|bond|lend|tranche|refinanc|note", t): return "instr:debt"
    if "guarantor" in r and "lender" not in r: return "instr:guarantee"
    if r.startswith("lender") or r.startswith("co-lender"): return "instr:debt"
    if r.startswith("equity") or "co-investor (equity)" in r: return "instr:equity"
    if r.startswith("grantor"): return "instr:grant_ta"
    return None

MULT = {"k": 1e3, "m": 1e6, "mn": 1e6, "million": 1e6, "b": 1e9, "bn": 1e9, "billion": 1e9, "": 1}
def amount_usd(amount, currency):
    """Convert only when the unit is unambiguous; otherwise None."""
    a, cur = nv(amount), (clean(currency) or "")
    if a is None:
        return None
    m = re.fullmatch(r"~?\s*(?:US\$|USD|\$)\s*([\d,]+(?:\.\d+)?)\s*(k|m|mn|million|b|bn|billion)?\+?", a, re.I)
    if m:
        return float(m.group(1).replace(",", "")) * MULT[(m.group(2) or "").lower()]
    if re.fullmatch(r"[\d,]+(?:\.\d+)?", a):
        v = float(a.replace(",", ""))
        unit = {"USD_M": 1e6, "USD_million": 1e6, "USD million": 1e6, "USD (millions)": 1e6, "USD_K": 1e3}.get(cur)
        if unit:
            return v * unit
        if cur == "USD" and v >= 10_000:   # a bare small number could be millions; leave it
            return v
    return None

def main():
    with local() as c:
        cur = c.cursor()
        cur.execute("truncate gaia.deal_history restart identity")
        taken_at = cur.execute("select taken_at from gaia.snapshot order by snapshot_id desc limit 1").fetchone()[0]
        idmap = dict(cur.execute("select source_canonical_id, canonical_id from gaia.provider_id_map").fetchall())
        # name resolution: alias, then provider name; unique matches only
        by_norm = {}
        for cid, name, hm in cur.execute("select canonical_id, name, home_market from gaia.provider").fetchall():
            by_norm.setdefault(norm(name), set()).add((cid, hm))
        for cid, an, hm in cur.execute("select a.canonical_id, a.alias_norm, p.home_market from gaia.provider_alias a join gaia.provider p using (canonical_id)").fetchall():
            by_norm.setdefault(an, set()).add((cid, hm))
        def resolve_name(name, country=None):
            hits = by_norm.get(norm(name), set())
            ids = {h[0] for h in hits}
            if len(ids) == 1:
                return next(iter(ids))
            same = {h[0] for h in hits if h[1] == country}
            return next(iter(same)) if len(same) == 1 else None

        glob = {r[0] for r in cur.execute("select canonical_id from gaia.provider where is_global").fetchall()}
        def resolve_global(name):          # several rows share the name: take the one in the global layer, if exactly one
            ids = {h[0] for h in by_norm.get(norm(name), set())} & glob
            return next(iter(ids)) if len(ids) == 1 else None

        rows, stats = [], {"a_total": 0, "a_dropped_pre2000": 0, "b_total": 0, "b_dropped_pre2000": 0,
                           "b_undated": 0, "suspect": 0, "b_client_resolved": 0, "a_amount_parsed": 0}

        # Source A
        # The dossier file names the dossier's subject as the investor even when it was the borrower.
        # data/curation/deal_direction.csv (archive/classify_deal_direction.py) says who provided the capital.
        dpath = os.path.join(CUR, "deal_direction.csv")
        direction = dict(pd.read_csv(dpath, dtype=str)[["txn_key", "provider"]].values) if os.path.exists(dpath) else {}
        stats.update(a_swapped=0, a_not_a_financing=0, a_swapped_unresolved=0)
        t = pd.read_csv(os.path.join(SNAP, "transactions.csv"), dtype=str, keep_default_na=False)
        for r in t.itertuples():
            stats["a_total"] += 1
            how = direction.get(r.txn_key, "subject")
            if how == "none":
                stats["a_not_a_financing"] += 1
                continue
            inv_id, inv_name = idmap.get(r.investor_canonical_id), r.investor_name
            cp_id, cp_name = idmap.get(r.counterparty_canonical_id), nv(r.counterparty_name)
            if how == "counterparty":
                stats["a_swapped"] += 1
                if not cp_id and cp_name:      # "GuarantCo (PIDG)", "Mirova / Mirova SunFunder": try the whole name, then its first part
                    for cand in (cp_name, re.split(r"\s*[(/]", cp_name)[0]):
                        cp_id = resolve_name(cand, nv(r.country)) or resolve_global(cand)
                        if cp_id:
                            break
                stats["a_swapped_unresolved"] += not cp_id
                inv_id, inv_name, cp_id, cp_name = cp_id, cp_name or "unknown", inv_id, inv_name
            y = nv(r.deal_year)
            year = int(y) if y and re.fullmatch(r"(19|20)\d{2}", y) else None
            if year and year < FLOOR_YEAR:
                stats["a_dropped_pre2000"] += 1
                continue
            usd = amount_usd(r.amount, r.currency)
            if usd == 0: usd = None
            if usd: stats["a_amount_parsed"] += 1
            suspect = bool(usd and usd > CAP_USD)
            rows.append(("gaia_dossier", r.txn_key, inv_id, inv_name, cp_id, cp_name, nv(r.country), None,
                         nv(r.role), nv(r.instrument), instrument_from_text(nv(r.instrument), nv(r.role)),
                         usd, nv(r.amount), nv(r.currency), None, year, None, nv(r.source_url), suspect, "medium", taken_at))

        # Source B
        idl = pd.read_csv(os.path.join(CUR, "id_lookup.csv"), dtype=str, keep_default_na=False)
        ent = idl[(idl.list == "dfi") & (idl.match_type == "entity")]
        KEY = {"IFC": "IFC", "DFC": "US DFC", "FMO": "FMO", "BII": "British International Investment (BII)",
               "Norfund": "Norfund", "Proparco": "Proparco", "DEG": "DEG",
               "BIO": "BIO (Belgian Investment Company for Developing Countries)", "Finnfund": "Finnfund",
               "Swedfund": "Swedfund", "IFU": "IFU (Denmark)", "SIFEM": "SIFEM"}
        dfi_id = {k: idmap.get(ent.loc[ent.query_name == q, "canonical_id"].iloc[0]) for k, q in KEY.items()}
        missing = [k for k, v in dfi_id.items() if not v]
        assert not missing, f"DFIs not resolved: {missing}"
        INSTR = {"Loan": "instr:senior_debt", "Equity": "instr:equity", "Fund Investment": "instr:fund_equity",
                 "Guarantee": "instr:guarantee", "Technical Assistance": "instr:grant_ta", "Insurance": "instr:insurance"}
        def parse_date(s):
            s = clean(s)
            if not s: return None, None
            if re.fullmatch(r"(19|20)\d{2}", s): return None, int(s)
            d = pd.to_datetime(s, errors="coerce", dayfirst=False)
            return (None, None) if pd.isna(d) else (d.date(), d.year)
        d = pd.read_csv(os.path.join(SNAP, "extra", "dfi_transactions_tara.csv"), dtype=str, keep_default_na=False)
        full = os.path.join(SNAP, "extra", FULL_DFI)
        if os.path.exists(full):
            x = pd.read_csv(full, dtype=str, keep_default_na=False, encoding="utf-8-sig")
            x = x[x.country_standardized.isin(EXTRA_COUNTRIES) & (x.is_multi_country != "True")]
            stats["c_extra_countries"] = len(x)
            stats["c_other_dfi_skipped"] = int((~x.dfi_source.isin(KEY)).sum())     # e.g. FinDev Canada: no provider row
            x = x[x.dfi_source.isin(KEY)]
            d = pd.concat([d, x[d.columns]], ignore_index=True)
        for r in d.itertuples():
            stats["b_total"] += 1
            date, year = parse_date(r.signing_date)
            if year is None:
                date, year = parse_date(r.approval_date)
            if year and year < FLOOR_YEAR:
                stats["b_dropped_pre2000"] += 1
                continue
            if year is None: stats["b_undated"] += 1
            try:
                usd = float(r.commitment_amount_usd) if clean(r.commitment_amount_usd) else None
            except ValueError:
                usd = None
            if usd is not None and usd <= 0: usd = None
            suspect = bool((usd and usd > CAP_USD) or r.duplicate_flag == "program_facility")
            stats["suspect"] += suspect
            country = clean(r.country_standardized)
            cp = resolve_name(r.client_name, country) if clean(r.client_name) else None
            if cp == dfi_id[r.dfi_source]: cp = None
            stats["b_client_resolved"] += bool(cp)
            rows.append(("dfi_dashboard", clean(r.project_id), dfi_id[r.dfi_source], r.dfi_source, cp,
                         clean(r.client_name) or clean(r.project_name), country, clean(r.sector_standardized), None,
                         clean(r.investment_type_standardized), INSTR.get(r.investment_type_standardized),
                         usd, clean(r.commitment_amount_original), clean(r.commitment_currency), date, year,
                         clean(r.status_standardized), clean(r.project_url), suspect, "high", taken_at))

        cur.executemany("""insert into gaia.deal_history (source, source_ref, investor_id, investor_name, counterparty_id,
            counterparty_name, country, sector_raw, role_raw, instrument_raw, instrument_term, amount_usd, amount_raw,
            currency_raw, deal_date, deal_year, status, source_url, amount_suspect, confidence, captured_at)
            values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", rows)
        cur.execute("update kb.vocab_term set notes = 'DFI deal file rows labelled Loan are mapped here; that file does not separate senior from subordinated debt.' where term_id = 'instr:senior_debt'")
        stats["loaded"] = len(rows)
        stats["with_investor_id"] = cur.execute("select count(*) from gaia.deal_history where investor_id is not null").fetchone()[0]
        stats["with_instrument_term"] = cur.execute("select count(*) from gaia.deal_history where instrument_term is not null").fetchone()[0]
        print(json.dumps(stats, indent=1))
        with open(os.path.join(SNAP, "import_log.md"), "a") as f:
            f.write("\n## deal history (scripts/load_deals.py)\n\n")
            for k, v in stats.items():
                f.write(f"- {k}: {v}\n")

if __name__ == "__main__":
    main()
