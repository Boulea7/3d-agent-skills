"""Check the published renders against their capture settings, without Blender."""

import hashlib
import json
import re
import unittest
from pathlib import Path

RADIO = Path(__file__).resolve().parents[1] / "examples/radio"


class AssetTests(unittest.TestCase):
    def test_offline_gallery_names_all_five_images(self):
        page = (RADIO / "index.html").read_text(encoding="utf-8")
        mapping = re.search(r"const files = (.+);", page)
        self.assertIsNotNone(mapping)
        files = {key: key + ".png" for key in ("00", "01", "10", "11", "rear")}
        self.assertEqual(json.loads(mapping[1]), files)
        for filename in files.values():
            self.assertEqual(page.count(f'"{filename}"'), 1)

    def test_radio_changes_only_the_documented_factors(self):
        data = json.loads((RADIO / "checks.json").read_text())
        self.assertEqual(set(data), {"00", "01", "10", "11", "rear"})
        self.assertEqual(len({v["geometry"] for v in data.values()}), 1)
        for view, row in data.items():
            camera = json.dumps(row["camera"], sort_keys=True).encode()
            self.assertEqual(hashlib.sha256(camera).hexdigest(), row["camera_hash"])
            png = (RADIO / (view + ".png")).read_bytes()
            self.assertEqual(hashlib.sha256(png).hexdigest(), row["png_sha256"])
            if view == "rear":
                self.assertNotEqual(row["camera"], data["00"]["camera"])
            else:
                self.assertEqual(row["camera"], data["00"]["camera"])
                self.assertEqual(
                    (row["detail"], row["lighting"]), (view[0] == "1", view[1] == "1")
                )
