import unittest

from tools.verify_blender import EXAMPLES, FAILURES


class BlenderFailureManifestTests(unittest.TestCase):
    def test_documented_fixtures_match_runner(self):
        root = EXAMPLES / "blender-failures"
        folders = {
            p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")
        }
        self.assertEqual(set(FAILURES), folders)
        page = (root / "README.md").read_text(encoding="utf-8")
        for name in FAILURES:
            self.assertIn(f"`{name}`", page)
            for filename in ("build.py", "check.py", "README.md"):
                self.assertTrue((root / name / filename).is_file(), (name, filename))
