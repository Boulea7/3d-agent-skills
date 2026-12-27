"""Exercise local links as a reader of the repository or one installed skill."""

import re
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]


class LinkTests(unittest.TestCase):
    def test_markdown_dependencies(self):
        pages = list(ROOT.glob("*.md"))
        for folder in ("skills", "docs", "examples", "media", "release"):
            pages.extend((ROOT / folder).rglob("*.md"))
        for page in pages:
            relative = page.relative_to(ROOT)
            if "node_modules" in relative.parts:
                continue
            # Each skill must still work when copied on its own.
            base = (
                ROOT / relative.parts[0] / relative.parts[1]
                if relative.parts[0] == "skills"
                else ROOT
            )
            for link in re.findall(
                r"\]\(([^\s)]+)\)", page.read_text(encoding="utf-8")
            ):
                url = urlsplit(link.strip("<>"))
                if url.scheme or not url.path:
                    continue
                target = (page.parent / unquote(url.path)).resolve()
                with self.subTest(page=str(relative), link=link):
                    self.assertTrue(target.is_relative_to(base))
                    self.assertTrue(target.exists(), target)
