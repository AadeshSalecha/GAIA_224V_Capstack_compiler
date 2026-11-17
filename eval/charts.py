"""Charts for docs/09_evaluation.md and docs/REPORT.md, computed from the result CSVs (no database, no API calls).

  .venv/bin/python eval/charts.py
Reads eval/results/. Writes docs/img/chart_*.png. The case-study and grounding charts need the GPT-graded files
(eval/gpt_grading.py score); they are skipped until those exist.
"""
import csv, hashlib, os
from collections import Counter
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
R2 = os.path.join(ROOT, "eval", "results")
OUT = os.path.join(ROOT, "docs", "img")
KS = [5, 10, 20, 50, 100]

# Colour-blind-safe categorical slots (validated reference palette), fixed per system; line style and marker
# give a second encoding so identity never depends on colour alone.
BLUE, ORANGE, AQUA, VIOLET, YELLOW, GREY, LIGHTGREY = "#2a78d6", "#eb6834", "#1baf7a", "#6250d6", "#eda100", "#6b6b66", "#a8a8a2"
MAGENTA, TEAL = "#b0306a", "#0b7285"
STYLE = {
    "full":                  dict(color="#5f57db", ls="-", marker="o", label="SatIR@300 → VERDICT"),
    "full_dealcount_0.05":   dict(color="#5f57db", ls="--", marker="D", label="SatIR@300 → VERDICT, deal-count prior 0.05"),
    "rag":                   dict(color="#ae9204", ls="-", marker="P", label="Embed@100 → LLM"),
    "llm_web":               dict(color="#8a3928", ls="-", marker="*", label="LLM + web"),
    "agent":                 dict(color="#a63092", ls="-", marker="h", label="LLM agent (SQL + web)"),
    "rules_only":            dict(color="#00969a", ls="-", marker="s", label="SatIR only"),
    "llm_judge":             dict(color="#d9534f", ls="-", marker="^", label="SatIR@20 → LLM"),
    "abl_no_missing_policy": dict(color="#a9a3ec", ls=":", marker="v", label="no missing-data policy"),
    "popularity_country":    dict(color="#7a7a75", ls="-.", marker="x", label="deal-count lookup"),
    "popularity_overall":    dict(color="#b0b0aa", ls=":", marker="+", label="overall deal-count lookup"),
}
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": "#e4e4e0", "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.edgecolor": "#222222",
                     "axes.linewidth": 1.3, "axes.labelweight": "bold", "axes.titleweight": "bold",
                     "xtick.major.width": 1.3, "ytick.major.width": 1.3,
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
    for ax in fig.axes:                       # bold tick labels, as in the paper's figures
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontweight("bold")
    p = os.path.join(OUT, name)
    fig.savefig(p, facecolor="white")
    plt.close(fig)
    print(p)


ranks = read(os.path.join(R2, "heldout_ranks.csv"))
LLM_SYSTEMS = ["llm_judge", "rag", "llm_web", "agent"]


def chart_recall():
    fig, (a, b) = plt.subplots(1, 2, figsize=(11.5, 4.4), gridspec_kw={"width_ratios": [3, 3]})
    n = 0
    for s in ["popularity_overall", "popularity_country", "rules_only", "full"]:      # ablations: see the appendix tables
        y, n = recall(ranks, s)
        a.plot(KS, y, lw=2, ms=6, **STYLE[s])
    a.set(xscale="log", xticks=KS, xticklabels=KS, ylim=(0, 1), xlabel="k (rank cut-off)",
          ylabel="share of deals with the true investor in the top k", title=f"All held-out deals (n = {n})")
    a.legend(loc="upper left", fontsize=7.5)
    # the deals every LLM baseline answered
    common = None
    for s in LLM_SYSTEMS:
        ids = {r["deal_history_id"] for r in ranks if r["system"] == s}
        common = ids if common is None else common & ids
    for s in ["popularity_country", "rules_only", "full"] + LLM_SYSTEMS:
        y, n = recall(ranks, s, keep=lambda r: r["deal_history_id"] in common)
        b.plot(KS, y, lw=2, ms=6, **STYLE[s])
    b.set(xscale="log", xticks=KS, xticklabels=KS, ylim=(0, 1), xlabel="k (rank cut-off)",
          title=f"The {n} deals every LLM baseline answered\n(LLM baselines return at most 20 to 25 providers)")
    b.legend(loc="lower right", fontsize=7, ncol=2)
    for ax in (a, b):
        ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    save(fig, "chart_recall_heldout.png")


def chart_dealcount():
    fig, ax = plt.subplots(figsize=(7, 4))
    ws = [0.05, 0.1, 0.2, 0.4, 0.8, 1.6, 3.2]
    n = 0
    for k, col, mk in ((5, VIOLET, "v"), (10, BLUE, "o"), (20, AQUA, "s"), (50, GREY, "x")):
        ys = []
        for w in ws:
            y, n = recall(ranks, f"full_dealcount_{w}", [k])
            ys.append(y[0])
        ax.plot(range(len(ws)), ys, color=col, marker=mk, lw=2, label=f"top {k}")
    ax.set(xticks=range(len(ws)), xticklabels=[str(w) for w in ws], xlabel="deal-count weight", ylabel="recall", ylim=(0, 0.85),
           title=f"Held-out recall as the deal-count bonus grows (n = {n})")
    ax.axvline(ws.index(1.6), color="#999", lw=1, ls="--")
    ax.annotate("default: 1.6", (ws.index(1.6), 0.79), ha="center", fontsize=8, color="#555")
    ax.legend(fontsize=8, loc="upper left", ncol=4)
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    save(fig, "chart_dealcount.png")


def chart_missing():
    fig, ax = plt.subplots(figsize=(5.5, 3.8))
    vals, ns = [], []
    for s in ("full", "abl_no_missing_policy"):
        v = Counter(r["target_verdict"] for r in ranks if r["system"] == s and r["target_verdict"])
        judged = sum(v.values())
        vals.append(v["ineligible"] / judged); ns.append((v["ineligible"], judged))
    bars = ax.bar(range(2), vals, 0.55, color=[BLUE, VIOLET], edgecolor="white")
    for b, (k, n) in zip(bars, ns):
        ax.annotate(f"{k} of {n}", (b.get_x() + b.get_width() / 2, b.get_height()), ha="center", va="bottom",
                    fontsize=9, xytext=(0, 2), textcoords="offset points")
    ax.set(xticks=range(2), xticklabels=["missing data is an assumption\n(full pipeline)", "missing data is a rejection\n(ablation)"],
           ylim=(0, max(vals) * 1.3 + 0.05), ylabel="true investors judged ineligible",
           title="True investors of held-out deals that the solver judged")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.tick_params(axis="x", labelsize=8)
    save(fig, "chart_missing_policy.png")


def chart_restrictions():
    rows = read(os.path.join(R2, "restriction_results.csv"))
    viol = [r for r in rows if r["kind"] == "violating"]
    ctrl = [r for r in rows if r["kind"] == "control"]
    jv = [r["judge_verdict_0"] for r in viol]
    jc = [r["judge_verdict_0"] for r in ctrl]
    data = {
        "Z3 solver": (sum(r["solver_verdict_strict"] == "ineligible" for r in viol) / len(viol),
                      sum(r["solver_verdict_strict"] == "eligible" for r in ctrl) / len(ctrl)),
        "SQL pass": (sum(r["sql_flags_conflict"] == "True" for r in viol) / len(viol),
                     sum(r["sql_flags_conflict"] == "False" for r in ctrl) / len(ctrl)),
        "LLM judge\n(one answer per deal)": (jv.count("ineligible") / len(jv), jc.count("eligible") / len(jc)),
    }
    fig, ax = plt.subplots(figsize=(7.5, 3.8))
    w = 0.36
    for j, (lab, col, hatch) in enumerate((("violating deals rejected", BLUE, None), ("control deals accepted", AQUA, "//"))):
        bars = ax.bar([i + (j - 0.5) * w for i in range(3)], [v[j] for v in data.values()], w * 0.92, color=col,
                      hatch=hatch, edgecolor="white", label=lab)
        bar_labels(ax, bars, "{:.1%}")
    ax.set(xticks=range(3), xticklabels=list(data), ylim=(0.7, 1.06), ylabel="share",
           title=f"Restriction stress test: {len({r['clause_id'] for r in rows})} restrictions,"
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
    fig.suptitle("Consistency: 3 data-room briefs, first two slots each", fontsize=11, y=1.03)
    save(fig, "chart_consistency.png")


CS_SYSTEMS = ["rules_only", "full", "llm_judge", "rag", "llm_web", "agent"]
XLABEL = {"full": "SatIR@300\n→ VERDICT", "rules_only": "SatIR\nonly", "llm_judge": "SatIR@20\n→ LLM", "rag": "Embed@100\n→ LLM",
          "llm_web": "LLM +\nweb", "agent": "LLM agent\n(SQL + web)"}


def chart_casestudy():
    path = os.path.join(R2, "gpt_casestudy_metrics.csv")
    if not os.path.exists(path):
        print("skipped chart_casestudy: no", os.path.relpath(path, ROOT)); return
    rows = read(path)
    systems = [s for s in CS_SYSTEMS if any(r["system"] == s for r in rows)]
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, col, title in zip(axes, ("precision@10", "ndcg@10"), ("Precision@10 (grade 2 or 3)", "nDCG@10")):
        ys = []
        for s in systems:
            v = [float(r[col]) for r in rows if r["system"] == s]
            ys.append(sum(v) / len(v))
        bars = ax.bar(range(len(systems)), ys, 0.7, color=[STYLE[s]["color"] for s in systems], edgecolor="white")
        bar_labels(ax, bars, "{:.2f}")
        ax.set(xticks=range(len(systems)), ylim=(0, 1.0), title=title,
               xticklabels=[XLABEL.get(s, STYLE[s]["label"]) for s in systems])
        ax.tick_params(axis="x", labelsize=7)
    n = len({(r["dataroom"], r["slot"]) for r in rows})
    fig.suptitle(f"Blind-graded data-room case studies (n = {n} slots; GPT grader, 0 to 3)", fontsize=10, y=1.02)
    save(fig, "chart_casestudy.png")


def chart_grounding():
    path = os.path.join(R2, "gpt_grounding.csv")
    if not os.path.exists(path):
        print("skipped chart_grounding: no", os.path.relpath(path, ROOT)); return
    rows = read(path)
    systems = [s for s in ["full"] + LLM_SYSTEMS if any(r["system"] == s for r in rows)]
    fig, ax = plt.subplots(figsize=(8, 3.8))
    w = 0.8 / len(systems)
    for i, s in enumerate(systems):
        rs = [r for r in rows if r["system"] == s]
        ys = [sum(int(r["n_supported"]) for r in rs) / max(sum(int(r["n_claims"]) for r in rs), 1),
              sum(r["n_claims"] == r["n_supported"] for r in rs) / len(rs)]
        bars = ax.bar([x + (i - (len(systems) - 1) / 2) * w for x in range(2)], ys, w * 0.92, color=STYLE[s]["color"],
                      edgecolor="white", label=STYLE[s]["label"])
        bar_labels(ax, bars)
    ax.set(xticks=range(2), xticklabels=["claims supported", "rationales fully supported"], ylim=(0, 1.12), ylabel="share",
           title="Grounding of written rationales (GPT grader)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1.0))
    ax.legend(fontsize=7, loc="lower right", ncol=2)
    save(fig, "chart_grounding.png")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for f in (chart_recall, chart_dealcount, chart_missing, chart_restrictions, chart_consistency, chart_casestudy, chart_grounding):
        f()
