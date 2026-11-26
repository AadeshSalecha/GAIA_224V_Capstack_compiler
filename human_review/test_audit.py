"""Synthetic analysis checks. These ratings are never written as human data."""
import copy
import unittest

from human_review.analyze import summarize, validate_export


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


if __name__ == "__main__":
    unittest.main()
