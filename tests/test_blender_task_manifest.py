import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BlenderTaskManifestTests(unittest.TestCase):
    def test_desk_lamp_has_replay_files(self):
        root = ROOT / "examples" / "blender-tasks" / "desk-lamp"
        for filename in ("README.md", "build.py", "check.py"):
            self.assertTrue((root / filename).is_file(), filename)


if __name__ == "__main__":
    unittest.main()
