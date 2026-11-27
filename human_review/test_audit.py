"""Synthetic analysis checks. These ratings are never written as human data."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from human_review.analyze import analyze, preference_scores, summarize, validate_export
from human_review.prepare import DEFAULT_OUTPUT, PREFERENCE_SOURCE_COMMIT, prepare_compact, prepare_preference, source_file


def synthetic_study():
    items, mapping, ratings = [], {}, {}
    for method in ["m1", "m2", "m3"]:
        for brief, slots in [("case-a", ["s1", "s2"]), ("case-b", ["s1"])]:
            for slot in slots:
                for number in range(2):
                    identity = f"{method}-{brief}-{slot}-{number}"
                    items.append({"id": identity, "brief_name": brief})
                    mapping[identity] = {"method": method, "brief": brief, "slot": slot, "repeat_of": None}
                    ratings[identity] = {"usefulness": 0 if brief == "case-a" else 3,
                                         "fully_supported": "no" if brief == "case-a" else "yes",
                                         "contradiction": "no", "uncertainty": "clear", "notes": "Synthetic fixture", "evidence_opened": True}
    original = "m1-case-b-s1-0"
    mapping["repeat"] = {**mapping[original], "repeat_of": original}
    items.append({"id": "repeat", "brief_name": "case-b"})
    ratings["repeat"] = {**ratings[original], "usefulness": 0}
    reviewer = {"study": {"id": "synthetic"}, "items": items}
    manifest = {"study_id": "synthetic", "source_hash": "fixture", "protocol_version": "1.0",
                "method_labels": {"m1": "Synthetic one", "m2": "Synthetic two", "m3": "Synthetic three"}, "items": mapping}
    export = {"study_id": "synthetic", "source_hash": "fixture", "protocol_version": "1.0", "locked": True,
              "finalized_at": "synthetic-test-only", "ratings": ratings}
    return reviewer, manifest, export


class AuditAnalysisTests(unittest.TestCase):
    def test_averages_briefs_equally_and_excludes_repeat(self):
        reviewer, manifest, export = synthetic_study()
        result = summarize(export, reviewer, manifest)
        for method in result["methods"]:
            self.assertEqual(method["mean_usefulness"], 1.5)
            self.assertEqual(method["fully_supported_share"], .5)
            self.assertEqual(method["n_unique"], 6)
        self.assertEqual(result["repeats"]["pairs"], 1)
        self.assertEqual(result["repeats"]["exact_agreement_count"]["usefulness"], 0)

    def test_not_assessable_never_becomes_unsupported(self):
        reviewer, manifest, export = synthetic_study()
        for identity, meta in manifest["items"].items():
            if meta["method"] == "m1" and meta["brief"] == "case-a":
                export["ratings"][identity]["fully_supported"] = "not_assessable"
        method = summarize(export, reviewer, manifest)["methods"][0]
        self.assertEqual(method["fully_supported_share"], 1)
        self.assertEqual(method["assessable_count"], 2)
        self.assertEqual(method["not_assessable_count"], 4)
        self.assertEqual(method["assessable_brief_count"], 1)

    def test_blocks_unlocked_incomplete_wrong_source_and_inconsistent(self):
        reviewer, manifest, baseline = synthetic_study()
        mutations = [
            lambda data: data.update(locked=False),
            lambda data: data["ratings"].pop("repeat"),
            lambda data: data.update(source_hash="wrong"),
            lambda data: data["ratings"]["repeat"].update(evidence_opened=False),
            lambda data: data["ratings"]["repeat"].update(usefulness=True),
            lambda data: data["ratings"]["repeat"].update(fully_supported="yes", contradiction="yes"),
        ]
        for mutate in mutations:
            export = copy.deepcopy(baseline)
            mutate(export)
            with self.assertRaises(ValueError):
                validate_export(export, reviewer, manifest)

    def test_paired_differences_use_matching_briefs(self):
        reviewer, manifest, export = synthetic_study()
        result = summarize(export, reviewer, manifest, bootstrap=100)
        for comparison in result["paired_comparisons"]:
            self.assertEqual(comparison["mean_paired_difference"], 0)
            self.assertEqual(comparison["exploratory_paired_bootstrap_95_interval"], [0, 0])


def synthetic_compact():
    items, mapping, ratings = [], {}, {}
    for method in ["m1", "m2", "m3"]:
        for number in range(4):
            identity = f"{method}-case-{number}"
            items.append({"id": identity, "brief_name": f"Synthetic case {number}"})
            mapping[identity] = {"method": method, "brief": f"case-{number}", "slot": "s1", "rank": 2, "repeat_of": None}
            support = ["yes", "yes", "no", "not_assessable"][number] if method == "m1" else "no" if method == "m2" else "not_assessable"
            ratings[identity] = {"usefulness": number, "fully_supported": support, "notes": "Synthetic fixture", "evidence_opened": True}
    study = {"id": "human-rationale-224v-compact-v2", "source_hash": "synthetic-compact", "protocol_version": "2.0"}
    reviewer = {"study": study, "items": items}
    manifest = {"study_id": study["id"], "source_hash": study["source_hash"], "protocol_version": "2.0",
                "method_labels": {"m1": "Synthetic one", "m2": "Synthetic two", "m3": "Synthetic three"}, "items": mapping}
    export = {"study": study, "locked": True, "finalized_at": "synthetic-test-only", "ratings": ratings}
    return reviewer, manifest, export


class CompactAuditTests(unittest.TestCase):
    def test_cli_analysis_auto_selects_compact_and_omits_unmeasured_csv_fields(self):
        reviewer, manifest, export = synthetic_compact()
        with tempfile.TemporaryDirectory(prefix="synthetic-human-audit-") as temporary:
            base = Path(temporary)
            exported = base / "synthetic-export.json"
            exported.write_text(json.dumps(export))
            with patch("human_review.analyze.load_study", return_value=(reviewer, manifest, {})) as load:
                result = analyze(exported, output=base / "results", charts=False)
                load.assert_called_once_with(DEFAULT_OUTPUT / "compact")
            self.assertEqual(result["unique_rationales"], 12)
            header = (base / "results/brief_metrics.csv").read_text().splitlines()[0]
            self.assertNotIn("contradiction", header)
            self.assertNotIn("uncertainty", header)
            self.assertFalse((base / "results/human_review.png").exists())

    def test_two_ratings_only_and_no_unmeasured_results(self):
        reviewer, manifest, export = synthetic_compact()
        result = summarize(export, reviewer, manifest)
        self.assertEqual(result["unique_rationales"], 12)
        self.assertNotIn("repeats", result)
        for method in result["methods"]:
            self.assertEqual(method["n_unique"], 4)
            self.assertEqual(method["brief_count"], 4)
            self.assertEqual(method["mean_usefulness"], 1.5)
            self.assertNotIn("contradiction_count", method)
            self.assertNotIn("uncertainty_counts", method)
            self.assertTrue(all("contradiction_count" not in brief for brief in method["briefs"]))
        self.assertAlmostEqual(result["methods"][0]["fully_supported_share"], 2 / 3)
        self.assertEqual(result["methods"][0]["assessable_count"], 3)
        self.assertEqual(result["methods"][0]["not_assessable_count"], 1)
        self.assertIsNone(result["methods"][2]["fully_supported_share"])
        self.assertEqual(result["methods"][2]["not_assessable_count"], 4)

    def test_compact_blocks_incomplete_unopened_wrong_version_and_ci(self):
        reviewer, manifest, baseline = synthetic_compact()
        for mutate in [lambda data: data["ratings"].pop("m1-case-0"),
                       lambda data: data["ratings"]["m1-case-0"].update(evidence_opened=False),
                       lambda data: data["ratings"]["m1-case-0"].update(fully_supported=None),
                       lambda data: data.update(locked=False),
                       lambda data: data.update(protocol_version="1.0")]:
            export = copy.deepcopy(baseline)
            mutate(export)
            with self.assertRaises(ValueError):
                validate_export(export, reviewer, manifest)
        with self.assertRaisesRegex(ValueError, "descriptive only"):
            summarize(baseline, reviewer, manifest, bootstrap=100)

    @unittest.skipUnless((DEFAULT_OUTPUT / "compact/manifest.json").exists(), "Frozen private study definitions not present")
    def test_frozen_subset_anchor_balance_and_parent_unchanged(self):
        files = [DEFAULT_OUTPUT / name for name in ["reviewer.json", "manifest.json", "protocol.json"]]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
        compact_dir = DEFAULT_OUTPUT / "compact"
        protocol = json.loads((compact_dir / "protocol.json").read_text())
        anchor = protocol["sampling"]["sampling_progress_anchor"]["item_id"]
        prepare_compact(progress_anchor=anchor)
        after = [hashlib.sha256(path.read_bytes()).hexdigest() for path in files]
        self.assertEqual(before, after)
        parent = json.loads(files[0].read_text())
        reviewer = json.loads((compact_dir / "reviewer.json").read_text())
        manifest = json.loads((compact_dir / "manifest.json").read_text())
        self.assertEqual(reviewer["study"]["total"], 12)
        self.assertEqual(reviewer["study"]["repeat_count"], 0)
        self.assertIn(anchor, manifest["items"])
        originals = {item["id"]: item for item in parent["items"]}
        self.assertTrue(all(item == originals[item["id"]] for item in reviewer["items"]))
        samples = [{(meta["brief"], meta["slot"], meta["rank"]) for meta in manifest["items"].values() if meta["method"] == method} for method in manifest["method_labels"]]
        self.assertTrue(all(len(sample) == 4 for sample in samples))
        self.assertEqual(len({frozenset(sample) for sample in samples}), 1)
        self.assertEqual(len({meta["brief"] for meta in manifest["items"].values()}), 4)
        self.assertTrue(all(meta["repeat_of"] is None for meta in manifest["items"].values()))


def synthetic_preference():
    items, mapping, ratings = [], {}, {}
    for brief, slot, count, ranking in [
        ("case-a", "s1", 3, [["A"], ["B"], ["C"]]),
        ("case-a", "s2", 1, [["B"], ["C"], ["A"]]),
        ("case-b", "s1", 1, [["B"], ["C"], ["A"]]),
    ]:
        for number in range(count):
            identity = f"synthetic-{brief}-{slot}-{number}"
            items.append({"id": identity, "brief_name": brief, "brief": "Synthetic brief", "slot": slot,
                          "provider": f"Synthetic institution {number}", "options": [{"id": letter, "rationale": "Synthetic rationale"} for letter in ["A", "B", "C"]]})
            mapping[identity] = {"brief": brief, "slot": slot, "provider_key": f"synthetic-provider-{number}", "options": {"A": "m1", "B": "m2", "C": "m3"}}
            ratings[identity] = {"ranking": copy.deepcopy(ranking), "skipped": False, "none_useful": False, "notes": "Synthetic fixture"}
    study = {"id": "human-rationale-preference-v3", "source_hash": "synthetic-preference", "protocol_version": "3.0"}
    reviewer = {"study": study, "items": items}
    manifest = {"study_id": study["id"], "source_hash": study["source_hash"], "protocol_version": "3.0",
                "method_labels": {"m1": "Synthetic one", "m2": "Synthetic two", "m3": "Synthetic three"}, "items": mapping}
    export = {"study": study, "locked": True, "finalized_at": "synthetic-test-only", "ratings": ratings}
    return reviewer, manifest, export


class PreferenceAuditTests(unittest.TestCase):
    def test_ties_split_credit_and_average_occupied_ranks(self):
        tied = preference_scores([["A", "C"], ["B"]])
        self.assertEqual(tied["A"], {"first_choice_share": .5, "mean_rank": 1.5})
        self.assertEqual(tied["B"], {"first_choice_share": 0, "mean_rank": 3})
        all_tied = preference_scores([["C", "A", "B"]])
        self.assertTrue(all(row["first_choice_share"] == 1 / 3 and row["mean_rank"] == 2 for row in all_tied.values()))
        bottom_tied = preference_scores([["B"], ["A", "C"]])
        self.assertEqual(bottom_tied["A"]["mean_rank"], 2.5)
        self.assertEqual(sum(row["first_choice_share"] for row in bottom_tied.values()), 1)

    def test_provider_slot_brief_weighting_not_raw_vote_count(self):
        reviewer, manifest, export = synthetic_preference()
        result = summarize(export, reviewer, manifest)
        one, two, three = result["methods"]
        self.assertEqual(one["first_choice_share"], .25)
        self.assertEqual(two["first_choice_share"], .75)
        self.assertEqual(three["first_choice_share"], 0)
        self.assertEqual(one["mean_rank"], 2.5)
        self.assertEqual(one["n_comparisons"], 5)
        self.assertNotIn("fully_supported_share", one)
        self.assertNotIn("mean_usefulness", one)
        self.assertNotIn("repeats", result)
        self.assertEqual(result["counts"], {"total": 5, "ranked": 5, "skipped": 0, "none_useful": 0, "tied": 0, "all_tied": 0})

    def test_skips_are_excluded_and_all_skipped_case_stays_null(self):
        reviewer, manifest, export = synthetic_preference()
        for identity, meta in manifest["items"].items():
            if meta["brief"] == "case-b":
                export["ratings"][identity] = {"ranking": None, "skipped": True, "none_useful": False}
        result = summarize(export, reviewer, manifest)
        self.assertEqual(result["methods"][0]["first_choice_share"], .5)
        self.assertEqual(result["methods"][0]["ranked_brief_count"], 1)
        self.assertIsNone(result["methods"][0]["briefs"][1]["first_choice_share"])
        self.assertEqual(result["counts"]["skipped"], 1)
        for row in export["ratings"].values():
            row.update(ranking=None, skipped=True, none_useful=False)
        result = summarize(export, reviewer, manifest)
        self.assertTrue(all(method["first_choice_share"] is None and method["mean_rank"] is None for method in result["methods"]))

    def test_none_useful_is_independent_and_partial_selection_is_not_vote(self):
        reviewer, manifest, export = synthetic_preference()
        first = next(iter(export["ratings"]))
        baseline = summarize(export, reviewer, manifest)
        export["ratings"][first]["none_useful"] = True
        result = summarize(export, reviewer, manifest)
        self.assertEqual(result["methods"], baseline["methods"])
        self.assertEqual(result["counts"]["none_useful"], 1)
        export["ratings"][first].update(ranking=None, selection={"mode": "strict", "best": "A", "worst": None})
        with self.assertRaises(ValueError):
            summarize(export, reviewer, manifest)

    def test_locked_identity_and_ranking_partition_guards(self):
        reviewer, manifest, baseline = synthetic_preference()
        first = next(iter(baseline["ratings"]))
        for mutate in [lambda data: data.update(locked=False),
                       lambda data: data.update(source_hash="different"),
                       lambda data: data["ratings"].pop(first),
                       lambda data: data["ratings"][first].update(ranking=[["A"], ["B"]]),
                       lambda data: data["ratings"][first].update(ranking=[["A", "B"], ["B"]]),
                       lambda data: data["ratings"][first].update(ranking=[["A"], [], ["B", "C"]]),
                       lambda data: data["ratings"][first].update(ranking=None),
                       lambda data: data["ratings"][first].update(ranking=None, skipped=True, none_useful=True),
                       lambda data: data["ratings"][first].update(skipped=True),
                       lambda data: data["ratings"][first].update(skipped=1)]:
            export = copy.deepcopy(baseline)
            mutate(export)
            with self.assertRaises(ValueError):
                validate_export(export, reviewer, manifest)
        with self.assertRaisesRegex(ValueError, "descriptive only"):
            summarize(baseline, reviewer, manifest, bootstrap=10)

    def test_preference_analysis_autoselect_and_csv_no_absolute_scores(self):
        reviewer, manifest, export = synthetic_preference()
        with tempfile.TemporaryDirectory(prefix="synthetic-preference-") as temporary:
            base = Path(temporary)
            path = base / "synthetic-export.json"
            path.write_text(json.dumps(export))
            with patch("human_review.analyze.load_study", return_value=(reviewer, manifest, {})) as load:
                result = analyze(path, output=base / "results", charts=False)
                load.assert_called_once_with(DEFAULT_OUTPUT / "preference")
            self.assertEqual(result["counts"]["ranked"], 5)
            header = (base / "results/brief_metrics.csv").read_text().splitlines()[0]
            self.assertIn("first_choice_share", header)
            self.assertNotIn("fully_supported", header)
            self.assertNotIn("usefulness", header)

    @unittest.skipUnless((DEFAULT_OUTPUT / "preference/manifest.json").exists(), "Frozen preference definitions not present")
    def test_frozen_triplets_exact_original_prose_and_old_packets_unchanged(self):
        parent_files = [DEFAULT_OUTPUT / relative / name for relative in ["", "compact"] for name in ["reviewer.json", "manifest.json", "protocol.json"]]
        before = [hashlib.sha256(path.read_bytes()).hexdigest() for path in parent_files]
        prepare_preference()
        self.assertEqual(before, [hashlib.sha256(path.read_bytes()).hexdigest() for path in parent_files])
        base = DEFAULT_OUTPUT / "preference"
        reviewer = json.loads((base / "reviewer.json").read_text())
        manifest = json.loads((base / "manifest.json").read_text())
        self.assertEqual(len(reviewer["items"]), 23)
        self.assertEqual(len({meta["brief"] for meta in manifest["items"].values()}), 7)
        self.assertEqual(len({(meta["brief"], meta["slot"]) for meta in manifest["items"].values()}), 9)
        runs = {}
        for item in reviewer["items"]:
            self.assertEqual(set(item), {"id", "brief_name", "brief", "slot", "provider", "options"})
            meta = manifest["items"][item["id"]]
            self.assertEqual(set(meta["options"].values()), set(manifest["method_labels"]))
            if meta["brief"] not in runs:
                runs[meta["brief"]] = json.loads(source_file(PREFERENCE_SOURCE_COMMIT, f"data/private/eval_datarooms/casestudy_run_{meta['brief']}.json"))
            run = runs[meta["brief"]]
            for option in item["options"]:
                self.assertEqual(set(option), {"id", "rationale"})
                method = meta["options"][option["id"]]
                slot = next(slot for slot in run["systems"][method] if slot["slot"] == meta["slot"])
                row = slot["top"][meta["original_ranks"][method] - 1]
                self.assertTrue(1 <= meta["original_ranks"][method] <= 8)
                self.assertEqual(row["canonical_id"], meta["provider_key"])
                self.assertEqual(option["rationale"], row["rationale"])


if __name__ == "__main__":
    unittest.main()
