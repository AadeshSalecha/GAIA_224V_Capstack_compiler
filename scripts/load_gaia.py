"""Load the scoped, merged GAIA snapshot into the local `gaia` schema.

Follows docs/01_import.md and docs/02_merge_and_aliases.md. Reads only CSVs under
data/snapshot/<date>/ and data/curation/. Reloads derived facts, preserving shared identity.

Usage: .venv/bin/python scripts/load_gaia.py [YYYY-MM-DD]
Writes an ignored import log to data/private/build/import_log.md.
"""
import json, os, re, sys, datetime
import pandas as pd
from psycopg import sql as pgsql
from psycopg.types.json import Jsonb
from common import ROOT, local, snapshot_dir, norm, clean, build_log_path
import load_vocab
import genesis

SNAP = snapshot_dir(sys.argv[1] if len(sys.argv) > 1 else None)
CUR = os.path.join(ROOT, "data", "curation")
LOG = []
GENESIS = genesis.load()


def log(section, lines):
    LOG.append((section, lines if isinstance(lines, list) else [lines]))
    print(f"[{section}] {len(lines) if isinstance(lines, list) else lines}")


def read(name, base=SNAP):
    return pd.read_csv(os.path.join(base, name + ".csv"), dtype=str, keep_default_na=False).astype(object)


def none(v):
    return clean(v)


# --- 1. scope ---------------------------------------------------------------

inst = read("institutions")
inst = inst.astype(object)
for col in inst.columns:
    inst[col] = inst[col].map(none).astype(object)
inst = inst.where(pd.notna(inst), None)
inst = inst.set_index("canonical_id", drop=False)
status = read("institution_status")
scores = read("sector_scores")
doss = read("dossiers")
txn = read("transactions")

LONG_TAIL_CATS = {"Rural / Community Bank", "Microfinance Institution (MFI)"}
def is_long_tail(r):
    cat = r.investor_type_resolved or ""
    if cat in LONG_TAIL_CATS:
        return True
    return cat.startswith("Non-Bank") and r.investor_type_raw in (None, "Specialized Lender", "Fintech / Digital Lending")

def parse_tier(t):
    if not isinstance(t, str):
        return None
    m = re.fullmatch(r"(?:Tier\s*)?([123])", t or "")
    return int(m.group(1)) if m else None

evidence_ids = set(scores.loc[scores.basis == "web_research", "canonical_id"]) \
    | set(doss.canonical_id) | set(txn.investor_canonical_id) | set(txn.counterparty_canonical_id)
evidence_ids.discard("")

inst["long_tail"] = inst.apply(is_long_tail, axis=1)
inst["has_evidence"] = inst.canonical_id.isin(evidence_ids)
inst["pilot_tier"] = inst.tier.map(parse_tier).astype(object)
inst["tail_signal"] = (inst.energy_climate == "yes") | inst.pilot_tier.isin([1, 2]) \
    | inst.min_check_size.notna() | inst.max_check_size.notna() | inst.aum_usd_b.notna() \
    | (inst.source_type == "dfi_dashboard")
inst["is_global"] = inst.inferred_country.isin(["Spine", "Global"])
inst["in_scope"] = ~inst.long_tail | inst.has_evidence | inst.tail_signal

def scope_reason(r):
    if r.long_tail:
        return "evidence" if r.has_evidence else "tail_signal"
    return "global" if r.is_global else "core"
inst["scope_reason"] = inst.apply(scope_reason, axis=1)

n_scope_rule = int(inst.in_scope.sum())
log("scope", [f"active institutions in snapshot: {len(inst)}",
              f"selected by the scope rule: {n_scope_rule}",
              *[f"  {k}: {v}" for k, v in inst[inst.in_scope].scope_reason.value_counts().items()],
              f"left out (long tail, no evidence, no signal): {len(inst) - n_scope_rule}"])

# --- 2. curation inputs -----------------------------------------------------

mm = read("merge_map", CUR)
review = read("review_categories", CUR).set_index("canonical_id")
idl = read("id_lookup", CUR)
pool = read("pool_resolution", CUR)
newp = read("new_providers", CUR)

# merge groups: only same_entity rows of high or medium confidence
mergeable = mm[(mm.relation == "same_entity") & mm.confidence.isin(["high", "medium"])]
groups = {}
for gid, g in mergeable.groupby("group_id"):
    members = [m for m in g.canonical_id if m in inst.index]
    prim = [m for m in g[g.is_primary == "1"].canonical_id if m in inst.index]
    if not prim or not members:
        continue
    groups[gid] = {"primary": prim[0], "members": members, "rows": g.set_index("canonical_id")}

# force into scope: members of any group that touches the scope, lookup entities, pool 'existing'
forced = set()
for gid, g in groups.items():
    if any(inst.at[m, "in_scope"] for m in g["members"]):
        forced |= set(g["members"])
forced |= set(idl.loc[idl.match_type == "entity", "canonical_id"]) & set(inst.index)
forced |= set(pool.loc[pool.verdict == "existing", "canonical_id"]) & set(inst.index)
added = sorted(m for m in forced if not inst.at[m, "in_scope"])
inst.loc[added, "in_scope"] = True
log("scope: added outside the rule", [f"{m} {inst.at[m, 'name']}" for m in added] or ["none"])

# review file: drop keep=no, recategorise REVIEW rows
drop_ids = [i for i in review.index[review.keep == "no"] if i in inst.index and inst.at[i, "in_scope"]]
inst.loc[drop_ids, "in_scope"] = False
log("review: not imported (not a capital provider)", [f"{i} {inst.at[i, 'name']}" for i in drop_ids])

inst["category"] = inst.investor_type_resolved
inst["is_capital_provider"] = True
inst["category_confidence"] = None
still_review = []
for cid, r in review.iterrows():
    if cid not in inst.index or not inst.at[cid, "in_scope"]:
        continue
    if inst.at[cid, "category"] != "REVIEW":
        continue
    if r.keep == "review" or r.proposed_category in ("UNKNOWN", "NOT_A_CAPITAL_PROVIDER", ""):
        still_review.append(f"{cid} {inst.at[cid, 'name']}")
        continue
    if r.proposed_category == "ECOSYSTEM_ORG":
        inst.at[cid, "category"] = "Ecosystem Organisation"
        inst.at[cid, "is_capital_provider"] = False
    else:
        inst.at[cid, "category"] = r.proposed_category
    inst.at[cid, "category_source"] = "review_categories_2026-11"
    inst.at[cid, "category_confidence"] = r.confidence or None
log("review: still uncategorised (imported as REVIEW)", still_review)
unreviewed = [f"{c} {inst.at[c, 'name']}" for c in inst.index[inst.in_scope & (inst.category == 'REVIEW')]
              if c not in review.index]
if unreviewed:
    log("review: REVIEW rows missing from review_categories.csv", unreviewed)

# category confidence from upstream override / llm classification (override wins, then latest)
cc = read("category_confidence")
cc["rank"] = cc.src.map({"override": 0, "llm": 1})
cc = cc.sort_values(["rank", "created_at"], ascending=[True, False]).drop_duplicates("canonical_id")
ccmap = dict(zip(cc.canonical_id, cc.confidence))
mask = inst.category_confidence.isna()
inst.loc[mask, "category_confidence"] = inst.loc[mask, "canonical_id"].map(lambda c: none(ccmap.get(c)))

# --- 3. local column mapping and backfill ------------------------------------

P = pd.DataFrame(index=inst.index[inst.in_scope], dtype=object)
src = inst.loc[P.index]
P["canonical_id"] = src.canonical_id
P["name"] = src.name
for local_col, source_col in {
    "category": "category", "is_capital_provider": "is_capital_provider",
    "category_source": "category_source", "category_confidence": "category_confidence",
    "source_layer": "layer", "description": "description",
    "mandate_text": "investment_criteria_mandate", "preference_notes": "preference_notes",
    "track_record": "core_relevant_track_record", "structure_raw": "structure_mapped",
    "stage_raw": "stage_mapped", "sector_vertical_raw": "sector_vertical_mapped",
    "target_geography_raw": "target_geography_mapped", "min_check_raw": "min_check_size",
    "max_check_raw": "max_check_size", "aum_raw": "aum_usd_b", "website": "website",
    "website_status": "website_status", "search_volume": "search_volume",
    "consumer_facing": "consumer_facing", "consumer_facing_conf": "consumer_facing_conf",
    "energy_climate": "energy_climate", "energy_climate_conf": "energy_climate_conf",
    "provenance": "provenance", "source_url": "source_url", "registry_extras": "registry_extras",
    "pilot_tier": "pilot_tier", "scope_reason": "scope_reason", "is_global": "is_global",
    "has_evidence": "has_evidence",
}.items():
    P[local_col] = src[source_col]
P["home_market"] = src.inferred_country.where(~src.is_global, None)
P["is_verified"] = src.validation_status.isin(["web-verified", "web-confirmed", "registry-sourced"])
P["family_control"] = src.family_controlled
P["research_summary"] = None
P["merged_from"] = [[] for _ in range(len(P))]
P["merge_note"] = None

rs = read("sector_research")
rsmap = dict(zip(rs.canonical_id, rs.summary))
P["research_summary"] = P.canonical_id.map(lambda c: none(rsmap.get(c)))

rt = read("role_tags")
rt["role_confidence_f"] = pd.to_numeric(rt.role_confidence, errors="coerce").fillna(-1)
rt = rt.sort_values("role_confidence_f", ascending=False).drop_duplicates("canonical_id").set_index("canonical_id")
def market_relevance(cid):
    if cid not in rt.index:
        return None
    r = rt.loc[cid]
    out = {m: float(r[f"relevant_{m}_p"]) for m in
           ["pakistan", "bangladesh", "indonesia", "philippines", "thailand", "vietnam", "japan"]
           if none(r[f"relevant_{m}_p"]) is not None}
    return out or None
P["cefr_role"] = P.canonical_id.map(lambda c: none(rt.at[c, "cefr_role"]) if c in rt.index else None)
P["cefr_role_confidence"] = P.canonical_id.map(lambda c: none(rt.at[c, "role_confidence"]) if c in rt.index else None)
P["cefr_market_relevance"] = P.canonical_id.map(market_relevance)

# backfill empty text fields from source_records (longest non-empty source value)
sr = read("source_records")
sr = sr[sr.canonical_id.isin(P.index)]
TEXT = ["description", "mandate_text", "preference_notes", "track_record", "website"]
filled = {f: 0 for f in TEXT}
for f in TEXT:
    cand = sr[[f, "canonical_id"]].copy()
    cand[f] = cand[f].map(none)
    cand = cand.dropna(subset=[f])
    cand["len"] = cand[f].str.len()
    best = cand.sort_values("len", ascending=False).drop_duplicates("canonical_id").set_index("canonical_id")[f]
    for cid in P.index[P[f].isna()]:
        if cid in best.index:
            P.at[cid, f] = best[cid]
            filled[f] += 1
log("backfill from source_records", [f"{f}: {n} filled" for f, n in filled.items()])

# --- 4. merge duplicates -----------------------------------------------------

# Keep source identity/scope separate from the canonical profile. An approved
# branch/programme merge can therefore retain its evidence without turning it
# into a restriction on every operation of the parent.
source_profiles = P.copy(deep=True)

CONCAT = ["description", "mandate_text", "preference_notes", "track_record", "research_summary",
          "structure_raw", "sector_vertical_raw", "target_geography_raw", "min_check_raw",
          "max_check_raw", "aum_raw", "stage_raw"]
FILL_ONLY = ["website", "website_status", "search_volume", "source_url", "provenance", "registry_extras",
             "family_control", "pilot_tier", "cefr_role", "cefr_role_confidence", "cefr_market_relevance",
             "category_confidence", "source_layer"]
FLAG_RANK = {"yes": 3, "no": 2, "no-signal": 1, "no-text": 0, None: -1}
CAUSE_KIND = {"acronym_vs_full_name": "acronym", "former_name": "former_name"}

id_map = {}        # source id -> (surviving id, relation, cause, note)
alias_rows = []    # (canonical_id, alias, kind)
merge_log, cat_log = [], []
valid_cats = set(inst.investor_type_resolved.dropna()) | {"Ecosystem Organisation"}

for gid, g in sorted(groups.items()):
    members = [m for m in g["members"] if m in P.index]
    prim = g["primary"]
    if prim not in P.index:
        if not members:
            continue
        prim = members[0]        # primary was removed (e.g. keep=no); fall back to first survivor
    rows = g["rows"]
    # proposed aliases apply even to single-row groups
    for m in members:
        pa = none(rows.at[m, "proposed_alias"]) if m in rows.index else None
        if pa:
            for a in re.split(r"\s*\|\s*", re.sub(r"\s*\(add to primary\)", "", pa)):
                if a:
                    alias_rows.append((prim, a, CAUSE_KIND.get(rows.at[m, "cause"], "merged_row_name")))
    others = [m for m in members if m != prim]
    if not others:
        continue
    for m in others:
        cause = rows.at[m, "cause"]
        for f in CONCAT:
            a, b = P.at[prim, f], P.at[m, f]
            if b is None or (isinstance(b, float) and b != b):
                continue
            if a is None or (isinstance(a, float) and a != a):
                P.at[prim, f] = b
            elif norm(a) != norm(b) and norm(b) not in norm(a):
                P.at[prim, f] = f"{a} | [from {m}] {b}"
        for f in FILL_ONLY:
            a, b = P.at[prim, f], P.at[m, f]
            if (a is None or (isinstance(a, float) and a != a)) and b is not None and not (isinstance(b, float) and b != b):
                P.at[prim, f] = b
        for f, cf in (("consumer_facing", "consumer_facing_conf"), ("energy_climate", "energy_climate_conf")):
            if FLAG_RANK.get(P.at[m, f], -1) > FLAG_RANK.get(P.at[prim, f], -1):
                P.at[prim, f], P.at[prim, cf] = P.at[m, f], P.at[m, cf]
        if P.at[prim, "home_market"] is None and P.at[m, "home_market"] is not None:
            P.at[prim, "home_market"] = P.at[m, "home_market"]
            P.at[prim, "is_global"] = False
            if P.at[prim, "scope_reason"] == "global":
                P.at[prim, "scope_reason"] = "core"
        elif P.at[m, "home_market"] and P.at[m, "home_market"] != P.at[prim, "home_market"]:
            P.at[prim, "merge_note"] = (P.at[prim, "merge_note"] or "") + f"{m} was filed under {P.at[m, 'home_market']}. "
        P.at[prim, "is_verified"] = bool(P.at[prim, "is_verified"]) or bool(P.at[m, "is_verified"])
        P.at[prim, "has_evidence"] = bool(P.at[prim, "has_evidence"]) or bool(P.at[m, "has_evidence"])
        P.at[prim, "is_capital_provider"] = bool(P.at[prim, "is_capital_provider"]) and bool(P.at[m, "is_capital_provider"])
        P.at[prim, "merged_from"] = P.at[prim, "merged_from"] + [m]
        alias_rows.append((prim, P.at[m, "name"], CAUSE_KIND.get(cause, "merged_row_name")))
        id_map[m] = (prim, "merged", cause, none(rows.at[m, "note"]))
    # category
    cats = [P.at[m, "category"] for m in members]
    conflict = next((none(rows.at[m, "category_conflict"]) for m in members if none(rows.at[m, "category_conflict"])), None)
    chosen = None
    if conflict and "looks right:" in conflict:
        cand = conflict.split("looks right:")[1].strip()
        if cand in valid_cats:
            chosen = cand
    if chosen is None:
        chosen = P.at[prim, "category"] if P.at[prim, "category"] != "REVIEW" else \
            next((c for c in cats if c != "REVIEW"), "REVIEW")
    if chosen != P.at[prim, "category"]:
        cat_log.append(f"{prim} {P.at[prim, 'name']}: {P.at[prim, 'category']} -> {chosen} (group {gid})")
        P.at[prim, "category"] = chosen
        P.at[prim, "category_source"] = "merge_map_2026-11"
    merge_log.append(f"{gid}: {prim} {P.at[prim, 'name']} <- " + ", ".join(f"{m} {P.at[m, 'name']}" for m in others))
    P = P.drop(index=others)

log("merged groups", merge_log)
log("categories changed by a merge", cat_log)
low = mm[(mm.relation == "same_entity") & (mm.confidence == "low")]
log("low-confidence duplicate groups left unmerged",
    [f"{gid}: " + ", ".join(f"{c} {inst.at[c, 'name'] if c in inst.index else '?'}" for c in g.canonical_id)
     for gid, g in low.groupby("group_id")])
mistags = mm[mm.note.str.contains("mis-tag|mistag", case=False) & ~mm.category_conflict.str.contains("looks right", na=False)]
log("suspected category mis-tags (not changed)", sorted({f"{r.canonical_id}: {r.note}" for r in mistags.itertuples()}))

for cid in P.index:
    id_map[cid] = (cid, "self", None, None)
# ids GAIA itself merged away upstream still resolve
up = status[(status.status != "active") & (status.merged_into != "")]
n_up = 0
for r in up.itertuples():
    target = id_map.get(r.merged_into)
    if target and r.canonical_id not in id_map:
        id_map[r.canonical_id] = (target[0], "merged", "gaia_upstream", f"merged upstream into {r.merged_into}")
        alias_rows.append((target[0], r.name, "merged_row_name"))
        n_up += 1
log("upstream merges mapped", f"{n_up} inactive GAIA ids point at a surviving provider")

def resolve(cid):
    t = id_map.get(cid)
    return t[0] if t else None

# The reviewed genesis overrides identity, never infers equivalence from names.
for decision in GENESIS["same_entity_merges"]:
    source, target = decision["from_id"], decision["into_id"]
    source, target = resolve(source) or source, resolve(target) or target
    if source == target or source not in P.index or target not in P.index:
        continue
    for field in CONCAT + FILL_ONLY:
        value = P.at[source, field]
        if value is None or (isinstance(value, float) and value != value):
            continue
        # Source-specific mandates stay in source_profiles, not the parent text.
        if decision.get("scope_type", "institution") != "institution" and field in CONCAT:
            continue
        old = P.at[target, field]
        if old is None or (isinstance(old, float) and old != old):
            P.at[target, field] = value
        elif field in CONCAT and norm(value) not in norm(old):
            P.at[target, field] = f"{old} | [from {source}] {value}"
    P.at[target, "merged_from"] += [source] + P.at[source, "merged_from"]
    alias_rows.append((target, P.at[source, "name"], "merged_row_name"))
    P = P.drop(index=source)
id_map = genesis.resolve_map(id_map, GENESIS)
for decision in GENESIS["same_entity_merges"]:
    target = decision["into_id"]
    if target in P.index and not decision["from_id"].startswith("warm-"):
        id_map[decision["from_id"]] = (target, "merged", "partner_genesis", None)
for row in GENESIS["metadata"]:
    if row["canonical_id"] in P.index and row["metadata"].get("canonical_name"):
        P.at[row["canonical_id"], "name"] = row["metadata"]["canonical_name"]

# focus cohort
entity_ids = {resolve(c) for c in idl.loc[idl.match_type == "entity", "canonical_id"]}
P["in_focus_cohort"] = P.has_evidence.astype(bool) | P.canonical_id.isin(entity_ids)
P.loc[~P.is_capital_provider.astype(bool), "in_focus_cohort"] = False

# --- 5. new providers ---------------------------------------------------------

new_rows, held = [], []
for r in newp.itertuples():
    if r.confidence == "low":
        held.append(f"{r.new_id} {r.name}: {r.note}")
        continue
    cat = r.category if r.category in valid_cats else None
    if cat is None:
        held.append(f"{r.new_id} {r.name}: category '{r.category}' is not a GAIA category")
        continue
    new_rows.append(r)
log("new providers loaded", [f"{r.new_id} {r.name} ({r.category})" for r in new_rows])
log("new providers held back", held)

# --- 6. write -----------------------------------------------------------------

meta = json.load(open(os.path.join(SNAP, "meta.json")))
taken_at = meta["taken_at"]

def j(v):
    if v is None or (isinstance(v, float) and v != v):
        return None
    if isinstance(v, (dict, list)):
        return Jsonb(v)
    try:
        return Jsonb(json.loads(v))
    except Exception:
        return Jsonb({"raw": v})

def n(v):
    return None if v is None or (isinstance(v, float) and v != v) else v

with local() as c:
    cur = c.cursor()
    cur.execute("""truncate run.match_result, run.match_run, run.deal_fact, run.deal,
                   kb.mandate_clause, kb.category_prior, kb.confidence_rule, kb.source_document,
                   kb.vocab_ancestor, kb.vocab_term,
                   gaia.deal_history, gaia.dossier, gaia.evidence, gaia.label_score, gaia.label,
                   gaia.provider_source_scope, gaia.provider,
                   gaia.snapshot restart identity""")
    snap_id = cur.execute("insert into gaia.snapshot (taken_at, source, notes) values (%s,%s,%s) returning snapshot_id",
                          (taken_at, meta["source"], f"CSV snapshot {os.path.basename(SNAP)}")).fetchone()[0]

    cols = ["canonical_id", "name", "category", "is_capital_provider", "category_source", "home_market",
            "is_global", "in_focus_cohort", "scope_reason", "source_layer", "description", "mandate_text",
            "preference_notes", "track_record", "research_summary", "structure_raw", "stage_raw",
            "sector_vertical_raw", "target_geography_raw", "min_check_raw", "max_check_raw", "aum_raw",
            "website", "website_status", "search_volume", "consumer_facing", "consumer_facing_conf",
            "energy_climate", "energy_climate_conf", "cefr_role", "cefr_role_confidence",
            "cefr_market_relevance", "is_verified", "category_confidence", "pilot_tier", "family_control",
            "registry_extras", "provenance", "source_url", "merged_from", "captured_at", "snapshot_id"]
    sql = f"insert into gaia.provider ({', '.join(cols)}) values ({', '.join(['%s'] * len(cols))})"
    data = []
    for r in P.itertuples():
        fam = {"family": r.family_control} if n(r.family_control) else None
        data.append((r.canonical_id, r.name, r.category, bool(r.is_capital_provider), n(r.category_source),
                     n(r.home_market), bool(r.is_global), bool(r.in_focus_cohort), r.scope_reason,
                     n(r.source_layer), n(r.description), n(r.mandate_text), n(r.preference_notes),
                     n(r.track_record), n(r.research_summary), n(r.structure_raw), n(r.stage_raw),
                     n(r.sector_vertical_raw), n(r.target_geography_raw), n(r.min_check_raw), n(r.max_check_raw),
                     n(r.aum_raw), n(r.website), n(r.website_status), n(r.search_volume), n(r.consumer_facing),
                     n(r.consumer_facing_conf), n(r.energy_climate), n(r.energy_climate_conf), n(r.cefr_role),
                     n(r.cefr_role_confidence), j(r.cefr_market_relevance), bool(r.is_verified),
                     n(r.category_confidence), int(r.pilot_tier) if n(r.pilot_tier) is not None else None,
                     j(fam), j(r.registry_extras), n(r.provenance), n(r.source_url), list(r.merged_from),
                     taken_at, snap_id))
    for r in new_rows:
        data.append((r.new_id, r.name, r.category, True, "curated_2026-11", none(r.home_market),
                     str(r.is_global).lower() == "true", False, "curated_new", "curated-2026-11",
                     none(r.description), none(r.mandate_text), None, None, None, None, None, None,
                     none(r.geo_raw), None, None, None, none(r.website), None, None, None, None, None, None,
                     none(r.cefr_role), None, None, False, r.confidence, None, None, None,
                     "web research, 2026-11-11", none(r.source_url), [],
                     (none(r.captured_on) or "2026-11-11") + "T00:00:00Z", snap_id))
        id_map[r.new_id] = (r.new_id, "self", None, None)
        for a in filter(None, (none(x) for x in str(r.aliases).split("|"))):
            alias_rows.append((r.new_id, a, "gaia"))
    cur.executemany("""insert into gaia.institution(canonical_id,canonical_name,country)
                       values(%s,%s,%s) on conflict(canonical_id) do nothing""",
                    [(row[0],row[1],row[5] or "") for row in data])
    cur.executemany(sql, data)
    for row in GENESIS["metadata"]:
        for field,value in row["metadata"].items():
            cur.execute(pgsql.SQL("update gaia.institution set {}=%s where canonical_id=%s").format(pgsql.Identifier(field)),
                        (value,row["canonical_id"]))

    explicit_scopes = {r["from_id"]:r for r in GENESIS["same_entity_merges"]}
    for source, row in source_profiles.iterrows():
        target = resolve(source)
        if not target:
            continue
        scope = explicit_scopes.get(source, {})
        cur.execute("""insert into gaia.provider_source_scope
                       (source_scope_key,canonical_id,scope_type,country_scope,profile)
                       values(%s,%s,%s,%s,%s)""",
                    (source,target,scope.get("scope_type","institution"),scope.get("country_scope"),
                     Jsonb({k:n(row[k]) for k in ("name","home_market","mandate_text","structure_raw",
                            "target_geography_raw","min_check_raw","max_check_raw","stage_raw")})))

    cur.executemany("""insert into gaia.institution_source_identifier(source_system,source_id,canonical_id)
                       values('gaia_canonical_id',%s,%s) on conflict(source_system,source_id)
                       do update set canonical_id=excluded.canonical_id""",
                    [(s,t[0]) for s,t in id_map.items()])

    # aliases: upstream first, then merge / curated ones
    al = read("aliases")
    KIND = {"prior_name": "former_name"}
    for r in al.itertuples():
        t = resolve(r.canonical_id)
        if t:
            alias_rows.insert(0, (t, r.alias, KIND.get(r.kind, "gaia")))
    for r in pool[pool.verdict == "existing"].itertuples():
        t = resolve(r.canonical_id)
        if t:
            alias_rows.append((t, r.pool_name, "gaia"))
    extra_alias = os.path.join(CUR, "extra_aliases.csv")   # optional: canonical_id, alias, kind
    if os.path.exists(extra_alias):
        for r in pd.read_csv(extra_alias, dtype=str, keep_default_na=False).itertuples():
            t = resolve(r.canonical_id)
            if t:
                alias_rows.append((t, r.alias, r.kind or "gaia"))
    names = {cid: norm(nm) for cid, nm in cur.execute("select canonical_id, name from gaia.provider").fetchall()}
    seen, out = set(), []
    for cid, alias, kind in alias_rows:
        cid = resolve(cid) or cid
        if cid not in names:
            continue
        an = norm(alias)
        if len(an) < 2 or an == names.get(cid) or (cid, an) in seen:
            continue
        seen.add((cid, an))
        out.append((cid, alias.strip(), an, kind))
    genesis.upsert_aliases(cur, [(cid,alias,kind) for cid,alias,_,kind in out])
    genesis.upsert_aliases(cur, [(r["canonical_id"],r["alias"],r["kind"]) for r in GENESIS["aliases"]
                               if r["canonical_id"] in set(P.index) | {r.new_id for r in new_rows}])
    genesis.apply_rejections(cur, GENESIS)

    # relations: 'related' rows of the merge map point at their group's primary
    rel = []
    for gid, g in mm.groupby("group_id"):
        prim = g[g.is_primary == "1"].canonical_id.tolist()
        if not prim or not resolve(prim[0]):
            continue
        for r in g[g.relation == "related"].itertuples():
            a, b = resolve(r.canonical_id), resolve(prim[0])
            if a and b and a != b:
                rel.append((a, b, "related_to", none(r.note)))
    for r in idl[idl.match_type.isin(["subsidiary", "fund_or_facility"])].itertuples():
        pass   # the lookup file does not name the parent's id in a column; relations for these are added in phase 3
    rel = list({(a, b, k): (a, b, k, note) for a, b, k, note in rel}.values())
    cur.executemany("""insert into gaia.institution_relation(subject_id,object_id,relation_type)
                       values(%s,%s,%s) on conflict do nothing""", [(a,b,k) for a,b,k,_ in rel])
    for row in GENESIS["relations"]:
        cur.execute("""insert into gaia.institution_relation(subject_id,relation_type,object_id)
                       select %s,%s,%s where exists(select 1 from gaia.institution where canonical_id=%s)
                       and exists(select 1 from gaia.institution where canonical_id=%s) on conflict do nothing""",
                    (row["subject_id"],row["relation_type"],row["object_id"],row["subject_id"],row["object_id"]))

    # labels, scores, evidence
    lab = read("labels")
    cur.executemany("insert into gaia.label values (%s,%s,%s,%s)",
                    [(r.label_id, r.kind, none(r.group_name), none(r.description)) for r in lab.itertuples()])
    scores["target"] = scores.canonical_id.map(resolve)
    sc = scores.dropna(subset=["target"]).copy()
    sc["p"] = pd.to_numeric(sc.p)
    sc["web"] = (sc.basis == "web_research").astype(int)
    sc = sc.sort_values(["web", "p"], ascending=False).drop_duplicates(["target", "label_id"])
    bad_basis = sorted(set(sc.basis) - {"web_research", "gaia_text"})
    if bad_basis:
        log("label_score: unexpected basis values mapped to gaia_text", bad_basis)
        sc.loc[~sc.basis.isin(["web_research", "gaia_text"]), "basis"] = "gaia_text"
    with cur.copy("copy gaia.label_score (canonical_id, label_id, p, basis, run) from stdin") as cp:
        for r in sc.itertuples():
            cp.write_row((r.target, r.label_id, r.p, r.basis, r.run))

    ev = read("evidence")
    ev["target"] = ev.canonical_id.map(resolve)
    labels = set(lab.label_id)
    def as_of(s):
        s = (s or "").strip()
        if re.fullmatch(r"\d{4}", s): return f"{s}-01-01"
        if re.fullmatch(r"\d{4}-\d{2}", s): return f"{s}-01"
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s): return s
        return None
    evrows, ev_skipped = [], 0
    for r in ev.itertuples():
        if not isinstance(r.target, str) or not none(r.url) or not none(r.quote):
            ev_skipped += 1
            continue
        d = as_of(r.as_of)
        try:
            if d: datetime.date.fromisoformat(d)
        except ValueError:
            d = None
        evrows.append((r.target, r.label_id if r.label_id in labels else None, r.url, r.quote,
                       none(r.source_type), d, none(r.as_of)))
    cur.executemany("insert into gaia.evidence (canonical_id, label_id, url, quote, source_type, as_of, as_of_raw) "
                    "values (%s,%s,%s,%s,%s,%s,%s)", evrows)

    # dossiers (rows without a provider are kept)
    drows, d_unlinked = [], []
    for r in doss.itertuples():
        t = resolve(r.canonical_id) if r.canonical_id else None
        if r.canonical_id and not t:
            d_unlinked.append(f"{r.country}/{r.dossier_id} {r.name} ({r.canonical_id} not imported)")
        drows.append((r.dossier_id, r.country, t, none(r.canonical_id), r.name, none(r.role_hint), none(r.financing_model),
                      none(r.summary), none(r.writeup), j(none(r.core_products)), j(none(r.funding_and_partners)),
                      none(r.funding_gap_evidence), j(none(r.citations)),
                      {"true": True, "false": False}.get(str(r.web_verified).lower()),
                      {"true": True, "false": False}.get(str(r.non_traditional).lower()),
                      none(r.exclude_reason), j(none(r.tara_outbound))))
    cur.executemany("""insert into gaia.dossier (dossier_id, country, canonical_id, source_canonical_id, name, role_hint, financing_model,
                       summary, writeup, core_products, funding_and_partners, funding_gap_evidence, citations,
                       web_verified, non_traditional, exclude_reason, tara_outbound)
                       values (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""", drows)
    log("dossiers whose institution was not imported (kept, unlinked)", d_unlinked)

    n_vocab = load_vocab.seed(c)

    # --- checks ---
    q = lambda s: cur.execute(s).fetchone()[0]
    n_prov = q("select count(*) from gaia.provider")
    expected = len(P) + len(new_rows)
    checks = [
        f"gaia.provider rows: {n_prov} (expected {expected}: {int(inst.in_scope.sum())} in scope "
        f"- {int(inst.in_scope.sum()) - len(P)} merged away + {len(new_rows)} new)",
        f"focus cohort: {q('select count(*) from gaia.provider where in_focus_cohort')}",
        f"not capital providers kept: {q('select count(*) from gaia.provider where not is_capital_provider')}",
        f"id map rows: {q('select count(*) from gaia.provider_id_map')}; scope ids without a map row: "
        f"{sum(1 for c_ in inst.index[inst.in_scope] if c_ not in id_map)}",
        f"aliases: {q('select count(*) from gaia.provider_alias')}; relations: {q('select count(*) from gaia.provider_relation')}",
        f"label_score rows: {q('select count(*) from gaia.label_score')}; providers without exactly 25 scores (of those scored): "
        f"{q('select count(*) from (select canonical_id from gaia.label_score group by 1 having count(*) <> 25) t')}",
        f"evidence rows: {q('select count(*) from gaia.evidence')} (skipped {ev_skipped}: institution not imported, or no url/quote)",
        f"dossiers: {q('select count(*) from gaia.dossier')} ({q('select count(*) from gaia.dossier where canonical_id is null')} without a provider)",
        f"vocab terms: {n_vocab}",
        "columns named contact* or warm* in the local database: "
        + str(q("select count(*) from information_schema.columns where table_schema in ('gaia','kb','run') and (column_name like 'contact%' or column_name like 'warm%')")),
    ]
    assert n_prov == expected
    log("checks", checks)
    for line in checks:
        print("   ", line)

with open(build_log_path(), "w") as f:
    f.write(f"# Import log\n\nSnapshot {os.path.basename(SNAP)}, taken {taken_at}. Written by scripts/load_gaia.py.\n")
    for section, lines in LOG:
        f.write(f"\n## {section}\n\n")
        for line in lines:
            f.write(f"- {line}\n")
print("import log:", build_log_path())
