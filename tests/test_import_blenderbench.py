import json
import tempfile
import unittest
from pathlib import Path

from tools.import_blenderbench import DEFAULT, normalize


class ImportBlenderBenchTests(unittest.TestCase):
    def test_exact_regeneration_with_links_and_no_measurements(self):
        value = normalize(DEFAULT)
        snapshot = DEFAULT.with_name("real-blenderbench-runs.json")
        self.assertEqual(value, json.loads(snapshot.read_text(encoding="utf-8")))
        self.assertEqual(len(value["records"]), 5)
        self.assertEqual(len(value["summary"]), 5)
        for record in value["records"]:
            self.assertIsNone(record["hard_checks"])
            self.assertEqual(record["provenance"]["evidence_level"], "C")
            self.assertIn("/models/", record["run"]["model_url"])
            self.assertIn("/runs/", record["run"]["run_url"])

    def test_legacy_header_and_another_task(self):
        header, row = DEFAULT.read_text().splitlines()[:2]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.csv"
            path.write_text(
                header.replace("model_url", "mode_url")
                + "\n"
                + row.replace("corgi-beach-ball", "another-task")
            )
            record = normalize(path)["records"][0]
            self.assertEqual(record["task"]["id"], "another-task-v2")
            self.assertTrue(record["task"]["source_url"].endswith("/another-task"))

    def test_reject_malformed_rows(self):
        header, row = DEFAULT.read_text().splitlines()[:2]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.csv"
            for sample in [
                "",
                row.rsplit(",", 1)[0],
                row + "\n" + row,
                row.replace("4.09", "nan"),
                row.replace("4.09", "-1"),
                row.replace("2026-12-15", "2026-12-40"),
                row.replace("/runs/", "/tasks/"),
                row.replace("corgi-beach-ball-v2", "incorrect-v2"),
            ]:
                path.write_text(header + "\n" + sample)
                with self.subTest(sample=sample), self.assertRaises(ValueError):
                    normalize(path)

    def test_missing_header_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.csv"
            path.write_text("model\nfixture\n")
            with self.assertRaises(ValueError):
                normalize(path)
