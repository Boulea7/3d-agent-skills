import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]
RUNNER = ROOT / "tools" / "eval_runner.py"
CARDS = ROOT / "eval" / "cards.json"


class EvalRunnerTests(unittest.TestCase):
    def test_template_has_all_checks(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "result.json"
            subprocess.run(
                [sys.executable, RUNNER, "--cards", CARDS, "--template", output],
                check=True,
                capture_output=True,
                text=True,
            )
            result = json.loads(output.read_text())
            self.assertEqual(
                set(result["cards"]),
                {card["id"] for card in json.loads(CARDS.read_text())["cards"]},
            )

    def test_failure_fixture_is_reported_without_schema_error(self):
        completed = subprocess.run(
            [
                sys.executable,
                RUNNER,
                "--cards",
                CARDS,
                "--result",
                ROOT / "examples/evaluation/failure-sample.json",
            ],
            check=True,
            capture_output=True,
            text=True,
        )
        self.assertIn("hard_checks 8/31", completed.stdout)

    def test_missing_check_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = json.loads(
                (ROOT / "examples/evaluation/failure-sample.json").read_text()
            )
            del result["cards"]["from_zero_prop"]["checks"]["silhouette"]
            output = Path(tmp) / "bad.json"
            output.write_text(json.dumps(result))
            completed = subprocess.run(
                [sys.executable, RUNNER, "--cards", CARDS, "--result", output],
                check=False,
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(completed.returncode, 0)
            self.assertIn("missing checks", completed.stdout)


if __name__ == "__main__":
    unittest.main()
