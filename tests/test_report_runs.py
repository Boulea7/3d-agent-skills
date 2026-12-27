import json
import tempfile
import unittest
from pathlib import Path

from tools import compare_models, cross_task_report, report_runs

ROOT = Path(__file__).resolve().parents[1]
RESEARCH = ROOT / "docs/research"
FIXTURES = ROOT / "examples/evaluation"
CARDS = report_runs.load(ROOT / "eval/cards.json")


class ReportRunsTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "records.json"
        self.run = {"model_id": "example", "repeat": 1}
        self.sample = {
            "schema_version": 1,
            "run": self.run,
            "cards": {
                "local_edit": {"checks": {"requested_change": False, "reopen_ok": None}}
            },
        }

    def report(self, *records):
        self.path.write_text(json.dumps(records))
        return report_runs.report(CARDS, [self.path])

    def test_zero_percent_and_unmeasured_are_distinct(self):
        first = self.report(self.sample)["models"][0]
        self.assertEqual((first["failed_checks"], first["unknown_checks"]), (1, 30))
        self.assertEqual(first["measured_pass_rate"], 0)
        self.sample["cards"]["local_edit"]["checks"]["requested_change"] = None
        self.assertIsNone(self.report(self.sample)["models"][0]["measured_pass_rate"])
        with self.assertRaises(ValueError):
            compare_models.compare(CARDS, [self.path])

    def test_reject_bad_input_instead_of_grading_it(self):
        for extra in [
            {"schema_version": True},
            {"schema_version": None},
            {"run": {}},
            {"cards": []},
            {"cards": {"local_edit": {"checks": []}}},
            {"cards": {"typo": {}}},
            {"cards": {"local_edit": {"checks": {"typo": True}}}},
            {"cards": {"local_edit": {"checks": {"reopen_ok": 1}}}},
            {"run": self.run | {"cost_usd": float("nan")}},
            {"run": self.run | {"duration_seconds": -1}},
            {"run": self.run | {"tool_calls": 1.2}},
            {"run": self.run | {"client": ["tool"]}},
            {"record_type": "public_run_metadata", "hard_checks": None},
            {"hard_checks": {"made_up": True}},
        ]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.report(self.sample | extra)

    def test_reject_duplicates_and_mixed_conditions(self):
        for extra in [
            {},
            {"record_type": "local_replay_fixture"},
            {"task": {"id": "another-version"}},
            {"run": {"model_id": "other", "blender": "5.3"}},
            {"run": {"model_id": "other", "client": "different"}},
        ]:
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.report(self.sample, self.sample | extra)

    def test_task_aliases_must_agree(self):
        self.run["task_id"] = "a"
        with self.assertRaisesRegex(ValueError, "conflicting task"):
            self.report(self.sample | {"task": {"id": "b"}})

    def test_urls_and_explicit_repeats_are_independently_unique(self):
        self.run["run_url"] = "https://example.org/1"
        for conflict in [{"run_url": "https://example.org/2"}, {"repeat": 2}]:
            with (
                self.subTest(conflict=conflict),
                self.assertRaisesRegex(ValueError, "duplicate"),
            ):
                self.report(self.sample, self.sample | {"run": self.run | conflict})

    def test_no_repetition_number_is_invented(self):
        full = report_runs.load(FIXTURES / "failure-sample.json")
        second = full | {"run": full["run"] | {"repeat": 2}}
        self.report(second, full)
        model = compare_models.compare(CARDS, [self.path])["models"][0]
        self.assertEqual(model["repeats"], [2, None])

    def test_duplicate_json_keys_do_not_replace_failed_checks(self):
        for suffix in (".json", ".jsonl"):
            path = self.path.with_suffix(suffix)
            path.write_text(
                json.dumps(self.sample).replace(
                    '"requested_change": false',
                    '"requested_change": false, "requested_change": true',
                )
            )
            with (
                self.subTest(suffix=suffix),
                self.assertRaisesRegex(ValueError, "duplicate JSON key"),
            ):
                report_runs.report(CARDS, [path])

    def test_warn_when_equal_counts_measure_different_checks(self):
        other = self.sample | {
            "run": {"model_id": "other"},
            "cards": {"local_edit": {"checks": {"reopen_ok": True}}},
        }
        report = self.report(self.sample, other)
        self.assertIn("Different checks", report_runs.markdown(report))
        self.assertEqual(
            report["models"][0]["runs"][0]["measurements"],
            {"local_edit.requested_change": False},
        )
        other["cards"] = self.sample["cards"]
        self.assertNotIn(
            "Different checks", report_runs.markdown(self.report(self.sample, other))
        )

    def test_wrapper_requires_consistent_schema(self):
        self.path.write_text(
            json.dumps({"schema_version": 2, "records": [self.sample]})
        )
        with self.assertRaises(ValueError):
            report_runs.report(CARDS, [self.path])

    def test_public_metadata_cannot_mix_with_fixtures(self):
        with self.assertRaisesRegex(ValueError, "separate"):
            cross_task_report.report(
                CARDS,
                [
                    RESEARCH / "real-blenderbench-runs.json",
                    FIXTURES / "multitask-results.jsonl",
                ],
            )

    def test_public_report_preserves_links(self):
        value = report_runs.report(CARDS, [RESEARCH / "real-blenderbench-runs.json"])
        first = value["models"][0]
        self.assertEqual(first["evidence_levels"], ["C"])
        self.assertIsNone(first["measured_pass_rate"])
        self.assertEqual(first["runs"][0]["tool_calls"], 72)
        self.assertEqual(report_runs.markdown(value).count("/runs/"), 5)

    def test_repeat_coverage(self):
        value = report_runs.report(CARDS, [FIXTURES / "multimodel-results.jsonl"])
        self.assertEqual(value["models"][0]["measured_checks"], 62)
        self.assertIn("Synthetic", report_runs.markdown(value))

    def test_published_reports_can_be_regenerated(self):
        for module, source, stem in [
            (
                report_runs,
                "docs/research/real-blenderbench-runs.json",
                "real-runs-report",
            ),
            (
                cross_task_report,
                "examples/evaluation/multitask-results.jsonl",
                "cross-task-report",
            ),
        ]:
            with self.subTest(report=stem):
                value = module.report(CARDS, [ROOT / source])
                self.assertEqual(value, report_runs.load(RESEARCH / (stem + ".json")))
                self.assertEqual(
                    module.markdown(value),
                    (RESEARCH / (stem + ".md")).read_text(encoding="utf-8"),
                )
