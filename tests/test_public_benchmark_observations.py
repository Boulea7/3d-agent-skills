import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublicBenchmarkObservationTests(unittest.TestCase):
    def test_observations_keep_sources_and_study_labels(self):
        path = ROOT / "docs/research/public-benchmark-observations.json"
        records = json.loads(path.read_text(encoding="utf-8"))["records"]
        self.assertEqual(len(records), 9)
        self.assertEqual(
            len({(r["benchmark"], r["model_id"], r["metric"]) for r in records}), 9
        )
        for row in records:
            self.assertTrue(row["source_url"].startswith("https://"))
            self.assertEqual(row["evidence_level"], "B")
            self.assertTrue(row["limitation"])
            if row["benchmark"] == "BlenderArena":
                self.assertIn(row["model_id"], ("GPT-6 Astra", "Claude Opus 5.5"))
                self.assertEqual(row["task_count"], 200)
            elif row["benchmark"] == "BlenderWorld":
                self.assertEqual(row["model_id"], "GPT-6-Astra")
                self.assertEqual(row["task_count"], 223)
            else:
                self.assertEqual(row["benchmark"], "AA-3D v2")
                lo, hi = row["interval_95"]
                self.assertLess(lo, row["value"])
                self.assertLess(row["value"], hi)
