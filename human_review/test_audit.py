"""Synthetic analysis checks. These ratings are never written as human data."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from human_review.analyze import analyze, summarize, validate_export
from human_review.prepare import DEFAULT_OUTPUT, prepare_compact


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


if __name__ == "__main__":
    unittest.main()
