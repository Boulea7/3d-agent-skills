import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class BlenderTaskManifestTests(unittest.TestCase):
    def test_task_packages_have_replay_files(self):
        for task in ("desk-lamp", "camera-lighting"):
            root = ROOT / "examples" / "blender-tasks" / task
            for filename in ("README.md", "build.py", "check.py"):
                self.assertTrue((root / filename).is_file(), f"{task}/{filename}")


if __name__ == "__main__":
    unittest.main()
