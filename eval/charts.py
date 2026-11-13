"""Charts for docs/09_evaluation.md and docs/REPORT.md, computed from the result CSVs (no database, no API calls).

  .venv/bin/python eval/charts.py
Reads eval/results/ (second run, after web enrichment) and eval/results_v1_before_enrichment/ (first run).
Writes docs/img/chart_*.png.
"""
import csv, hashlib, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R2 = os.path.join(ROOT, "eval", "results")
R1 = os.path.join(ROOT, "eval", "results_v1_before_enrichment")
OUT = os.path.join(ROOT, "docs", "img")
KS = [5, 10, 20, 50, 100]

# Colour-blind-safe categorical slots (validated reference palette), fixed per system; line style and marker
# give a second encoding so identity never depends on colour alone.
BLUE, ORANGE, AQUA, VIOLET, YELLOW, GREY, LIGHTGREY = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#eda100", "#6b6b66", "#a8a8a2"
STYLE = {
    "full":                  dict(color=BLUE, ls="-", marker="o", label="full pipeline"),
    "full_dealcount_1.6":    dict(color=BLUE, ls="--", marker="D", label="full + deal-count bonus 1.6"),
    "rules_only":            dict(color=AQUA, ls="-", marker="s", label="rules only (SQL pass)"),
    "llm_judge":             dict(color=ORANGE, ls="-", marker="^", label="LLM judge"),
    "abl_no_missing_policy": dict(color=VIOLET, ls=":", marker="v", label="no missing-data policy"),
    "popularity_country":    dict(color=GREY, ls="-.", marker="x", label="most deals in country"),
    "popularity_overall":    dict(color=LIGHTGREY, ls=":", marker="+", label="most deals overall"),
}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e4e4e0", "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.edgecolor": "#888",
                     "figure.dpi": 150, "savefig.bbox": "tight", "legend.frameon": False})


def read(path):
    return list(csv.DictReader(open(path)))


def split_of(i):
    """Same fixed dev/test halves as eval/heldout.py."""
    return "dev" if int(hashlib.md5(i.encode()).hexdigest(), 16) % 2 == 0 else "test"


def recall(rows, system, ks=KS, keep=lambda r: True):
    rs = [r for r in rows if r["system"] == system and keep(r)]
    ranks = [int(r["rank"]) if r["rank"] else None for r in rs]
    return [sum(1 for x in ranks if x and x <= k) / len(ranks) for k in ks], len(ranks)


def bar_labels(ax, bars, fmt="{:.0%}", size=8):
    for b in bars:
        ax.annotate(fmt.format(b.get_height()), (b.get_x() + b.get_width() / 2, b.get_height()),
                    ha="center", va="bottom", fontsize=size, color="#333", xytext=(0, 2), textcoords="offset points")


def save(fig, name):
    p = os.path.join(OUT, name)
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    print(p)


ranks2, ranks1 = read(os.path.join(R2, "heldout_ranks.csv")), read(os.path.join(R1, "heldout_ranks.csv"))


def chart_recall():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [3, 2]})
    for s in ["popularity_overall", "popularity_country", "rules_only", "abl_no_missing_policy", "full"]:
        y, n = recall(ranks2, s)
        a.plot(KS, y, lw=2, ms=6, **STYLE[s])
    a.set(xscale="log", xticks=KS, xticklabels=KS, ylim=(0, 0.8), xlabel="k (rank cut-off)",
          ylabel="share of deals with the true investor in the top k",
          title="Held-out deals, second run (n = 329)\nranking without the deal-count bonus")
    a.legend(loc="upper left", fontsize=8)
    judge_ids = {r["deal_history_id"] for r in ranks1 if r["system"] == "llm_judge"}
    for s in ["rules_only", "full", "llm_judge"]:
        y, n = recall(ranks1, s, keep=lambda r: r["deal_history_id"] in judge_ids)
        b.plot(KS, y, lw=2, ms=6, **STYLE[s])
    b.set(xscale="log", xticks=KS, xticklabels=KS, ylim=(0, 0.8), xlabel="k (rank cut-off)",
          title=f"LLM-judge subset, first run only (n = {len(judge_ids)})\nthe judge ranks only the top 20")
    b.legend(loc="upper left", fontsize=8)
    for ax in (a, b):
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    save(fig, "chart_recall_heldout.png")


def chart_dealcount():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 4.2))
    dev = lambda r: split_of(r["deal_history_id"]) == "dev"
    test = lambda r: split_of(r["deal_history_id"]) == "test"
    ws = [0, 0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
    for k, col, mk in ((5, VIOLET, "v"), (10, BLUE, "o"), (20, AQUA, "s"), (50, GREY, "x")):
        ys, n = [], 0
        for w in ws:
            y, n = recall(ranks2, "full" if w == 0 else f"full_dealcount_{w}", [k], dev)
            ys.append(y[0])
        a.plot(range(len(ws)), ys, color=col, marker=mk, lw=2, label=f"top {k}")
    a.set(xticks=range(len(ws)), xticklabels=[str(w) for w in ws], xlabel="deal-count weight (0 = no bonus)",
          ylabel="recall", ylim=(0, 0.7), title=f"Dev half (n = {n}): weight sweep")
    a.axvline(ws.index(1.6), color="#999", lw=1, ls="--")
    a.annotate("chosen: 1.6", (ws.index(1.6), 0.58), ha="center", fontsize=8, color="#555")
    a.legend(fontsize=8, loc="lower left", bbox_to_anchor=(0.0, 0.70), ncol=4)
    systems = ["popularity_country", "rules_only", "full", "full_dealcount_1.6"]
    width = 0.2
    ks = [5, 10, 20, 50]
    for i, s in enumerate(systems):
        y, n = recall(ranks2, s, ks, test)
        st = STYLE[s]
        bars = b.bar([j + (i - 1.5) * width for j in range(len(ks))], y, width * 0.92, color=st["color"],
                     hatch="//" if s == "full_dealcount_1.6" else None, edgecolor="white", label=st["label"])
        bar_labels(b, bars, size=6.5)
    b.set(xticks=range(len(ks)), xticklabels=[f"top {k}" for k in ks], ylim=(0, 0.7),
          title=f"Untouched test half (n = {n}), run once at 1.6")
    b.legend(fontsize=8, loc="upper left")
    for ax in (a, b):
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    save(fig, "chart_dealcount.png")


def chart_missing():
    fig, ax = plt.subplots(figsize=(7, 3.8))
    labels, vals, ns = [], [], []
    for run, rows in (("first run", ranks1), ("second run", ranks2)):
        for s in ("full", "abl_no_missing_policy"):
            v = Counter(r["target_verdict"] for r in rows if r["system"] == s and r["target_verdict"])
            judged = sum(v.values())
            labels.append(f"{run}\n{STYLE[s]['label']}")
            vals.append(v["ineligible"] / judged)
            ns.append((v["ineligible"], judged))
    cols = [BLUE, VIOLET, BLUE, VIOLET]
    bars = ax.bar(range(4), vals, 0.6, color=cols, edgecolor="white")
    for b, (k, n) in zip(bars, ns):
        ax.annotate(f"{k} of {n}", (b.get_x() + b.get_width() / 2, b.get_height()), ha="center", va="bottom",
                    fontsize=9, xytext=(0, 2), textcoords="offset points")
    ax.set(xticks=range(4), xticklabels=labels, ylim=(0, 0.45), ylabel="true investors judged ineligible",
           title="Missing data as an assumption vs as a rejection\n(held-out deals; true investors the solver judged, top 300)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.tick_params(axis="x", labelsize=8)
    save(fig, "chart_missing_policy.png")


def chart_restrictions():
    rows = read(os.path.join(R2, "restriction_results.csv"))
    viol = [r for r in rows if r["kind"] == "violating"]
    ctrl = [r for r in rows if r["kind"] == "control"]
    jv = [r[f"judge_verdict_{i}"] for r in viol for i in range(3)]
    jc = [r[f"judge_verdict_{i}"] for r in ctrl for i in range(3)]
    data = {
        "Z3 solver": (sum(r["solver_verdict_strict"] == "ineligible" for r in viol) / len(viol),
                      sum(r["solver_verdict_strict"] == "eligible" for r in ctrl) / len(ctrl)),
        "SQL pass": (sum(r["sql_flags_conflict"] == "True" for r in viol) / len(viol),
                     sum(r["sql_flags_conflict"] == "False" for r in ctrl) / len(ctrl)),
        "LLM judge\n(3 answers each)": (jv.count("ineligible") / len(jv), jc.count("eligible") / len(jc)),
    }
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    w = 0.36
    for j, (lab, col, hatch) in enumerate((("violating deals rejected", BLUE, None), ("control deals accepted", AQUA, "//"))):
        bars = ax.bar([i + (j - 0.5) * w for i in range(3)], [v[j] for v in data.values()], w * 0.92, color=col,
                      hatch=hatch, edgecolor="white", label=lab)
        bar_labels(ax, bars, "{:.1%}")
    ax.set(xticks=range(3), xticklabels=list(data), ylim=(0.8, 1.04), ylabel="share",
           title=f"Restriction stress test, second run: {len({r['clause_id'] for r in rows})} restrictions,"
                 f" {len(ctrl)} control and {len(viol)} violating deals")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(fontsize=8, loc="lower left")
    save(fig, "chart_restrictions.png")


def chart_consistency():
    rows = read(os.path.join(R2, "consistency.csv"))
    def mean(s, comp, col):
        v = [float(r[col]) for r in rows if r["system"] == s and r["comparison"].startswith(comp)]
        return sum(v) / len(v), len(v)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), sharey=True)
    for ax, (col, title) in zip(axes, (("top10_jaccard", "Top-10 overlap (Jaccard)"), ("verdict_agreement", "Same verdict per provider"))):
        w = 0.36
        for j, s in enumerate(("full", "llm_judge")):
            ys = [mean(s, c, col)[0] for c in ("rerun", "paraphrase")]
            bars = ax.bar([i + (j - 0.5) * w for i in range(2)], ys, w * 0.92, color=STYLE[s]["color"],
                          hatch="//" if s == "llm_judge" else None, edgecolor="white", label=STYLE[s]["label"])
            bar_labels(ax, bars, "{:.2f}")
        ax.set(xticks=range(2), xticklabels=["rerun (3 comparisons)", "paraphrase (9 comparisons)"], ylim=(0, 1.1), title=title)
    axes[0].legend(fontsize=8, loc="lower left")
    fig.suptitle("Consistency, second run: 3 data-room briefs, first two slots each", fontsize=11, y=1.03)
    save(fig, "chart_consistency.png")


def chart_casestudy():
    systems = ["rules_only", "full", "abl_no_missing_policy", "llm_judge"]
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    for ax, col, title in zip(axes, ("precision@10", "ndcg@10"), ("Precision@10 (grade 2 or 3)", "nDCG@10")):
        w = 0.36
        for j, (run, path) in enumerate((("first run", R1), ("second run", R2))):
            rows = read(os.path.join(path, "casestudy_metrics.csv"))
            ys = []
            for s in systems:
                v = [float(r[col]) for r in rows if r["system"] == s]
                ys.append(sum(v) / len(v))
            bars = ax.bar([i + (j - 0.5) * w for i in range(len(systems))], ys, w * 0.92, color=[STYLE[s]["color"] for s in systems],
                          alpha=0.45 if j == 0 else 1.0, edgecolor="white", label=run)
            bar_labels(ax, bars, "{:.2f}")
        ax.set(xticks=range(len(systems)), xticklabels=[STYLE[s]["label"].replace(" (SQL pass)", "").replace(" missing-data", "\nmissing-data") for s in systems],
               ylim=(0, 1.0), title=title)
        ax.tick_params(axis="x", labelsize=8)
    fig.suptitle("Blind-graded data-room case studies (n = 11 slots, 7 data rooms; model grader, 0 to 3)\n"
                 "pale bar = first run (before enrichment), solid bar = second run (after enrichment, deal-count bonus 1.6)", fontsize=10, y=1.08)
    save(fig, "chart_casestudy.png")


def chart_grounding():
    fig, ax = plt.subplots(figsize=(8, 3.8))
    groups, w = [], 0.2
    x = 0
    ticks, labels = [], []
    for metric in ("claims supported", "rationales fully supported"):
        for j, (run, path) in enumerate((("first run", R1), ("second run", R2))):
            rows = read(os.path.join(path, "grounding.csv"))
            for i, s in enumerate(("full", "llm_judge")):
                rs = [r for r in rows if r["system"] == s]
                if metric == "claims supported":
                    v = sum(int(r["n_supported"]) for r in rs) / sum(int(r["n_claims"]) for r in rs)
                else:
                    v = sum(r["n_claims"] == r["n_supported"] for r in rs) / len(rs)
                pos = x + (j * 2 + i - 1.5) * w
                b = ax.bar([pos], [v], w * 0.92, color=STYLE[s]["color"], alpha=0.45 if j == 0 else 1.0,
                           hatch="//" if s == "llm_judge" else None, edgecolor="white",
                           label=f"{STYLE[s]['label']}, {run}" if metric == "claims supported" else None)
                bar_labels(ax, b)
        ticks.append(x); labels.append(metric); x += 1
    ax.set(xticks=ticks, xticklabels=labels, ylim=(0, 1.12), ylabel="share",
           title="Grounding of written rationales (88 per system per run; model grader)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(fontsize=7, loc="lower right", ncol=2)
    save(fig, "chart_grounding.png")


def chart_enrichment():
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.2
    for j, s in enumerate(("rules_only", "full")):
        for i, (run, rows) in enumerate((("first run", ranks1), ("second run", ranks2))):
            y, n = recall(rows, s)
            bars = ax.bar([k + (j * 2 + i - 1.5) * w for k in range(len(KS))], y, w * 0.92, color=STYLE[s]["color"],
                          alpha=0.45 if i == 0 else 1.0, edgecolor="white", label=f"{STYLE[s]['label']}, {run}")
            bar_labels(ax, bars)
    ax.set(xticks=range(len(KS)), xticklabels=[f"top {k}" for k in KS], ylim=(0, 0.85), ylabel="recall",
           title="Held-out deals before and after web enrichment (n = 329; no deal-count bonus)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(fontsize=8, loc="upper left")
    save(fig, "chart_enrichment.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (chart_recall, chart_dealcount, chart_missing, chart_restrictions, chart_consistency, chart_casestudy,
              chart_grounding, chart_enrichment):
        f()
