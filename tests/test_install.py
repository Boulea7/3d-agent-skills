import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class InstallTests(unittest.TestCase):
    def setUp(self):
        tree = tempfile.TemporaryDirectory()
        self.addCleanup(tree.cleanup)
        self.home = Path(tree.name)

    def install(self, *args, expect=0):
        result = subprocess.run(
            [sys.executable, str(ROOT / "install.py"), *args],
            env={**os.environ, "HOME": str(self.home), "USERPROFILE": str(self.home)},
            check=False,
            text=True,
            capture_output=True,
            cwd=self.home,
        )
        self.assertEqual(result.returncode, expect, result.stdout + result.stderr)
        return result.stdout

    def test_clean_dry_run_and_check(self):
        self.assertEqual(self.install("all", "--dry-run").count("INSTALL "), 8)
        self.install("all", "--check", expect=1)
        self.assertFalse(list(self.home.iterdir()))

    def test_personal_and_idempotence(self):
        self.install("all")
        files = list(self.home.rglob("SKILL.md"))
        self.assertEqual(len(files), 8)
        before = {f: f.stat().st_mtime_ns for f in files}
        self.assertEqual(self.install("all").count("OK "), 8)
        self.install("all", "--check")
        for f in files:
            self.assertEqual(
                f.read_bytes(), (ROOT / "skills" / f.parent.name / f.name).read_bytes()
            )
            self.assertEqual(before[f], f.stat().st_mtime_ns)
            self.assertTrue(any((f.parent / "references").glob("*.md")))

    def test_project_has_shared_root(self):
        self.install("all", "--project", ".", "--skill", "build-3d")
        expected = {
            self.home / d / "skills/build-3d/SKILL.md"
            for d in [".agents", ".claude", ".github"]
        }
        self.assertSetEqual(set(self.home.rglob("SKILL.md")), expected)

    def test_copilot_uses_its_native_folder_in_each_scope(self):
        self.install("copilot", "--skill", "brief-3d")
        self.install("copilot", "--project", ".", "--skill", "build-3d")
        expected = {
            self.home / ".copilot/skills/brief-3d/SKILL.md",
            self.home / ".github/skills/build-3d/SKILL.md",
        }
        self.assertEqual(set(self.home.rglob("SKILL.md")), expected)

    def test_conflict_preflight_and_backup(self):
        existing = self.home / ".claude/skills/build-3d"
        existing.mkdir(parents=True)
        (existing / "SKILL.md").write_text("keep me")
        self.install("all", expect=1)
        self.assertFalse((self.home / ".agents").exists())
        self.install("all", "--upgrade", "--dry-run")
        self.assertEqual((existing / "SKILL.md").read_text(), "keep me")
        self.install("all", "--upgrade")
        self.install("all", "--check")
        (backup,) = (self.home / ".claude").glob("3d-backup-*/build-3d/SKILL.md")
        self.assertEqual(backup.read_text(), "keep me")

    @unittest.skipIf(sys.platform == "win32", "Symlinks can require elevation")
    def test_never_replace_symlink(self):
        existing = self.home / ".claude/skills/brief-3d"
        existing.parent.mkdir(parents=True)
        existing.symlink_to(self.home / "absent")
        self.install("all", "--upgrade", expect=1)
        self.assertTrue(existing.is_symlink())
        self.assertFalse((self.home / ".agents").exists())


if __name__ == "__main__":
    unittest.main()
