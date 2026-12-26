import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHECK = ROOT / "examples/failures/check.py"


class FailureFixtureTests(unittest.TestCase):
    def test_failure_fixtures_are_deterministic(self):
        result = subprocess.run(
            [sys.executable, str(CHECK)], capture_output=True, text=True, check=False
        )
        self.assertEqual(result.returncode, 1)
        self.assertEqual(result.stdout.count("FAIL (expected fixture)"), 3)
        self.assertIn("contact_gap=12mm", result.stdout)
        self.assertIn("missing_normal_map", result.stdout)
        self.assertIn("intersection=knob/shell", result.stdout)
        self.assertIn("unseen_side:rear.cable", result.stdout)

    def test_failure_manifest_matches_checker(self):
        manifest = json.loads((CHECK.parent / "cases.json").read_text())
        ids = {item["id"] for item in manifest["cases"]}
        self.assertSetEqual(
            ids, {"floating-intersecting", "constant-pbr", "hero-camera-only"}
        )
