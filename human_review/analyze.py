"""Analyze a complete locked human-review export; never fill missing ratings.

Outputs rationale-level descriptive metrics and a publication-ready two-panel
figure. Briefs, rather than individual rationales, are the analysis units.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import csv
import hashlib
import json
from pathlib import Path
import random
import statistics

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_STUDY = ROOT / "data/private/human_review"
SUPPORT = {"yes", "no", "not_assessable"}
UNCERTAINTY = {"clear", "partial", "poor", "not_applicable"}
COMPACT_STUDY_ID = "human-rationale-224v-compact-v2"


def is_compact(manifest):
    return manifest.get("study_id") == COMPACT_STUDY_ID and manifest.get("protocol_version") == "2.0"


def mean(values):
    values = [value for value in values if value is not None]
    return statistics.mean(values) if values else None


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()


def load_study(directory):
    directory = Path(directory)
    reviewer = json.loads((directory / "reviewer.json").read_text())
    manifest = json.loads((directory / "manifest.json").read_text())
    protocol = json.loads((directory / "protocol.json").read_text())
    actual = hashlib.sha256(canonical(reviewer)).hexdigest()
    if actual != manifest["reviewer_sha256"]:
        raise ValueError("Reviewer payload no longer matches its frozen manifest")
    if set(manifest["items"]) != {item["id"] for item in reviewer["items"]}:
        raise ValueError("Reviewer and manifest item sets differ")
    if not (reviewer["study"]["source_hash"] == manifest["source_hash"] == protocol["source_hash"]):
        raise ValueError("Frozen study source hashes differ")
    return reviewer, manifest, protocol


def validate_export(export, reviewer, manifest):
    if export.get("locked") is not True or not export.get("finalized_at"):
        raise ValueError("Ratings are not finalized and locked; no human-results graph will be produced")
    study = export.get("study") or {}
    identity = export.get("study_id") or study.get("id")
    source_hash = export.get("source_hash") or study.get("source_hash")
    version = export.get("protocol_version") or study.get("protocol_version")
    if identity != manifest["study_id"] or source_hash != manifest["source_hash"] or version != manifest["protocol_version"]:
        raise ValueError("Export does not match this frozen study identity, source hash and protocol")
    ratings = export.get("ratings")
    if not isinstance(ratings, dict) or set(ratings) != set(manifest["items"]):
        raise ValueError("Export must contain exactly one complete rating for every frozen review display")
    compact = is_compact(manifest)
    for identity, row in ratings.items():
        if not isinstance(row, dict):
            raise ValueError("A rating is not an object")
        usefulness = row.get("usefulness")
        if type(usefulness) is not int or not 0 <= usefulness <= 3:
            raise ValueError("Usefulness must be an integer from 0 to 3")
        if row.get("fully_supported") not in SUPPORT:
            raise ValueError("A required categorical rating is absent or invalid")
        if not compact and (row.get("contradiction") not in SUPPORT or row.get("uncertainty") not in UNCERTAINTY):
            raise ValueError("A required v1 categorical rating is absent or invalid")
        if row.get("evidence_opened") is not True:
            raise ValueError("Every item requires opening the archived source evidence before completion")
        if not compact and row["fully_supported"] == "yes" and row["contradiction"] == "yes":
            raise ValueError("A fully supported rationale cannot also contain an explicit contradiction")
        if not isinstance(row.get("notes", ""), str):
            raise ValueError("Rating notes must be text")
    return ratings


def summarize(export, reviewer, manifest, bootstrap=0):
    ratings = validate_export(export, reviewer, manifest)
    compact = is_compact(manifest)
    if compact and bootstrap:
        raise ValueError("The compact four-brief spot-check is descriptive only; confidence intervals are not produced")
    groups = defaultdict(lambda: defaultdict(list))
    names = {item["id"]: item["brief_name"] for item in reviewer["items"]}
    for identity, meta in manifest["items"].items():
        if meta["repeat_of"] is None:
            groups[meta["method"]][(meta["brief"], meta["slot"])].append((identity, ratings[identity]))
    methods = []
    for method, label in manifest["method_labels"].items():
        slots = []
        for (brief, slot), rows in sorted(groups[method].items()):
            support = [row["fully_supported"] == "yes" for _, row in rows if row["fully_supported"] != "not_assessable"]
            slot_summary = {
                "brief": brief, "brief_name": names[rows[0][0]], "slot": slot,
                "usefulness": mean(row["usefulness"] for _, row in rows),
                "fully_supported_share": mean(support),
                "unique_count": len(rows), "assessable_count": len(support),
                "not_assessable_count": len(rows) - len(support),
            }
            if not compact:
                slot_summary.update({"contradiction_count": sum(row["contradiction"] == "yes" for _, row in rows),
                                     "contradiction_not_assessable_count": sum(row["contradiction"] == "not_assessable" for _, row in rows)})
            slots.append(slot_summary)
        briefs = []
        for brief in sorted({slot["brief"] for slot in slots}):
            rows = [slot for slot in slots if slot["brief"] == brief]
            brief_summary = {
                "brief": brief, "brief_name": rows[0]["brief_name"],
                "usefulness": mean(slot["usefulness"] for slot in rows),
                "fully_supported_share": mean(slot["fully_supported_share"] for slot in rows),
                "slot_count": len(rows),
                "assessable_slot_count": sum(slot["fully_supported_share"] is not None for slot in rows),
                "unique_count": sum(slot["unique_count"] for slot in rows),
                "assessable_count": sum(slot["assessable_count"] for slot in rows),
                "not_assessable_count": sum(slot["not_assessable_count"] for slot in rows),
            }
            if not compact:
                brief_summary["contradiction_count"] = sum(slot["contradiction_count"] for slot in rows)
            briefs.append(brief_summary)
        original_ratings = [row for rows in groups[method].values() for _, row in rows]
        method_summary = {
            "method": method, "label": label, "n_unique": len(original_ratings),
            "mean_usefulness": mean(brief["usefulness"] for brief in briefs),
            "fully_supported_share": mean(brief["fully_supported_share"] for brief in briefs),
            "brief_count": len(briefs),
            "assessable_brief_count": sum(brief["fully_supported_share"] is not None for brief in briefs),
            "assessable_count": sum(brief["assessable_count"] for brief in briefs),
            "not_assessable_count": sum(brief["not_assessable_count"] for brief in briefs),
            "briefs": briefs, "slots": slots,
        }
        if not compact:
            method_summary.update({
                "contradiction_count": sum(row["contradiction"] == "yes" for row in original_ratings),
                "contradiction_not_assessable_count": sum(row["contradiction"] == "not_assessable" for row in original_ratings),
                "uncertainty_counts": dict(Counter(row["uncertainty"] for row in original_ratings)),
            })
        methods.append(method_summary)
    repeats = [(ratings[identity], ratings[meta["repeat_of"]]) for identity, meta in manifest["items"].items() if meta["repeat_of"]]
    fields = ["usefulness", "fully_supported", "contradiction", "uncertainty"]
    repeat_summary = None if compact else {
        "pairs": len(repeats),
        "exact_agreement_count": {field: sum(a[field] == b[field] for a, b in repeats) for field in fields},
        "all_fields_agreement_count": sum(all(a[field] == b[field] for field in fields) for a, b in repeats),
        "mean_usefulness_absolute_difference": mean(abs(a["usefulness"] - b["usefulness"]) for a, b in repeats),
        "interpretation": "Descriptive within-reviewer repeat consistency only; six pairs are not inter-rater validation.",
    }
    comparisons = []
    baseline = methods[0]
    for other in methods[1:]:
        for metric in ["usefulness", "fully_supported_share"]:
            other_values = {brief["brief"]: brief[metric] for brief in other["briefs"]}
            paired = [{"brief": brief["brief"], "difference": brief[metric] - other_values[brief["brief"]]}
                      for brief in baseline["briefs"] if brief[metric] is not None and other_values[brief["brief"]] is not None]
            comparison = {"method_a": baseline["method"], "method_b": other["method"], "metric": metric,
                          "paired_briefs": len(paired), "mean_paired_difference": mean(row["difference"] for row in paired), "brief_differences": paired}
            if bootstrap and paired:
                rng = random.Random(224)
                values = sorted(mean(rng.choice(paired)["difference"] for _ in paired) for _ in range(bootstrap))
                comparison["exploratory_paired_bootstrap_95_interval"] = [values[int(.025 * (len(values) - 1))], values[int(.975 * (len(values) - 1))]]
                comparison["bootstrap_unit"] = "Entire paired brief; each draw retains all methods and financing slots"
            comparisons.append(comparison)
    result = {
        "study_id": manifest["study_id"], "source_hash": manifest["source_hash"],
        "protocol_version": manifest["protocol_version"], "locked": True,
        "finalized_at": export["finalized_at"], "review_displays": len(ratings),
        "unique_rationales": sum(method["n_unique"] for method in methods),
        "methods": methods, "paired_comparisons": comparisons,
        "analysis_note": "Exploratory convenience-preserving spot-check: one completed-item case retained, three other briefs randomly selected without reading outcomes. Four paired briefs, one item per method and brief; briefs equally weighted. Not-assessable source support is excluded and counted. No hidden repeats, contradiction or uncertainty ratings collected; do not infer them. No confidence intervals, significance claims or extrapolation. Rationale-level support differs from claim-level support; this is not ranking validation." if compact else "Items averaged within slot, slots within brief, seven briefs equally weighted. Not-assessable source-support ratings are excluded from support denominators and counted. Repeat displays excluded. Rationale-level support is not claim-level support. Small single-author audit is exploratory, not a ranking or independent validation study.",
    }
    if not compact:
        result["repeats"] = repeat_summary
    return result


def plot(summary, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "svg.fonttype": "none", "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.3), constrained_layout=True)
    colors = ["#8C1515", "#2166AC", "#0A5E56"]
    markers = ["o", "s", "D"]
    labels = ["SatIR → VERDICT", "SatIR → LLM", "SQL + web agent"]
    panels = [("usefulness", "mean_usefulness", "Usefulness", "Score (0–3)", (-.1, 3.15)),
              ("fully_supported_share", "fully_supported_share", "Fully supported rationales", "Share of assessable rationales", (-.035, 1.05))]
    for axis, (brief_key, mean_key, title, ylabel, limits) in zip(axes, panels):
        for i, method in enumerate(summary["methods"]):
            values = [brief[brief_key] for brief in method["briefs"] if brief[brief_key] is not None]
            offsets = [(j - (len(values) - 1) / 2) * .035 for j in range(len(values))]
            axis.scatter([i + offset for offset in offsets], values, s=49, marker=markers[i], facecolor="white", edgecolor=colors[i], linewidth=1.6, zorder=3)
            if method[mean_key] is not None:
                axis.plot([i - .22, i + .22], [method[mean_key]] * 2, color=colors[i], lw=4, solid_capstyle="round", zorder=4)
        denominators = [f"{label}\nn={method['n_unique']} unique" if brief_key == "usefulness" else
                        f"{label}\n{method['assessable_count']} assessed; {method['not_assessable_count']} N/A\n{method['assessable_brief_count']}/{method['brief_count']} briefs assessable"
                        for label, method in zip(labels, summary["methods"])]
        axis.set(title=title, ylabel=ylabel, ylim=limits, xticks=range(3), xticklabels=denominators, xlim=(-.5, 2.5))
        axis.grid(axis="y", color="#DDE3E5", linewidth=.7, zorder=0)
        axis.tick_params(axis="x", labelsize=10)
    axes[0].set_yticks([0, 1, 2, 3])
    axes[1].yaxis.set_major_formatter(PercentFormatter(1))
    compact = summary["study_id"] == COMPACT_STUDY_ID
    fig.suptitle("Human rationale spot-check · single author, method identities masked" if compact else "Human rationale audit · single author, method identities masked", fontsize=15, fontweight="bold")
    caption = "Four paired briefs; 12 unique rationales; descriptive only. N/A support is excluded from its denominator, never counted as unsupported." if compact else "Seven original briefs; six repeat displays excluded. N/A support is excluded from its denominator, never counted as unsupported."
    fig.supxlabel("Markers: brief-level values · Thick marks: equally weighted brief means\n" + caption, fontsize=9)
    for suffix in ["svg", "pdf", "png"]:
        fig.savefig(output / f"human_review.{suffix}", dpi=220, facecolor="white")
    plt.close(fig)


def analyze(ratings_path, study_dir=None, output=None, bootstrap=0, charts=True):
    export = json.loads(Path(ratings_path).read_text())
    identity = export.get("study_id") or (export.get("study") or {}).get("id")
    study_dir = Path(study_dir) if study_dir else DEFAULT_STUDY / "compact" if identity == COMPACT_STUDY_ID else DEFAULT_STUDY
    reviewer, manifest, _ = load_study(study_dir)
    summary = summarize(export, reviewer, manifest, bootstrap)
    output = Path(output or Path(study_dir) / "results")
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    columns = ["method", "label", "brief", "brief_name", "usefulness", "fully_supported_share", "slot_count", "assessable_slot_count", "unique_count", "assessable_count", "not_assessable_count"]
    if not is_compact(manifest):
        columns.append("contradiction_count")
    with (output / "brief_metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for method in summary["methods"]:
            for brief in method["briefs"]:
                writer.writerow({"method": method["method"], "label": method["label"], **brief})
    if charts:
        plot(summary, output)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ratings", type=Path, help="Complete locked export from the private review app")
    parser.add_argument("--study-dir", type=Path, help="Defaults to the matching v1 or compact-v2 packet based on export study ID")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--bootstrap", type=int, default=0, help="Optional paired brief-cluster replicates (exploratory)")
    parser.add_argument("--no-charts", action="store_true")
    args = parser.parse_args()
    if args.bootstrap < 0 or args.bootstrap > 100000:
        parser.error("--bootstrap must be 0–100000")
    try:
        summary = analyze(args.ratings, args.study_dir, args.output, args.bootstrap, not args.no_charts)
    except (ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Review not scored: {error}\n")
    keys = ["label", "mean_usefulness", "fully_supported_share", "assessable_count", "not_assessable_count"]
    if "repeats" in summary:
        keys.append("contradiction_count")
    printed = {"study_id": summary["study_id"], "unique_rationales": summary["unique_rationales"],
               "methods": [{key: method[key] for key in keys} for method in summary["methods"]]}
    if "repeats" in summary:
        printed["repeats"] = summary["repeats"]
    print(json.dumps(printed, ensure_ascii=False, indent=2))
