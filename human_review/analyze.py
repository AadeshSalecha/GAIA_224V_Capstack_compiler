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
PREFERENCE_STUDY_ID = "human-rationale-preference-v3"


def is_compact(manifest):
    return manifest.get("study_id") == COMPACT_STUDY_ID and manifest.get("protocol_version") == "2.0"


def is_preference(manifest):
    return manifest.get("study_id") == PREFERENCE_STUDY_ID and manifest.get("protocol_version") == "3.0"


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
    if is_preference(manifest):
        for row in ratings.values():
            validate_preference_row(row)
        return ratings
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


def validate_preference_row(row):
    if not isinstance(row, dict):
        raise ValueError("A preference decision is not an object")
    if type(row.get("skipped")) is not bool or type(row.get("none_useful")) is not bool:
        raise ValueError("Preference decisions need explicit skipped and none_useful flags")
    if not isinstance(row.get("notes", ""), str):
        raise ValueError("Preference notes must be text")
    ranking = row.get("ranking")
    if row["skipped"]:
        if ranking is not None or row["none_useful"]:
            raise ValueError("A skipped triplet must have null ranking and none_useful false")
        return
    if not isinstance(ranking, list) or not 1 <= len(ranking) <= 3:
        raise ValueError("Rank all three options, allow ties, or explicitly skip")
    if any(not isinstance(tier, list) or not tier for tier in ranking):
        raise ValueError("Ranking tiers must be nonempty lists")
    flat = [letter for tier in ranking for letter in tier]
    if len(flat) != 3 or any(type(letter) is not str for letter in flat) or set(flat) != {"A", "B", "C"}:
        raise ValueError("Every ranking must contain A, B and C exactly once")


def preference_scores(ranking):
    """Tie-split first-choice credit and average occupied ordinal positions."""
    out, position = {}, 1
    for tier_number, tier in enumerate(ranking):
        average_rank = (position + position + len(tier) - 1) / 2
        for letter in tier:
            out[letter] = {"first_choice_share": 1 / len(tier) if tier_number == 0 else 0,
                           "mean_rank": average_rank}
        position += len(tier)
    return out


def summarize_preference(export, reviewer, manifest):
    ratings = validate_export(export, reviewer, manifest)
    methods = manifest["method_labels"]
    names = {item["id"]: item["brief_name"] for item in reviewer["items"]}
    slot_items = defaultdict(list)
    scores = {}
    for identity, meta in manifest["items"].items():
        if set(meta["options"]) != {"A", "B", "C"} or set(meta["options"].values()) != set(methods):
            raise ValueError("Private option map must be a permutation of the three methods")
        slot_items[(meta["brief"], meta["slot"])].append(identity)
        if not ratings[identity]["skipped"]:
            scores[identity] = {meta["options"][letter]: values for letter, values in preference_scores(ratings[identity]["ranking"]).items()}
    method_summaries = []
    for method, label in methods.items():
        slots = []
        for (brief, slot), identities in sorted(slot_items.items()):
            ranked = [identity for identity in identities if identity in scores]
            slots.append({
                "brief_id": brief, "brief_name": names[identities[0]], "slot": slot,
                "first_choice_share": mean(scores[identity][method]["first_choice_share"] for identity in ranked),
                "mean_rank": mean(scores[identity][method]["mean_rank"] for identity in ranked),
                "total_count": len(identities), "ranked_count": len(ranked), "skipped_count": len(identities) - len(ranked),
            })
        briefs = []
        for brief in sorted({meta["brief"] for meta in manifest["items"].values()}):
            rows = [slot for slot in slots if slot["brief_id"] == brief]
            briefs.append({
                "brief_id": brief, "brief_name": rows[0]["brief_name"],
                "first_choice_share": mean(slot["first_choice_share"] for slot in rows),
                "mean_rank": mean(slot["mean_rank"] for slot in rows),
                "total_count": sum(slot["total_count"] for slot in rows),
                "ranked_count": sum(slot["ranked_count"] for slot in rows),
                "skipped_count": sum(slot["skipped_count"] for slot in rows),
                "slots": [{key: value for key, value in slot.items() if key not in {"brief_id", "brief_name"}} for slot in rows],
            })
        method_summaries.append({
            "method": method, "label": label, "n_comparisons": len(scores),
            "first_choice_share": mean(brief["first_choice_share"] for brief in briefs),
            "mean_rank": mean(brief["mean_rank"] for brief in briefs),
            "ranked_brief_count": sum(brief["ranked_count"] > 0 for brief in briefs),
            "ranked_slot_count": sum(slot["ranked_count"] > 0 for slot in slots),
            "briefs": briefs,
        })
    counts = {"total": len(ratings), "ranked": len(scores), "skipped": len(ratings) - len(scores),
              "none_useful": sum(not row["skipped"] and row["none_useful"] for row in ratings.values()),
              "tied": sum(not row["skipped"] and any(len(tier) > 1 for tier in row["ranking"]) for row in ratings.values()),
              "all_tied": sum(not row["skipped"] and len(row["ranking"]) == 1 for row in ratings.values())}
    comparisons = []
    baseline = method_summaries[0]
    for other in method_summaries[1:]:
        by_brief = {brief["brief_id"]: brief for brief in other["briefs"]}
        for metric in ["first_choice_share", "mean_rank"]:
            paired = [{"brief_id": brief["brief_id"], "difference": brief[metric] - by_brief[brief["brief_id"]][metric]}
                      for brief in baseline["briefs"] if brief[metric] is not None and by_brief[brief["brief_id"]][metric] is not None]
            comparisons.append({"method_a": baseline["method"], "method_b": other["method"], "metric": metric,
                                "paired_briefs": len(paired), "mean_paired_difference": mean(row["difference"] for row in paired), "brief_differences": paired})
    return {
        "study_id": manifest["study_id"], "source_hash": manifest["source_hash"], "protocol_version": "3.0",
        "locked": True, "finalized_at": export["finalized_at"], "review_displays": len(ratings),
        "unique_triplets": len(ratings), "rationales_compared": 3 * len(ratings),
        "study": reviewer["study"],
        "counts": counts, "methods": method_summaries, "paired_comparisons": comparisons,
        "limitations": ["Single author; writing style may partially reveal method identity.", "Only same-provider overlaps in the three original top-eight lists; not the full provider pool.", "Original writers had different source information; preference is not factual-support or provider-ranking validation.", "Descriptive paired-brief summaries only, no confidence intervals or significance claims."],
        "analysis_note": "Single-author, identity-masked rationale preference for the same provider, opportunity and financing slot. Tie-split first-choice credit and average tied positions; provider triplets averaged within slot, slots within original brief, then assessable briefs equally. Skips excluded with coverage shown, never counted as losses. None-useful is an independent flag. Shared-top-eight cohort only; descriptive preference, no confidence intervals, factual-support or full-provider-ranking inference.",
    }


def summarize(export, reviewer, manifest, bootstrap=0):
    if is_preference(manifest):
        if bootstrap:
            raise ValueError("The single-author preference study is descriptive only; confidence intervals are not produced")
        return summarize_preference(export, reviewer, manifest)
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
    if summary["study_id"] == PREFERENCE_STUDY_ID:
        return plot_preference(summary, output)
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


def plot_preference(summary, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12, "svg.fonttype": "none", "axes.spines.top": False, "axes.spines.right": False})
    fig, axes = plt.subplots(1, 2, figsize=(12, 5.5), constrained_layout=True)
    colors, markers = ["#8C1515", "#2166AC", "#0A5E56"], ["o", "s", "D"]
    labels = ["SatIR → VERDICT", "SatIR → LLM", "SQL + web agent"]
    panels = [("first_choice_share", "First-choice preference", "Tie-split first-choice share", (-.035, 1.05)),
              ("mean_rank", "Preference rank", "Mean rank (1 = best)", (3.12, .88))]
    for axis, (metric, title, ylabel, limits) in zip(axes, panels):
        for method_index, method in enumerate(summary["methods"]):
            rows = method["briefs"]
            for brief_index, brief in enumerate(rows):
                if brief[metric] is not None:
                    offset = (brief_index - (len(rows) - 1) / 2) * .035
                    axis.scatter(method_index + offset, brief[metric], s=49, marker=markers[method_index],
                                 facecolor="white", edgecolor=colors[method_index], linewidth=1.6, zorder=3)
            if method[metric] is not None:
                axis.plot([method_index - .22, method_index + .22], [method[metric]] * 2,
                          color=colors[method_index], lw=4, solid_capstyle="round", zorder=4)
        denominators = [f"{label}\n{method['n_comparisons']} ranked triplets\n{method['ranked_brief_count']}/{len(method['briefs'])} briefs assessable"
                        for label, method in zip(labels, summary["methods"])]
        axis.set(title=title, ylabel=ylabel, ylim=limits, xticks=range(3), xticklabels=denominators, xlim=(-.5, 2.5))
        axis.grid(axis="y", color="#DDE3E5", linewidth=.7, zorder=0)
        axis.tick_params(axis="x", labelsize=10)
        if not summary["counts"]["ranked"]:
            axis.text(.5, .5, "All triplets skipped\nNo preference estimate", transform=axis.transAxes, ha="center", va="center", color="#555555")
    axes[0].yaxis.set_major_formatter(PercentFormatter(1))
    axes[1].set_yticks([1, 2, 3])
    fig.suptitle("Three-way rationale preference · single author, method identities masked", fontsize=15, fontweight="bold")
    counts = summary["counts"]
    caption = (f"{counts['ranked']}/{counts['total']} triplets ranked; {counts['skipped']} skipped; {counts['tied']} tied; {counts['none_useful']} flagged none useful. "
               "Markers: paired brief means; thick marks: equally weighted brief means.\n"
               "Providers averaged within financing slot, slots within brief. Skips excluded; ties split first-choice credit. Descriptive preference, not factual validation.")
    fig.supxlabel(caption, fontsize=9)
    for suffix in ["svg", "pdf", "png"]:
        fig.savefig(output / f"human_preference.{suffix}", dpi=220, facecolor="white")
    plt.close(fig)


def analyze(ratings_path, study_dir=None, output=None, bootstrap=0, charts=True):
    export = json.loads(Path(ratings_path).read_text())
    identity = export.get("study_id") or (export.get("study") or {}).get("id")
    if study_dir:
        study_dir = Path(study_dir)
    elif identity == PREFERENCE_STUDY_ID:
        study_dir = DEFAULT_STUDY / "preference"
    elif identity == COMPACT_STUDY_ID:
        study_dir = DEFAULT_STUDY / "compact"
    else:
        study_dir = DEFAULT_STUDY
    reviewer, manifest, _ = load_study(study_dir)
    summary = summarize(export, reviewer, manifest, bootstrap)
    output = Path(output or Path(study_dir) / "results")
    output.mkdir(parents=True, exist_ok=True)
    (output / "results.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n")
    if is_preference(manifest):
        columns = ["method", "label", "brief_id", "brief_name", "first_choice_share", "mean_rank", "total_count", "ranked_count", "skipped_count"]
    else:
        columns = ["method", "label", "brief", "brief_name", "usefulness", "fully_supported_share", "slot_count", "assessable_slot_count", "unique_count", "assessable_count", "not_assessable_count"]
    if not is_compact(manifest) and not is_preference(manifest):
        columns.append("contradiction_count")
    with (output / "brief_metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for method in summary["methods"]:
            for brief in method["briefs"]:
                writer.writerow({"method": method["method"], "label": method["label"], **{key: value for key, value in brief.items() if key != "slots"}})
    if charts:
        plot(summary, output)
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ratings", type=Path, help="Complete locked export from the private review app")
    parser.add_argument("--study-dir", type=Path, help="Defaults to the matching v1, compact-v2 or preference-v3 packet based on export study ID")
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
    keys = ["label", "first_choice_share", "mean_rank", "n_comparisons", "ranked_brief_count", "ranked_slot_count"] if summary["study_id"] == PREFERENCE_STUDY_ID else ["label", "mean_usefulness", "fully_supported_share", "assessable_count", "not_assessable_count"]
    if "repeats" in summary:
        keys.append("contradiction_count")
    printed = {"study_id": summary["study_id"],
               "methods": [{key: method[key] for key in keys} for method in summary["methods"]]}
    if "counts" in summary:
        printed["counts"] = summary["counts"]
    else:
        printed["unique_rationales"] = summary["unique_rationales"]
    if "repeats" in summary:
        printed["repeats"] = summary["repeats"]
    print(json.dumps(printed, ensure_ascii=False, indent=2))
