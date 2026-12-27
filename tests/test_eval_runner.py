import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tools import eval_runner

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "tools/eval_runner.py"
CARDS = eval_runner.load(ROOT / "eval/cards.json")
SAMPLE = ROOT / "examples/evaluation/failure-sample.json"


class EvalRunnerTests(unittest.TestCase):
    def command(self, *args, code=0):
        result = subprocess.run(
            [sys.executable, RUNNER, *args], check=False, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, code, result.stdout + result.stderr)
        return result.stdout

    def test_template_is_unmeasured_and_cannot_replace_existing_work(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "result.json"
            self.command("--template", output)
            result = eval_runner.load(output)
            self.assertEqual(set(result["cards"]), set(eval_runner.checklist(CARDS)))
            self.assertEqual(
                eval_runner.counts(CARDS, result, partial=True)["unknown"], 31
            )
            self.assertNotIn("hard_checks", self.command("--result", output, code=1))
            output.write_text("keep")
            self.command("--template", output, code=1)
            self.assertEqual(output.read_text(), "keep")

    def test_failed_checks_are_valid_measurements(self):
        self.assertIn("hard_checks 8/31", self.command("--result", SAMPLE))

    def test_missing_check_gives_no_score(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = eval_runner.load(SAMPLE)
            del result["cards"]["from_zero_prop"]["checks"]["silhouette"]
            output = Path(tmp) / "bad.json"
            output.write_text(json.dumps(result))
            message = self.command("--result", output, code=1)
            self.assertIn("missing checks", message)
            self.assertNotIn("hard_checks", message)

    def test_reject_empty_or_duplicate_definitions(self):
        card = CARDS["cards"][0]
        for items in [
            [],
            [card, card],
            [card | {"checks": []}],
            [card | {"checks": ["a", "a"]}],
        ]:
            with self.subTest(cards=items), self.assertRaises(ValueError):
                eval_runner.template(CARDS | {"cards": items})
