"""Figures for the course paper (docs/REPORT_224V.md), built at their printed size for a two-column layout.

  .venv/bin/python eval/paper_figures.py

Reads eval/results/ only (no database, no API). Writes docs/img/paper_*.pdf (for LaTeX) and .png (for the Markdown).
Every estimate on n <= 161 items carries a 95% bootstrap interval (2,000 resamples, fixed seed).

Colours: one fixed colour and marker per system, from the palette of an earlier project of ours, darkened where needed so
that the series stay apart under colour-vision deficiency and on white; identity never rests on colour alone (markers,
direct labels). Ours is violet #5f57db with a filled marker and the heaviest line; the deal-count lookups are greys.
"""
import csv, os
from collections import defaultdict
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
RES = os.path.join(ROOT, "eval", "results")
OUT = os.path.join(ROOT, "docs", "img")
RNG = np.random.default_rng(224)
NBOOT = 2000
SINGLE, DOUBLE = 3.3, 7.0                    # inches: one column, full width
INK, MUTED, HILITE = "#222222", "#6b6b66", "#BEADFA"

# system -> (name, colour, marker, filled)
SYS = {
    "full":               ("SatIR@300 → VERDICT", "#5f57db", "o", True),
    "llm_judge":          ("SatIR@20 → LLM", "#d9534f", "D", False),
    "rules_only":         ("SatIR only", "#00969a", "s", False),
    "agent":              ("LLM agent (SQL + web)", "#a63092", "h", False),
    "llm_web":            ("LLM + web", "#8a3928", "*", False),
    "rag":                ("Embed@100 → LLM", "#ae9204", "P", False),
    "popularity_country": ("Deal-count lookup", "#7a7a75", "x", False),
    "popularity_overall": ("Overall deal-count lookup", "#b0b0aa", "+", False),
}
ROW_ORDER = ["full", "llm_judge", "rules_only", "agent", "llm_web", "rag"]

plt.rcParams.update({     # bold labels and ticks, heavier axes: the look of our earlier project's figures
    "font.family": "DejaVu Sans", "font.size": 7.5, "axes.titlesize": 8, "axes.labelsize": 7.5,
    "axes.labelweight": "bold", "axes.titleweight": "bold",
    "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
    "axes.spines.top": False, "axes.spines.right": False, "axes.edgecolor": INK, "axes.linewidth": 1.1,
    "axes.grid": True, "grid.color": "#e6e6e6", "grid.linewidth": 0.5, "axes.axisbelow": True,
    "xtick.major.width": 1.1, "ytick.major.width": 1.1, "xtick.major.size": 3.5, "ytick.major.size": 3.5,
    "xtick.color": INK, "ytick.color": INK,
    "text.color": INK, "axes.labelcolor": INK, "legend.frameon": False,
    "savefig.dpi": 300, "savefig.bbox": "tight", "savefig.pad_inches": 0.02, "pdf.fonttype": 42,
})


def read(name):
    return list(csv.DictReader(open(os.path.join(RES, name))))


def boot_ci(values, stat=np.mean):
    v = np.asarray(values, dtype=float)
    idx = RNG.integers(0, len(v), size=(NBOOT, len(v)))
    s = np.array([stat(v[i]) for i in idx])
    return float(stat(v)), float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))


def ratio_ci(num, den):
    """Cluster bootstrap of sum(num) / sum(den) over items."""
    num, den = np.asarray(num, float), np.asarray(den, float)
    idx = RNG.integers(0, len(num), size=(NBOOT, len(num)))
    s = num[idx].sum(1) / den[idx].sum(1)
    return float(num.sum() / den.sum()), float(np.percentile(s, 2.5)), float(np.percentile(s, 97.5))


def mstyle(key, size=4.2):
    name, col, mk, filled = SYS[key]
    return dict(marker=mk, ms=size + (0.8 if key == "full" else 0), mec=col, mew=0.9,
                mfc=col if filled else "white", color=col)


def bold_ticks(fig):
    for ax in fig.axes:
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontweight("bold")


def save(fig, name):
    bold_ticks(fig)
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), facecolor="white")
    plt.close(fig)
    print(os.path.join(OUT, name + ".png"))


# ---------------------------------------------------------------- data
ranks = read("heldout_ranks.csv")
RANK = defaultdict(dict)                          # system -> deal -> rank (None = not found)
for r in ranks:
    RANK[r["system"]][r["deal_history_id"]] = int(r["rank"]) if r["rank"] else None


def hits(system, deals, k):
    return [1.0 if (RANK[system].get(d) or 10 ** 9) <= k else 0.0 for d in deals]


# ---------------------------------------------------------------- Fig 3: held-out recall@k
def fig_recall():
    deals = sorted(RANK["full"])
    ks = [5, 10, 20, 50, 100]
    fig, ax = plt.subplots(figsize=(SINGLE, 2.35))
    for key, ribbon in (("popularity_overall", False), ("popularity_country", False), ("rules_only", True), ("full", True)):
        name, col, mk, _ = SYS[key]
        est = [boot_ci(hits(key, deals, k)) for k in ks]
        y = [e[0] for e in est]
        if ribbon:
            ax.fill_between(ks, [e[1] for e in est], [e[2] for e in est], color=col, alpha=0.16, lw=0)
        ls = {"popularity_overall": ":", "popularity_country": "-."}.get(key, "-")
        ax.plot(ks, y, ls=ls, lw=1.9 if key == "full" else 1.1, zorder=4 if key == "full" else 3, **mstyle(key))
        dy = {"full": 0.0, "rules_only": -0.035, "popularity_country": 0.0, "popularity_overall": 0.035}[key]
        ax.annotate(name if key != "popularity_overall" else "Overall lookup", (ks[-1], y[-1] + dy), xytext=(5, 0),
                    textcoords="offset points", va="center", fontsize=6.8, color=col,
                    fontweight="bold" if key == "full" else "normal")
    ax.set_xscale("log")
    ax.set_xticks(ks); ax.set_xticklabels([str(k) for k in ks]); ax.minorticks_off()
    ax.set_ylim(0, 1); ax.set_xlim(4.5, 105)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel(r"rank cut-off $k$")
    ax.set_ylabel(r"recall@$k$ (true investor in top $k$)")
    save(fig, "paper_fig3_recall")


# ---------------------------------------------------------------- Fig 4: against the LLM baselines
def fig_vs_llm():
    fig, axes = plt.subplots(1, 3, figsize=(DOUBLE, 2.5), sharey=True, gridspec_kw={"wspace": 0.42})
    ypos = {k: -i for i, k in enumerate(ROW_ORDER)}
    for ax in axes:
        ax.axhspan(-0.45, 0.45, color=HILITE, alpha=0.28, lw=0, zorder=0)
        ax.grid(axis="y", visible=False)
    # (a) recall@10, each baseline against ours on the baseline's own deals
    a = axes[0]
    for key in ROW_ORDER:
        deals = sorted(d for d in RANK[key])
        y = ypos[key]
        m, lo, hi = boot_ci(hits(key, deals, 10))
        if key != "full":
            mo = np.mean(hits("full", deals, 10))
            a.plot([m, mo], [y, y], color="#c8c8c4", lw=1.6, zorder=1, solid_capstyle="round")
            a.plot([mo], [y], ls="none", zorder=3, alpha=0.55, **mstyle("full", 3.6))
        a.plot([lo, hi], [y, y], color=SYS[key][1], lw=1.0, zorder=2)
        a.plot([m], [y], ls="none", zorder=4, **mstyle(key))
        a.annotate(f"n={len(deals)}", (1.02, y), xycoords=("axes fraction", "data"), ha="left", va="center",
                   fontsize=6.2, color=MUTED, annotation_clip=False)
    a.set_xlim(0, 1.0); a.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    a.set_title("(a) Recall@10, same deals", loc="left")
    a.set_xlabel("recall@10")
    # (b) graded nDCG@10: held-out (15 shared deals) and data rooms (11 slots)
    b = axes[1]
    hg = read("gpt_heldout_graded.csv")
    by = defaultdict(dict)
    for r in hg:
        by[r["system"]][r["deal_history_id"]] = float(r["ndcg@10"])
    common = set.intersection(*(set(by[k]) for k in ROW_ORDER))
    cs = read("gpt_casestudy_metrics.csv")
    for key in ROW_ORDER:
        y = ypos[key]
        m, lo, hi = boot_ci([by[key][d] for d in sorted(common)])
        b.plot([lo, hi], [y + 0.14] * 2, color=SYS[key][1], lw=1.0)
        b.plot([m], [y + 0.14], ls="none", **mstyle(key))
        vals = [float(r["ndcg@10"]) for r in cs if r["system"] == key]
        m2, lo2, hi2 = boot_ci(vals)
        b.plot([lo2, hi2], [y - 0.14] * 2, color=SYS[key][1], lw=1.0, alpha=0.7)
        b.plot([m2], [y - 0.14], ls="none", marker="s", ms=3.6, mec=SYS[key][1], mfc=SYS[key][1] if key == "full" else "white",
               mew=0.9, alpha=0.9)
    b.set_xlim(0.3, 1.0)
    b.set_title("(b) Graded plausibility", loc="left")
    b.set_xlabel("nDCG@10")
    # (c) grounding: share of claims supported, contradicted claims annotated
    c = axes[2]
    gr = read("gpt_grounding.csv")
    for key in ROW_ORDER:
        y = ypos[key]
        rows = [r for r in gr if r["system"] == key]
        if not rows:
            c.annotate("no written rationale", (0.47, y), va="center", fontsize=6.4, color=MUTED, style="italic")
            continue
        m, lo, hi = ratio_ci([int(r["n_supported"]) for r in rows], [int(r["n_claims"]) for r in rows])
        contra = sum(int(r["n_contradicted"]) for r in rows)
        c.plot([lo, hi], [y, y], color=SYS[key][1], lw=1.0)
        c.plot([m], [y], ls="none", **mstyle(key))
        c.annotate(f"{contra} contra-\ndicted", (1.03, y), xycoords=("axes fraction", "data"), ha="left", va="center",
                   fontsize=6.2, linespacing=0.9, annotation_clip=False,
                   color=INK if contra == 0 else MUTED, fontweight="bold" if contra == 0 else "normal")
    c.set_xlim(0.4, 1.0); c.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0, decimals=0))
    c.set_title("(c) Rationale grounding", loc="left")
    c.set_xlabel("claims supported")
    a.set_yticks([ypos[k] for k in ROW_ORDER])
    a.set_yticklabels([SYS[k][0] for k in ROW_ORDER])
    for lab, k in zip(a.get_yticklabels(), ROW_ORDER):
        lab.set_color(SYS[k][1]); lab.set_fontweight("bold" if k == "full" else "normal")
    a.set_ylim(-len(ROW_ORDER) + 0.5, 0.5)
    for ax in axes:
        ax.tick_params(axis="y", length=0)
    save(fig, "paper_fig4_vs_llm")


# ---------------------------------------------------------------- Appendix A1: deal-count prior
def fig_dealcount():
    ws = [0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
    deals = sorted(RANK["full"])
    ramp = {5: "#a9a3ec", 10: "#5f57db", 20: "#2d2780"}
    fig, ax = plt.subplots(figsize=(SINGLE, 2.2))
    x = np.arange(len(ws))
    for k, col in ramp.items():
        est = [boot_ci(hits(f"full_dealcount_{w}", deals, k)) for w in ws]
        ax.fill_between(x, [e[1] for e in est], [e[2] for e in est], color=col, alpha=0.13, lw=0)
        ax.plot(x, [e[0] for e in est], color=col, lw=1.4, marker="o", ms=3)
        ax.annotate(f"top {k}", (x[-1], est[-1][0]), xytext=(5, 0), textcoords="offset points", va="center",
                    fontsize=6.8, color=col)
    ax.axvline(ws.index(1.6), color=MUTED, lw=0.7)
    ax.annotate("default 1.6", (ws.index(1.6), 0.97), xytext=(-3, 0), textcoords="offset points", ha="right",
                va="top", fontsize=6.5, color=MUTED)
    ax.set_xticks(x); ax.set_xticklabels([f"{w:g}" for w in ws])
    ax.set_ylim(0, 1); ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.set_xlabel("deal-count prior weight")
    ax.set_ylabel("recall (161 held-out deals)")
    save(fig, "paper_figA1_dealcount")


# ---------------------------------------------------------------- Fig 5: restrictions and consistency, ours vs the LLM
def fig_reliability():
    fig, (a, b) = plt.subplots(1, 2, figsize=(DOUBLE, 1.9), gridspec_kw={"width_ratios": [1.25, 1], "wspace": 0.75})
    # (a) restriction stress test: outcome shares, correct segment in the system colour
    rr = read("restriction_results.csv")
    col = {"full": "solver_verdict_strict", "llm_judge": "judge_verdict_0"}
    rows = [("full", "violating"), ("llm_judge", "violating"), ("full", "control"), ("llm_judge", "control")]
    for i, (key, kind) in enumerate(rows):
        y = -i - (0.5 if kind == "control" else 0)
        vals = [r[col[key]] for r in rr if r["kind"] == kind]
        n = len(vals)
        right = "ineligible" if kind == "violating" else "eligible"
        wrong = "eligible" if kind == "violating" else "ineligible"
        segs = [(vals.count(right) / n, SYS[key][1], None, vals.count(right)),
                (vals.count("inconclusive") / n, "white", "////", vals.count("inconclusive")),
                (vals.count(wrong) / n, INK, None, vals.count(wrong))]
        left = 0
        for w, c, hatch, k in segs:
            if w:
                a.barh(y, w, left=left, height=0.62, color=c, edgecolor=SYS[key][1], hatch=hatch, lw=0.8)
                if k and c != "white":
                    a.annotate(str(k), (left + w / 2, y), ha="center", va="center", fontsize=6.6, fontweight="bold",
                               color="white")
            left += w
        inc = vals.count("inconclusive")
        a.annotate(f"{inc} inconclusive" if inc else "all correct", (1.02, y), xycoords=("axes fraction", "data"),
                   ha="left", va="center", fontsize=6.4, color=SYS[key][1] if inc else MUTED, annotation_clip=False)
        a.annotate(f"{SYS[key][0]}", (-0.02, y), xycoords=("axes fraction", "data"), ha="right", va="center",
                   fontsize=6.8, fontweight="bold", color=SYS[key][1], annotation_clip=False)
    for y, lab in ((-0.5, f"violating deals (n={sum(r['kind'] == 'violating' for r in rr)}): should be rejected"),
                   (-3.0, f"controls (n={sum(r['kind'] == 'control' for r in rr)}): should be accepted")):
        a.annotate(lab, (0, y + 0.95), fontsize=6.6, color=MUTED, annotation_clip=False)
    a.set_xlim(0, 1); a.set_yticks([]); a.set_ylim(-4.0, 0.9)
    a.xaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    a.grid(axis="y", visible=False)
    a.set_xlabel("share of deals   (solid: correct   hatched: inconclusive)")
    a.set_title("(a) Restriction stress test", loc="left", pad=12)
    # (b) consistency on identical input: one dot per comparison
    cons = read("consistency.csv")
    metrics = [("top10_jaccard", "same top 10\n(Jaccard)"), ("verdict_agreement", "same verdict\nper provider")]
    for j, (m, lab) in enumerate(metrics):
        for key, off in (("full", 0.18), ("llm_judge", -0.18)):
            v = [float(r[m]) for r in cons if r["system"] == key]
            ys = -j + off + RNG.uniform(-0.06, 0.06, len(v))
            b.plot(v, ys, ls="none", alpha=0.85, **mstyle(key, 3.6))
            b.plot([np.mean(v)] * 2, [-j + off - 0.13, -j + off + 0.13], color=SYS[key][1], lw=1.6)
    b.set_yticks([0, -1]); b.set_yticklabels([lab for _, lab in metrics])
    b.set_ylim(-1.5, 0.5); b.set_xlim(0.6, 1.03)
    b.grid(axis="y", visible=False); b.tick_params(axis="y", length=0)
    b.set_xlabel("agreement between two runs")
    b.set_title("(b) Consistency on identical input", loc="left", pad=12)
    from matplotlib.lines import Line2D
    b.legend(handles=[Line2D([], [], ls="none", **mstyle(k, 3.6), label=SYS[k][0]) for k in ("full", "llm_judge")],
             loc="upper left", bbox_to_anchor=(0.0, -0.32), ncol=2, fontsize=6.5, handletextpad=0.2, columnspacing=1.0)
    save(fig, "paper_fig5_reliability")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    fig_recall(); fig_vs_llm(); fig_reliability(); fig_dealcount()
