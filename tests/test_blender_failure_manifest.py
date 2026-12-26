import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = (
    "floating-prop",
    "camera-only",
    "constant-pbr",
    "scale-export",
    "normal-direction",
)


class BlenderFailureManifestTests(unittest.TestCase):
    def test_five_fixtures_have_replay_files(self):
        root = ROOT / "examples" / "blender-failures"
        self.assertEqual(
            set(FIXTURES), {path.name for path in root.iterdir() if path.is_dir()}
        )
        for name in FIXTURES:
            folder = root / name
            for filename in ("build.py", "check.py", "README.md"):
                self.assertTrue((folder / filename).is_file(), (name, filename))

    def test_root_readme_names_the_five_fixture_directory(self):
        text = (ROOT / "examples" / "blender-failures" / "README.md").read_text()
        for name in FIXTURES:
            self.assertIn(f"`{name}`", text)


if __name__ == "__main__":
    unittest.main()
