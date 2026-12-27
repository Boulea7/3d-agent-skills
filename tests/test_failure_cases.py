import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "examples/failures/check.py"


class FailureFixtureTests(unittest.TestCase):
    def check(self, *args, exit_code=1):
        result = subprocess.run(
            [sys.executable, CHECK, *args], check=False, capture_output=True, text=True
        )
        self.assertEqual(result.returncode, exit_code, result.stdout + result.stderr)
        return result.stdout

    def test_default_runs_every_case(self):
        output = self.check()
        self.assertEqual(output.count("FAIL (expected fixture)"), 3)
        self.assertIn("contact_gap=12mm", output)
        self.assertIn("intersection=knob/shell (xyz overlap 21 x 15 x 22mm)", output)
        self.assertIn("unseen_side:rear.cable", output)

    def test_manifest_cases_run_individually(self):
        for case in json.loads((CHECK.parent / "cases.json").read_text())["cases"]:
            with self.subTest(case=case["id"]):
                output = self.check(case["id"])
                self.assertEqual(output.count("FAIL (expected fixture)"), 1)
                for signal in case["signals"]:
                    self.assertIn(signal, output)

    def test_input_errors_are_distinct_from_failed_checks(self):
        self.check("typo", exit_code=2)
        with tempfile.TemporaryDirectory() as folder:
            self.check("--dir", folder, exit_code=2)

    def test_repaired_copy_and_misaligned_contact(self):
        with tempfile.TemporaryDirectory() as folder:

            def read(name):
                return json.loads((CHECK.parent / name).read_text())

            def save(name, value):
                (Path(folder) / name).write_text(json.dumps(value))

            radio = read("radio_front.json")
            _, speaker, knob = radio["objects"]
            speaker["min"][2], speaker["max"][2] = 42, 54
            knob["min"][1], knob["max"][1] = -50, -30
            save("radio_front.json", radio)
            material = read("enamel_material.json")
            for name in material["nodes"]:
                material["nodes"][name] = {"type": "image", "path": name + ".png"}
            save("enamel_material.json", material)
            camera = read("camera_views.json")
            camera["views"]["rear"]["visible_parts"].append("cable")
            camera["views"]["bottom"]["ground_clearance"] = 3
            save("camera_views.json", camera)
            self.assertEqual(self.check("--dir", folder, exit_code=0).count("PASS"), 3)
            speaker["min"][0], speaker["max"][0] = 90, 134
            save("radio_front.json", radio)
            self.assertIn("no_contact_footprint", self.check("--dir", folder))
