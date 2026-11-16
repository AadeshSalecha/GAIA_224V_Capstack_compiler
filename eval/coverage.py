"""Data-coverage analysis: how evenly is information spread across capital providers, and how much of each
evaluation result tracks that spread? Feeds docs/10_data_coverage.md.

  .venv/bin/python -m eval.coverage

Reads the local database (SELECT only, read-only session) and its evaluation copy, the web-enrichment log and the
result CSVs in eval/results/ and eval/results_v1_before_enrichment/. No API calls.
Writes data/private/coverage/provider_coverage.csv (per-provider information profile),
data/private/coverage/enrichment_targets.csv (a prioritised even-coverage target list), and docs/img/coverage_*.png.
Prints the numbers quoted in docs/10_data_coverage.md.

Coverage measures (six solver fields: geography, instrument, sector, ticket, tenor, currency):
  n_fields_observed  fields with any observed clause (includes GAIA's home-market field and model tags, so
                     geography is almost always "observed").
  n_fields_direct    fields with an observed clause from direct evidence: the provider's own mandate, desk research,
                     deal history, interviews or its own decks. Excludes GAIA fields, GAIA model tags, the generic
                     regulatory rule and category defaults. This is the main score; tiers are built on it.
  evidence_score     what the ranking rewards: sum over fields of field weight x best evidence weight, using the
                     weights in docs/REPORT.md 5.4 (0 none, 0.15 imputed, 0.35/0.6/0.8 low/medium/high, 1 validated).
                     Maximum 7.5. It ignores whether the evidence matches a given deal, so it is a proxy.
"""
import json, os
import numpy as np
import pandas as pd
import psycopg
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

from eval.charts import STYLE, BLUE, ORANGE, AQUA, VIOLET, YELLOW, GREY, LIGHTGREY, bar_labels, save, ROOT, R1, R2

DB = os.environ.get("LOCAL_DB_URL_RO", "postgresql://gaia:gaia_local@127.0.0.1:5433/gaia224v")
EVAL_DB = DB.rsplit("/", 1)[0] + "/gaia224v_eval"
ENRICH_LOG = os.path.join(ROOT, "data", "snapshot", "2026-11-12", "web_enrichment.jsonl")
OUT_CSV = os.path.join(ROOT, "data", "private", "coverage")

SIX = ["geography", "instrument", "sector", "ticket_usd", "tenor_years", "currency"]
SHORT = {"geography": "geography", "instrument": "instrument", "sector": "sector", "ticket_usd": "ticket",
         "tenor_years": "tenor", "currency": "currency"}
FIELD_W = {"geography": 2, "instrument": 2, "sector": 1.5, "ticket_usd": 1, "tenor_years": 0.5, "currency": 0.5}
CONF_W = {"low": 0.35, "medium": 0.6, "high": 0.8}
DIRECT = {"stated_mandate", "desk_research", "observed_deal", "interview", "pitchbook"}
WEB = "llm:claude-sonnet-5-5:web"
TIER_ORDER = ["A: 4-6 direct fields", "B: 2-3 direct fields", "C: 1 direct field", "D: GAIA tags only",
              "E: name and category only"]
TIER_COL = ["#123f7a", BLUE, "#8fb8ea", "#d8d2bf", GREY]
CAT_SHORT = {
    "Asset Manager / Fund": "Fund / asset manager", "Non-Bank Financial Institution (NBFI)": "NBFI",
    "Commercial Bank (Private Domestic)": "Domestic bank", "Insurance Company": "Insurer",
    "Strategic Corporate / Captive Finance": "Strategic corporate", "Foundation / Philanthropy": "Foundation",
    "Pension Fund": "Pension fund", "Microfinance Institution (MFI)": "MFI",
    "Commercial Bank (International)": "International bank", "Rural / Community Bank": "Rural bank",
    "State-Owned / Policy Bank": "State / policy bank", "Bilateral Development Finance Institution": "Bilateral DFI",
    "Multilateral Development Bank (MDB)": "MDB", "Family Office": "Family office",
    "Sovereign Wealth Fund": "Sovereign wealth fund", "Apex / Wholesale Fund": "Apex / wholesale fund",
    "Credit Guarantor (non-DFI)": "Guarantor", "REVIEW": "Unreviewed"}
SRC_GROUPS = [  # (label, colour) in stacking order
    ("deal history", BLUE), ("own mandate (web)", VIOLET), ("desk research (web)", "#9b8ff0"),
    ("desk research (GAIA text)", AQUA), ("interviews and decks", ORANGE), ("regulatory rule", YELLOW),
    ("GAIA fields", GREY), ("GAIA model tags", LIGHTGREY)]
SYSTEMS = ["full", "rules_only", "popularity_country"]
NOT_FOUND = 999  # rank used for "not in the solver's top 300" / "not ranked", as in docs/09_evaluation.md


def query(url, sql):
    with psycopg.connect(url) as c:
        c.read_only = True
        with c.cursor() as cur:
            cur.execute(sql)
            return pd.DataFrame(cur.fetchall(), columns=[d.name for d in cur.description])


def src_group(source_kind, extractor):
    if source_kind == "observed_deal": return "deal history"
    if source_kind == "stated_mandate": return "own mandate (web)"
    if source_kind == "desk_research": return "desk research (web)" if extractor == WEB else "desk research (GAIA text)"
    if source_kind in ("interview", "pitchbook"): return "interviews and decks"
    if source_kind == "regulatory_rule": return "regulatory rule"
    if source_kind == "gaia_field": return "GAIA fields"
    if source_kind == "model_tag": return "GAIA model tags"
    return "category default"


def clause_profile(url, ids, exclude_web=False):
    """Per-provider clause counts and six-field coverage from kb.mandate_clause_current in one database."""
    cl = query(url, "select canonical_id, field, state, confidence::text as confidence, source_kind::text as source_kind,"
                    " extractor, validated_at is not null as validated from kb.mandate_clause_current")
    if exclude_web:
        cl = cl[cl.extractor != WEB]
    cl["src"] = [src_group(s, e) for s, e in zip(cl.source_kind, cl.extractor)]
    obs = cl[cl.state == "observed"]
    out = pd.DataFrame(index=pd.Index(ids, name="canonical_id"))
    out["n_clauses"] = cl.groupby("canonical_id").size()
    out["n_clauses_observed"] = obs.groupby("canonical_id").size()
    for f in SIX + ["exclusion"]:
        out[f"n_{SHORT.get(f, f)}"] = obs[obs.field == f].groupby("canonical_id").size()
    for g, _ in SRC_GROUPS:
        out["src_" + g.replace(" ", "_").replace("(", "").replace(")", "")] = obs[obs.src == g].groupby("canonical_id").size()
    out = out.fillna(0).astype(int)
    six = cl[cl.field.isin(SIX)].copy()
    six["ew"] = np.where(six.validated, 1.0, np.where(six.state == "imputed", 0.15, six.confidence.map(CONF_W)))
    six.loc[six.state != "observed", "ew"] = np.where(six.loc[six.state != "observed", "state"] == "imputed", 0.15, 0)
    six["direct"] = (six.state == "observed") & six.source_kind.isin(DIRECT)
    six["obs"] = six.state == "observed"
    six["strong"] = six.obs & (six.confidence != "low")
    agg = six.groupby(["canonical_id", "field"]).agg(ew=("ew", "max"), direct=("direct", "any"), obs=("obs", "any"),
                                                     strong=("strong", "any")).reset_index()
    for f in SIX:
        a = agg[agg.field == f].set_index("canonical_id").reindex(out.index)
        status = np.select([a.direct.fillna(False).astype(bool), a.strong.fillna(False).astype(bool),
                            a.obs.fillna(False).astype(bool), a.ew.notna()],
                           ["direct", "observed_gaia_med_high", "observed_gaia_low", "imputed"], "none")
        out[f"{SHORT[f]}_status"] = status
        out[f"_ew_{f}"] = a.ew.fillna(0).values
    st = out[[f"{SHORT[f]}_status" for f in SIX]]
    out["n_fields_observed"] = st.isin(["direct", "observed_gaia_med_high", "observed_gaia_low"]).sum(axis=1)
    out["n_fields_direct"] = (st == "direct").sum(axis=1)
    out["evidence_score"] = sum(FIELD_W[f] * out[f"_ew_{f}"] for f in SIX).round(3)
    return out.drop(columns=[c for c in out.columns if c.startswith("_ew_")])


def build_profile():
    prov = query(DB, """
        select p.canonical_id, p.name, p.category, coalesce(p.home_market, 'Global / none') as home_market, p.is_global,
               p.in_focus_cohort, p.scope_reason,
               coalesce(length(p.description) > 20, false) as has_description,
               p.mandate_text is not null as has_mandate_text, p.website is not null as has_website,
               p.track_record is not null as has_track_record, p.research_summary is not null as has_research_summary,
               (select count(*) from gaia.deal_history d where d.investor_id = p.canonical_id) as n_deals,
               (select count(distinct country) from gaia.deal_history d where d.investor_id = p.canonical_id) as n_deal_countries,
               (select count(*) from gaia.evidence e where e.canonical_id = p.canonical_id) as n_evidence_quotes,
               exists (select 1 from gaia.dossier x where x.canonical_id = p.canonical_id) as has_dossier,
               (select count(*) from gaia.provider_alias a where a.canonical_id = p.canonical_id) as n_aliases
        from gaia.provider p where p.is_capital_provider order by p.canonical_id""")
    log = [json.loads(l) for l in open(ENRICH_LOG)]
    researched = {r["canonical_id"] for r in log}
    prof = prov.set_index("canonical_id").join(clause_profile(DB, prov.canonical_id))
    prof["web_researched"] = prof.index.isin(researched)
    prof["web_enriched"] = prof.src_own_mandate_web + prof["src_desk_research_web"] > 0
    bare = (prof.n_fields_observed == 0) & ~prof.has_description & ~prof.has_mandate_text & (prof.n_deals == 0)
    prof["tier"] = np.select(
        [prof.n_fields_direct >= 4, prof.n_fields_direct >= 2, prof.n_fields_direct == 1, ~bare],
        TIER_ORDER[:4], TIER_ORDER[4])
    prof["cat"] = prof.category.map(CAT_SHORT).fillna(prof.category)
    return prof


# ---------------------------------------------------------------- descriptive charts

def chart_distribution(p):
    fig, (a, b) = plt.subplots(1, 2, figsize=(12, 4), gridspec_kw={"width_ratios": [3, 2], "wspace": 0.55})
    x = np.arange(7)
    w = 0.38
    for j, (col, lab, c) in enumerate((("n_fields_observed", "any observed clause (incl. GAIA fields and tags)", LIGHTGREY),
                                       ("n_fields_direct", "direct evidence (mandate, research, deals, interviews)", BLUE))):
        v = p[col].value_counts().reindex(x, fill_value=0)
        bars = a.bar(x + (j - 0.5) * w, v, w * 0.95, color=c, label=lab, edgecolor="white")
        bar_labels(a, bars, fmt="{:,.0f}", size=7)
    a.set(xticks=x, xlabel="number of the six solver fields covered", ylabel="capital providers",
          title=f"Coverage score across all {len(p):,} capital providers")
    a.legend(fontsize=8, loc="upper right", bbox_to_anchor=(1.0, 0.93))
    a.set_ylim(0, 4400)
    t = p.tier.value_counts().reindex(TIER_ORDER, fill_value=0)
    bars = b.barh(range(len(t))[::-1], t.values, color=TIER_COL, edgecolor="white")
    for i, (k, v) in enumerate(t.items()):
        b.annotate(f"{v:,} ({v / len(p):.0%})", (v, len(t) - 1 - i), xytext=(3, 0), textcoords="offset points",
                   va="center", fontsize=8)
    b.set(yticks=range(len(t))[::-1], yticklabels=t.index, xlabel="capital providers", title="Coverage tiers",
          xlim=(0, t.max() * 1.35))
    b.grid(axis="y", visible=False)
    save(fig, "coverage_distribution.png")


def chart_fields(p, eval_ids):
    states = [("direct", "direct evidence", BLUE), ("observed_gaia_med_high", "GAIA field/tag/rule, medium-high conf.", "#8fb8ea"),
              ("observed_gaia_low", "GAIA field/tag, low confidence", "#cfe0f5"), ("imputed", "category default only", YELLOW),
              ("none", "nothing", "#eeeeea")]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.9), sharey=True)
    for ax, (sub, title) in zip(axes, ((p, f"all capital providers (n = {len(p):,})"),
                                       (p.loc[p.index.isin(eval_ids)], f"providers in held-out or case-study evals (n = {p.index.isin(eval_ids).sum()})"))):
        left = np.zeros(len(SIX))
        for s, lab, c in states:
            v = np.array([(sub[f"{SHORT[f]}_status"] == s).mean() for f in SIX])
            ax.barh(range(len(SIX))[::-1], v, left=left, color=c, label=lab, edgecolor="white", linewidth=0.5)
            for i, (l, vv) in enumerate(zip(left, v)):
                if vv >= 0.07:
                    ax.text(l + vv / 2, len(SIX) - 1 - i, f"{vv:.0%}", ha="center", va="center", fontsize=7,
                            color="white" if s in ("direct",) else "#333")
            left += v
        ax.set(yticks=range(len(SIX))[::-1], yticklabels=[SHORT[f] for f in SIX], xlim=(0, 1), title=title)
        ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.grid(axis="y", visible=False)
    axes[0].legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(1.05, -0.1), ncol=5)
    fig.suptitle("Best evidence per solver field", y=1.0)
    save(fig, "coverage_fields.png")


def chart_heatmaps(p):
    cats = p.groupby("cat").size().sort_values(ascending=False).index.tolist()
    mkts = ["Japan", "Indonesia", "Philippines", "Thailand", "Vietnam", "Bangladesh", "Pakistan", "Kenya", "Tanzania",
            "Uganda", "Rwanda", "Global / none"]
    mean = p.pivot_table(index="cat", columns="home_market", values="n_fields_direct", aggfunc="mean").reindex(index=cats, columns=mkts)
    n = p.pivot_table(index="cat", columns="home_market", values="n_fields_direct", aggfunc="size").reindex(index=cats, columns=mkts)
    fig, a = plt.subplots(figsize=(7, 5.5))
    tiers = pd.crosstab(p.cat, p.tier, normalize="index").reindex(index=cats, columns=TIER_ORDER, fill_value=0)
    left = np.zeros(len(cats))
    for t, c in zip(TIER_ORDER, TIER_COL):
        a.barh(range(len(cats))[::-1], tiers[t], left=left, color=c, label=t, edgecolor="white", linewidth=0.5)
        left += tiers[t].values
    a.set(yticks=range(len(cats))[::-1], yticklabels=[f"{c} (n={(p.cat == c).sum()})" for c in cats], xlim=(0, 1),
          title="Coverage tier mix by category")
    a.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    a.grid(visible=False)
    a.legend(fontsize=7.5, loc="upper center", bbox_to_anchor=(0.4, -0.07), ncol=3)
    save(fig, "coverage_tiers_by_category.png")
    fig, b = plt.subplots(figsize=(12, 6.4))
    cmap = LinearSegmentedColormap.from_list("cov", ["#f4f4f1", "#bcd6f3", BLUE, "#123f7a"])
    m = np.ma.masked_invalid(mean.values.astype(float))
    im = b.imshow(m, cmap=cmap, vmin=0, vmax=4, aspect="auto")
    for i in range(len(cats)):
        for j in range(len(mkts)):
            if not np.isnan(n.values[i, j]):
                v = mean.values[i, j]
                b.text(j, i, f"{v:.1f}\n(n={int(n.values[i, j])})", ha="center", va="center", fontsize=6.3,
                       color="white" if v > 2.2 else "#222")
    b.set(xticks=range(len(mkts)), yticks=range(len(cats)), yticklabels=cats, title="Mean number of fields with direct evidence, by category and home market")
    b.set_xticklabels(mkts, rotation=35, ha="right")
    b.grid(visible=False)
    fig.colorbar(im, ax=b, fraction=0.025, pad=0.01, label="fields with direct evidence (0-6)")
    save(fig, "coverage_category_market.png")


def chart_sources(p):
    cats = p.groupby("cat").size().sort_values(ascending=False).index.tolist()
    cols = ["src_" + g.replace(" ", "_").replace("(", "").replace(")", "") for g, _ in SRC_GROUPS]
    tot = p.groupby("cat")[cols].sum().reindex(cats)
    share = tot.div(tot.sum(axis=1), axis=0)
    per = (tot.sum(axis=1) / p.groupby("cat").size().reindex(cats))
    fig, ax = plt.subplots(figsize=(11, 6))
    left = np.zeros(len(cats))
    for (g, c), col in zip(SRC_GROUPS, cols):
        ax.barh(range(len(cats))[::-1], share[col], left=left, color=c, label=g, edgecolor="white", linewidth=0.5)
        for i, (l, v) in enumerate(zip(left, share[col])):
            if v >= 0.08:
                ax.text(l + v / 2, len(cats) - 1 - i, f"{v:.0%}", ha="center", va="center", fontsize=7,
                        color="white" if c in (BLUE, VIOLET, GREY) else "#222")
        left += share[col].values
    for i, c in enumerate(cats):
        ax.text(1.01, len(cats) - 1 - i, f"{per[c]:.1f}", va="center", fontsize=8)
    ax.text(1.01, len(cats) - 0.3, "observed\nclauses per\nprovider", fontsize=7, va="bottom")
    ax.set(yticks=range(len(cats))[::-1], yticklabels=cats, xlim=(0, 1),
           title="Where each category's observed clauses come from (share of clauses)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.grid(visible=False)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=4)
    save(fig, "coverage_sources.png")


def lorenz(v):
    v = np.sort(np.asarray(v, float))
    c = np.concatenate([[0], np.cumsum(v)]) / v.sum()
    return np.linspace(0, 1, len(c)), c


def top_share(v, q):
    v = np.sort(np.asarray(v, float))[::-1]
    return v[: max(1, int(round(len(v) * q)))].sum() / v.sum()


def chart_concentration(p):
    series = [("all observed clauses", p.n_clauses_observed, GREY, "-"),
              ("direct-evidence clauses", p[["src_deal_history", "src_own_mandate_web", "src_desk_research_web",
                                             "src_desk_research_GAIA_text", "src_interviews_and_decks"]].sum(axis=1), BLUE, "-"),
              ("recorded deals", p.n_deals, ORANGE, "--")]
    fig, ax = plt.subplots(figsize=(6.4, 5))
    stats = {}
    for lab, v, c, ls in series:
        x, y = lorenz(v)
        g = 1 - 2 * np.trapezoid(y, x)
        stats[lab] = (top_share(v, 0.01), top_share(v, 0.10), (v > 0).mean(), g)
        ax.plot(1 - x[::-1], 1 - y[::-1], color=c, ls=ls, lw=2,
                label=f"{lab}: top 1% hold {stats[lab][0]:.0%}, top 10% hold {stats[lab][1]:.0%}")
    xs = np.linspace(0, 1, 2001)
    ax.plot(xs, xs, color=LIGHTGREY, lw=1, ls=":", label="perfectly even")
    for q in (0.01, 0.10):
        ax.axvline(q, color="#ccc", lw=0.8)
    ax.set(xscale="symlog", xlim=(0, 1), ylim=(0, 1.01), xlabel="share of providers, best documented first (log scale)",
           ylabel="cumulative share held", title=f"Concentration of information (n = {len(p):,} providers)")
    ax.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xscale("symlog", linthresh=0.01)
    ax.set_xticks([0, 0.01, 0.1, 0.5, 1])
    ax.set_xticklabels(["0", "top 1%", "top 10%", "50%", "100%"])
    ax.legend(fontsize=7.5, loc="lower right")
    save(fig, "coverage_concentration.png")
    return stats


# ---------------------------------------------------------------- attribution

def bucket(v):
    return pd.cut(v, [-1, 0, 1, 2, 3, 6], labels=["0", "1", "2", "3", "4-6"])


def heldout_frame():
    deals = pd.read_csv(os.path.join(R2, "heldout_deals.csv"))
    ids = sorted(deals.investor_id.unique())
    # coverage as the pipeline saw it: the evaluation copy, which has the held-out deals removed
    after = clause_profile(EVAL_DB, ids)
    before = clause_profile(EVAL_DB, ids, exclude_web=True)  # first run = same copy minus the web clauses
    left = query(EVAL_DB, "select investor_id, count(*) as n_deals_left from gaia.deal_history group by 1").set_index("investor_id")
    d = deals.set_index("investor_id").join(after[["n_fields_direct", "evidence_score", "n_clauses_observed"]]) \
        .join(before[["n_fields_direct", "evidence_score"]].add_suffix("_before")).join(left).reset_index()
    d["n_deals_left"] = d.n_deals_left.fillna(0).astype(int)
    log = [json.loads(l) for l in open(ENRICH_LOG)]
    d["enriched"] = d.investor_id.isin({r["canonical_id"] for r in log if r.get("clauses_kept", 0) > 0})
    for tag, path in (("", R2), ("_before", R1)):
        r = pd.read_csv(os.path.join(path, "heldout_ranks.csv"))
        r = r[r.system.isin(SYSTEMS)].pivot(index="deal_history_id", columns="system", values="rank")
        d = d.join(r.fillna(NOT_FOUND).add_suffix(tag), on="deal_history_id")
    return d


def chart_heldout(d):
    d = d.copy()
    d["b"] = bucket(d.n_fields_direct)
    fig, axes = plt.subplots(1, 3, figsize=(14, 4.4))
    labs = d.b.cat.categories
    w = 0.26
    rows = []
    for k_i, k in enumerate((10, 50)):
        ax = axes[k_i]
        for j, s in enumerate(SYSTEMS):
            y = [(d.loc[d.b == b, s] <= k).mean() if (d.b == b).any() else np.nan for b in labs]
            bars = ax.bar(np.arange(len(labs)) + (j - 1) * w, y, w * 0.95, color=STYLE[s]["color"], label=STYLE[s]["label"],
                          edgecolor="white")
            for bb in bars:
                if bb.get_height() > 0:
                    ax.annotate(f"{bb.get_height():.0%}", (bb.get_x() + bb.get_width() / 2, bb.get_height()), ha="center",
                                va="bottom", fontsize=6.5, color="#333", xytext=(0, 2), textcoords="offset points")
            rows += [(k, s, b, yy) for b, yy in zip(labs, y)]
        ax.set(xticks=range(len(labs)), ylim=(0, 1), title=f"held-out recall@{k}",
               xticklabels=[f"{b}\n{(d.b == b).sum()} d.\n{d.loc[d.b == b, 'investor_id'].nunique()} inv."
                            for b in labs], xlabel="true investor's fields with direct evidence")
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    axes[0].legend(fontsize=7.5, loc="upper left")
    # right: the deal-count confound. Recall@50 for full, split by whether the investor has deals left.
    ax = axes[2]
    grp = [("no deals left", d.n_deals_left == 0, LIGHTGREY), ("1+ deals left", d.n_deals_left > 0, BLUE)]
    for j, (lab, m, c) in enumerate(grp):
        y = [(d.loc[m & (d.b == b), "full"] <= 50).mean() if (m & (d.b == b)).sum() else np.nan for b in labs]
        ns = [(m & (d.b == b)).sum() for b in labs]
        bars = ax.bar(np.arange(len(labs)) + (j - 0.5) * 0.38, y, 0.36, color=c, label=lab, edgecolor="white")
        for bb, nn in zip(bars, ns):
            if nn:
                ax.annotate(f"n={nn}", (bb.get_x() + bb.get_width() / 2, (bb.get_height() or 0)), ha="center",
                            va="bottom", fontsize=6.5, xytext=(0, 2), textcoords="offset points")
    ax.set(xticks=range(len(labs)), xticklabels=labs, ylim=(0, 1), xlabel="true investor's fields with direct evidence",
           title="full, recall@50, split by deal history left")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(fontsize=7.5, loc="upper left")
    fig.suptitle("Held-out deals (second run, n = 329, no deal-count bonus) by the true investor's coverage", y=1.02)
    save(fig, "coverage_heldout_recall.png")
    return pd.DataFrame(rows, columns=["k", "system", "bucket", "recall"])


def chart_enrichment(d):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    out = {}
    for ax, s in zip(axes, ("full", "rules_only")):
        groups = [("enriched", d.enriched), ("not enriched,\n2+ direct fields", ~d.enriched & (d.n_fields_direct_before >= 2)),
                  ("not enriched,\n0-1 direct fields", ~d.enriched & (d.n_fields_direct_before <= 1))]
        for i, (lab, m) in enumerate(groups):
            b, a = d.loc[m, s + "_before"], d.loc[m, s]
            for j, (v, alpha) in enumerate(((b, 0.45), (a, 1.0))):
                y = (v <= 50).mean()
                ax.bar(i + (j - 0.5) * 0.36, y, 0.34, color=STYLE[s]["color"], alpha=alpha,
                       label=("first run (before)" if j == 0 else "second run (after)") if i == 0 else None, edgecolor="white")
                ax.annotate(f"{y:.0%}", (i + (j - 0.5) * 0.36, y), ha="center", va="bottom", fontsize=8,
                            xytext=(0, 2), textcoords="offset points")
            worse, better = (a > b).sum(), (a < b).sum()
            ax.text(i, -0.2, f"n={m.sum()} deals / {d.loc[m, 'investor_id'].nunique()} inv.\n"
                             f"median rank {b.median():.0f} -> {a.median():.0f}\n{better} better, {worse} worse",
                    ha="center", va="top", fontsize=7.2, transform=ax.get_xaxis_transform())
            out[(s, lab.replace("\n", " "))] = dict(n=int(m.sum()), med_before=b.median(), med_after=a.median(), better=int(better),
                                                     worse=int(worse), r50_before=round((b <= 50).mean(), 3),
                                                     r50_after=round((a <= 50).mean(), 3))
        ax.set(xticks=range(3), xticklabels=[g[0] for g in groups], ylim=(0, 1), title=STYLE[s]["label"])
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
        ax.legend(fontsize=8, loc="upper right")
    axes[0].set_ylabel("held-out recall@50")
    fig.suptitle("Web enrichment and held-out recall@50, by whether the true investor was enriched and its prior coverage\n"
                 "(same 329 deals, no deal-count bonus; ranks beyond 300 counted as 999 for the median)", y=1.04)
    fig.subplots_adjust(bottom=0.28)
    save(fig, "coverage_enrichment_effect.png")
    return out


def casestudy_frame(p):
    g = pd.read_csv(os.path.join(R2, "casestudy_grades.csv"))
    g = g.join(p[["n_fields_direct", "evidence_score", "n_deals", "web_enriched", "cat"]], on="canonical_id")
    g1 = pd.read_csv(os.path.join(R1, "casestudy_grades.csv"))
    return g, g1


def chart_casestudy(g, p):
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4))
    g = g.copy()
    g["b"] = bucket(g.n_fields_direct)
    labs = g.b.cat.categories
    m = g.groupby("b", observed=False).grade.agg(["mean", "size", "sem"]).reindex(labs)
    bars = a.bar(range(len(labs)), m["mean"], color=BLUE, edgecolor="white", yerr=m["sem"], capsize=3,
                 error_kw=dict(ecolor="#999", lw=1))
    for bb, (mu, n) in zip(bars, zip(m["mean"], m["size"])):
        if n:
            a.annotate(f"{mu:.2f}\nn={n}", (bb.get_x() + bb.get_width() / 2, 0.05), ha="center", va="bottom",
                       fontsize=7.5, color="white")
    a.set(xticks=range(len(labs)), xticklabels=labs, ylim=(0, 3), xlabel="provider's fields with direct evidence",
          ylabel="mean blind grade (0-3), +/- 1 s.e.", title="Case-study grade by provider coverage\n(192 graded slot x provider pairs, second run)")
    # right: coverage of what each system proposes
    rows = []
    for s in ["llm_judge", "full", "rules_only", "abl_no_missing_policy"]:
        sub = g[g.proposed_by.str.split("|").apply(lambda x: s in x)]
        rows.append((s, sub.n_fields_direct.mean(), sub.web_enriched.mean(), sub.grade.mean(), len(sub)))
    r = pd.DataFrame(rows, columns=["system", "fields", "enriched", "grade", "n"])
    x = np.arange(len(r))
    bars = b.bar(x, r.fields, color=[STYLE[s]["color"] for s in r.system], edgecolor="white")
    for bb, (f, e, n) in zip(bars, zip(r.fields, r.enriched, r.n)):
        b.annotate(f"{f:.2f}\n{e:.0%} enriched\nn={n}", (bb.get_x() + bb.get_width() / 2, f), ha="center",
                   va="bottom", fontsize=7.2, xytext=(0, 2), textcoords="offset points")
    b.axhline(p.n_fields_direct.mean(), color=GREY, ls=":", lw=1)
    b.text(-0.4, p.n_fields_direct.mean() + 0.12, f"all {len(p):,} providers: {p.n_fields_direct.mean():.2f}", fontsize=7, ha="left", color=GREY)
    b.set(xticks=x, xticklabels=[STYLE[s]["label"].replace(" (SQL pass)", "").replace("no missing-", "no missing-\n") for s in r.system], ylim=(0, 6),
          ylabel="mean fields with direct evidence", title="Coverage of the providers each system puts in its top 10")
    b.tick_params(axis="x", labelsize=8)
    save(fig, "coverage_casestudy.png")
    return m, r


def spearman(x, y):
    return pd.Series(x).rank().corr(pd.Series(y).rank())


def boot_spearman(d, xcol, ycol, n=2000, seed=0):
    """Cluster bootstrap over investors (each investor contributes up to 3 deals)."""
    rng = np.random.default_rng(seed)
    inv = d.investor_id.unique()
    groups = {i: d[d.investor_id == i] for i in inv}
    vals = []
    for _ in range(n):
        s = pd.concat([groups[i] for i in rng.choice(inv, len(inv))])
        vals.append(spearman(s[xcol].values, s[ycol].values))
    return np.percentile(vals, [2.5, 97.5])


def partial_rank_ols(d, s):
    """OLS of log(rank) on coverage, with and without log(1 + deals left) and a DFI-disclosure flag."""
    y = np.log(d[s].values)
    X1 = np.column_stack([np.ones(len(d)), d.n_fields_direct])
    X2 = np.column_stack([X1, np.log1p(d.n_deals_left), (d.source == "dfi_dashboard").astype(float)])
    b1 = np.linalg.lstsq(X1, y, rcond=None)[0]
    b2 = np.linalg.lstsq(X2, y, rcond=None)[0]
    return b1[1], b2[1], b2[2]


def targets(p, d, g):
    """Even-coverage enrichment target list (private CSV), highest priority first.

    1  providers in the held-out or case-study evaluations that the web pass did not research
    2  focus-cohort providers, not researched, with 0-1 fields of direct evidence
    3  focus-cohort providers, not researched, with 2-3 fields (fill sector / ticket / tenor / currency)
    4  outside the focus cohort, with a description or mandate text the LLM extraction never read
    """
    eval_ids = set(d.investor_id) | set(g.canonical_id)
    t = p[~p.web_researched].copy()
    t["in_eval"] = t.index.isin(eval_ids)
    t["missing_fields"] = t.apply(lambda r: ",".join(SHORT[f] for f in SIX if r[f"{SHORT[f]}_status"] != "direct"), axis=1)
    textual = t.has_mandate_text | t.has_research_summary | t.has_description
    t["priority"] = np.select([t.in_eval, t.in_focus_cohort & (t.n_fields_direct <= 1),
                               t.in_focus_cohort & (t.n_fields_direct <= 3), ~t.in_focus_cohort & textual], [1, 2, 3, 4], 0)
    t = t[t.priority > 0].sort_values(["priority", "n_deals", "evidence_score"], ascending=[True, False, True])
    cols = ["priority", "name", "category", "home_market", "in_eval", "in_focus_cohort", "n_deals", "n_fields_direct",
            "evidence_score", "missing_fields", "has_website"]
    t[cols].to_csv(os.path.join(OUT_CSV, "enrichment_targets.csv"))
    return t


def leak_check(d):
    """Crude label-leak check: does a direct-evidence quote of the true investor (desk research, own mandate, interview,
    deck) name the held-out deal's counterparty? The dossier text the LLM read can describe the very deal that was
    held out, which would tie coverage to rank for a reason other than the ranking design."""
    cl = query(EVAL_DB, "select canonical_id, evidence_quote from kb.mandate_clause_current where state = 'observed'"
                        " and source_kind in ('desk_research', 'stated_mandate', 'interview', 'pitchbook')")
    quotes = cl.groupby("canonical_id").evidence_quote.apply(lambda q: " ".join(q.fillna("")).lower())
    stop = {"limited", "company", "private", "investors", "unnamed", "series", "group", "holdings", "energy", "power",
            "solar", "finance", "capital", "international", "corporation", "bank"}
    def hit(r):
        toks = [t for t in __import__("re").findall(r"[A-Za-z]{5,}", str(r.counterparty_name)) if t.lower() not in stop]
        return bool(toks) and toks[0].lower() in quotes.get(r.investor_id, "")
    return d.apply(hit, axis=1)


def main():
    os.makedirs(OUT_CSV, exist_ok=True)
    p = build_profile()
    p.drop(columns=["cat"]).to_csv(os.path.join(OUT_CSV, "provider_coverage.csv"))
    print(os.path.join(OUT_CSV, "provider_coverage.csv"), len(p))
    d = heldout_frame()
    g, g1 = casestudy_frame(p)
    eval_ids = set(d.investor_id) | set(g.canonical_id)

    chart_distribution(p)
    chart_fields(p, eval_ids)
    chart_heatmaps(p)
    chart_sources(p)
    conc = chart_concentration(p)
    rec = chart_heldout(d)
    enr = chart_enrichment(d)
    cs, cs_sys = chart_casestudy(g, p)
    t = targets(p, d, g)

    pd.set_option("display.width", 200, "display.max_columns", 30)
    print("\n== tiers"); print(p.tier.value_counts().reindex(TIER_ORDER))
    print("n_fields_direct", p.n_fields_direct.value_counts().sort_index().to_dict())
    print("n_fields_observed", p.n_fields_observed.value_counts().sort_index().to_dict())
    print("focus cohort tiers"); print(p[p.in_focus_cohort].tier.value_counts().reindex(TIER_ORDER))
    print("\n== field status shares (all)")
    print(pd.DataFrame({SHORT[f]: p[f"{SHORT[f]}_status"].value_counts(normalize=True) for f in SIX}).round(3))
    ev = p[p.index.isin(eval_ids)]
    print("== field status shares (eval providers, n=%d)" % len(ev))
    print(pd.DataFrame({SHORT[f]: ev[f"{SHORT[f]}_status"].value_counts(normalize=True) for f in SIX}).round(3))
    print("\n== by category"); print(p.groupby("cat").agg(n=("name", "size"), direct=("n_fields_direct", "mean"),
          zero_direct=("n_fields_direct", lambda v: (v == 0).mean()), enriched=("web_enriched", "sum"),
          deals=("n_deals", "sum"), ev=("evidence_score", "mean")).sort_values("direct").round(2))
    print("\n== by market"); print(p.groupby("home_market").agg(n=("name", "size"), direct=("n_fields_direct", "mean"),
          zero_direct=("n_fields_direct", lambda v: (v == 0).mean()), enriched=("web_enriched", "sum"),
          focus=("in_focus_cohort", "sum")).sort_values("direct").round(2))
    print("\n== text fields", p[["has_description", "has_mandate_text", "has_website", "has_track_record"]].mean().round(3).to_dict())
    print("deals: providers with >=1", (p.n_deals > 0).sum())
    print("\n== concentration (top1%, top10%, share nonzero, gini)"); [print(k, np.round(v, 3)) for k, v in conc.items()]
    print("\n== held-out recall by bucket"); print(rec.pivot_table(index=["k", "system"], columns="bucket", values="recall", observed=False).round(3))
    d["b"] = bucket(d.n_fields_direct)
    print(d.groupby("b", observed=False).agg(deals=("deal_history_id", "size"), inv=("investor_id", "nunique"),
          enriched=("enriched", "mean"), deals_left=("n_deals_left", "median"), dfi=("source", lambda s: (s == "dfi_dashboard").mean()),
          med_full=("full", "median"), med_rules=("rules_only", "median"), med_pop=("popularity_country", "median")).round(2))
    for s in SYSTEMS:
        rho = spearman(d.n_fields_direct, d[s]); ci = boot_spearman(d, "n_fields_direct", s, n=500)
        rho_e = spearman(d.evidence_score, d[s])
        b1, b2, bd = partial_rank_ols(d, s)
        print(f"{s}: spearman(direct fields, rank) {rho:.2f} [{ci[0]:.2f},{ci[1]:.2f}]; spearman(evidence_score, rank) {rho_e:.2f};"
              f" OLS log-rank per field: raw {b1:.3f}, controlling deals-left+source {b2:.3f} (log1p deals coef {bd:.3f})")
    print("rank vs coverage among investors with no deals left:")
    z = d[d.n_deals_left == 0]
    for s in ("full", "rules_only"):
        print(f"  {s} n={len(z)} spearman {spearman(z.n_fields_direct, z[s]):.2f}")
    d["leak"] = leak_check(d)
    print("\n== possible label leak (counterparty named in a direct-evidence quote):", int(d.leak.sum()), "of", len(d))
    for s in ("full", "rules_only"):
        print(f"  {s} recall@50 leak {(d.loc[d.leak, s] <= 50).mean():.3f} / no leak {(d.loc[~d.leak, s] <= 50).mean():.3f}")
    nl = d[~d.leak]
    print("  spearman(direct fields, full rank) without possible leaks", round(spearman(nl.n_fields_direct, nl.full), 2), "n", len(nl))
    print("  recall@50 full by bucket without leaks", nl.groupby("b", observed=False).full.apply(lambda v: round((v <= 50).mean(), 3)).to_dict(),
          nl.groupby("b", observed=False).size().to_dict())
    print("\n== enrichment effect"); [print(k, v) for k, v in enr.items()]
    print("\n== case study grade by coverage"); print(cs.round(2))
    print(cs_sys.round(2))
    print("spearman(grade, direct fields)", round(spearman(g.n_fields_direct, g.grade), 2), "n", len(g),
          "| enriched mean grade", g.groupby("web_enriched").grade.agg(["mean", "size"]).round(2).to_dict())
    gr = pd.read_csv(os.path.join(R2, "grounding.csv")).join(p[["n_fields_direct"]], on="canonical_id")
    gr["share"] = gr.n_supported / gr.n_claims
    print("\n== grounding share by coverage"); print(gr.groupby([bucket(gr.n_fields_direct), "system"], observed=False).share.agg(["mean", "size"]).round(3))
    rr = pd.read_csv(os.path.join(R2, "restriction_results.csv"))
    rp = p.loc[p.index.isin(rr.canonical_id)]
    print("\n== restriction-test providers", len(rp), "mean direct fields", rp.n_fields_direct.mean().round(2),
          "enriched", rp.web_enriched.sum())
    print("\n== targets by priority"); print(t.groupby("priority").agg(n=("name", "size"), website=("has_website", "sum")))
    for pr in (1, 2, 3):
        tt = t[t.priority == pr]
        print(f"-- priority {pr}: by category", tt.groupby("cat").size().sort_values(ascending=False).to_dict())
        print(f"   by market", tt.groupby("home_market").size().sort_values(ascending=False).to_dict())
        print(f"   fields lacking direct evidence", {SHORT[f]: int((tt[f"{SHORT[f]}_status"] != "direct").sum()) for f in SIX})
    print("focus cohort, not web-researched, 0 direct, by category"); print(
        p[p.in_focus_cohort & ~p.web_researched & (p.n_fields_direct == 0)].groupby("cat").size().sort_values(ascending=False))
    print("web researched by category"); print(p[p.web_researched].groupby("cat").size().sort_values(ascending=False))


if __name__ == "__main__":
    main()
