import unittest

from tools.verify_blender import EXAMPLES, TASKS


class BlenderTaskManifestTests(unittest.TestCase):
    def test_documented_tasks_match_runner(self):
        root = EXAMPLES / "blender-tasks"
        self.assertEqual(set(TASKS), {f.parent.name for f in root.glob("*/build.py")})
        for name in TASKS:
            for filename in ("README.md", "build.py", "check.py"):
                self.assertTrue((root / name / filename).is_file(), (name, filename))
