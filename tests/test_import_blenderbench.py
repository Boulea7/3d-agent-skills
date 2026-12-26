import csv
import json
import tempfile
import unittest
from pathlib import Path

from tools import import_blenderbench

ROOT = Path(__file__).resolve().parents[1]


class ImportBlenderBenchTests(unittest.TestCase):
    def test_real_csv_normalizes_five_observed_runs_without_checks(self):
        result = import_blenderbench.normalize(ROOT / "docs/research/corgi.csv")
        self.assertEqual(len(result["records"]), 5)
        self.assertEqual(len(result["summary"]), 5)
        self.assertTrue(
            all(record["hard_checks"] is None for record in result["records"])
        )
        self.assertTrue(
            all(
                record["provenance"]["evidence_level"] == "C"
                for record in result["records"]
            )
        )
        self.assertEqual(result["records"][0]["run"]["tool_calls"], 27)

    def test_missing_required_column_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.csv"
            with path.open("w", newline="", encoding="utf-8") as stream:
                writer = csv.writer(stream)
                writer.writerow(["model"])
                writer.writerow(["fixture"])
            with self.assertRaises(ValueError):
                import_blenderbench.normalize(path)

    def test_generated_json_round_trips(self):
        result = import_blenderbench.normalize(ROOT / "docs/research/corgi.csv")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "runs.json"
            path.write_text(json.dumps(result), encoding="utf-8")
            loaded = json.loads(path.read_text())
            self.assertEqual(loaded["records"][2]["run"]["model_id"], "GPT-6.3 Astra")


if __name__ == "__main__":
    unittest.main()
