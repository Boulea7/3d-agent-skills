import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublicBenchmarkObservationTests(unittest.TestCase):
    def test_observations_keep_source_and_limitations(self):
        path = ROOT / "docs/research/public-benchmark-observations.json"
        value = json.loads(path.read_text(encoding="utf-8"))
        records = value["records"]
        self.assertEqual(len(records), 9)
        self.assertTrue(
            all(record["source_url"].startswith("https://") for record in records)
        )
        self.assertTrue(all(record["evidence_level"] == "B" for record in records))
        self.assertTrue(all(record["limitation"] for record in records))

    def test_first_generation_astra_is_not_renamed(self):
        path = ROOT / "docs/research/public-benchmark-observations.json"
        records = json.loads(path.read_text(encoding="utf-8"))["records"]
        arena = [record for record in records if record["benchmark"] == "BlenderArena"]
        self.assertTrue(arena)
        self.assertTrue(
            all(
                record["model_id"] == "first-generation Astra"
                for record in arena
                if record["model_id"].endswith("Astra")
            )
        )


if __name__ == "__main__":
    unittest.main()
