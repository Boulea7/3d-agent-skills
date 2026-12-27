import unittest
from pathlib import Path

from tools import cross_task_report

ROOT = Path(__file__).resolve().parents[1]


class CrossTaskReportTests(unittest.TestCase):
    def test_real_public_task_is_grouped_without_hard_scores(self):
        value = cross_task_report.report(
            cross_task_report.load(ROOT / "eval/cards.json"),
            [ROOT / "docs/research/real-blenderbench-runs.json"],
        )
        self.assertEqual(value["records"], 5)
        self.assertEqual(
            [task["task_id"] for task in value["tasks"]], ["corgi-beach-ball-v2"]
        )
        self.assertEqual(len(value["tasks"][0]["models"]), 5)
        self.assertTrue(
            all(model["unknown_checks"] == 31 for model in value["cross_model"])
        )
        self.assertTrue(
            all(model["measured_pass_rate"] is None for model in value["cross_model"])
        )

    def test_offline_fixture_keeps_two_tasks_separate(self):
        value = cross_task_report.report(
            cross_task_report.load(ROOT / "eval/cards.json"),
            [ROOT / "examples/evaluation/multitask-results.jsonl"],
        )
        self.assertEqual(
            [task["task_id"] for task in value["tasks"]],
            ["camera-lighting-v2", "desk-lamp-v2"],
        )
        self.assertEqual([task["records"] for task in value["tasks"]], [2, 2])

    def test_local_fixture_remains_measured(self):
        value = cross_task_report.report(
            cross_task_report.load(ROOT / "eval/cards.json"),
            [ROOT / "examples/evaluation/multimodel-results.jsonl"],
        )
        self.assertEqual([task["task_id"] for task in value["tasks"]], ["unspecified"])
        self.assertEqual(value["records"], 3)
        self.assertTrue(
            all(model["unknown_checks"] == 0 for model in value["cross_model"])
        )
        self.assertTrue(
            all(
                model["measured_pass_rate"] is not None
                for model in value["cross_model"]
            )
        )


if __name__ == "__main__":
    unittest.main()
