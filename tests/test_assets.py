"""Check the published renders against their capture settings, without Blender."""

import hashlib
import json
import re
import unittest
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
RADIO = EXAMPLES / "radio"
SIGNAL = EXAMPLES / "signal"


class AssetTests(unittest.TestCase):
    def check_webp(self, name, digest, settings):
        image = (SIGNAL / name).read_bytes()
        self.assertEqual(image[8:16], b"WEBPVP8L")
        dimensions = int.from_bytes(image[21:25], "little")
        self.assertEqual((dimensions & 0x3FFF) + 1, settings["width"])
        self.assertEqual(((dimensions >> 14) & 0x3FFF) + 1, settings["height"])
        self.assertEqual(hashlib.sha256(image).hexdigest(), digest)

    def test_hinge_comparison_has_four_unique_renders(self):
        sheet = json.loads((SIGNAL / "capture.json").read_text())["surface"]
        page = (SIGNAL / "index.html").read_text(encoding="utf-8")
        variants = json.loads(re.search(r"const surfaces = (\[.*?\]);", page)[1])
        expected = ["lit.webp", "smooth.webp", "matte.webp", "no-strip.webp"]
        self.assertEqual(variants, expected)
        hashes = sheet["webp_sha256"]
        self.assertEqual(set(variants), set(hashes))
        self.assertEqual(len(set(hashes.values())), len(variants))
        for name in variants:
            self.assertEqual(page.count(f'"{name}"'), 1)
            self.check_webp(name, hashes[name], sheet)

    def test_signal_gallery_uses_measured_data_and_lossless_renders(self):
        data = json.loads((SIGNAL / "capture.json").read_text())
        page = (SIGNAL / "index.html").read_text(encoding="utf-8")
        rows = json.loads(re.search(r"const rows = (\[.*?\]);", page, re.DOTALL)[1])
        self.assertEqual([row[0] for row in rows], [16, 32, 64, 192])
        records = {(r["segments"], r["view"]): r for r in data["rows"]}
        self.assertEqual(len(records), len(data["rows"]))
        self.assertEqual(len(records), len(rows) * 2)
        fixed_counts = set()
        for n, bell, scene, near, far, front, wide in rows:
            self.assertGreater(near, far)
            fixed_counts.add(scene - bell)
            for view, error, name in [("near", near, front), ("far", far, wide)]:
                with self.subTest(view=view, n=n):
                    r = records[n, view]
                    self.assertEqual(
                        (bell, scene, error),
                        (r["bell_triangles"], r["scene_triangles"], r["rim_px"]),
                    )
                    self.assertEqual(name, f"{view}-{n}.webp")
                    self.assertEqual(page.count(f'"{name}"'), 1)
                    self.check_webp(name, r["webp_sha256"], data)
        self.assertEqual(len(fixed_counts), 1)

    def test_signal_budget_at_the_recorded_resolution(self):
        data = json.loads((SIGNAL / "capture.json").read_text())
        self.assertEqual((data["width"], data["height"]), (1024, 768))
        for view, choice in (("near", 64), ("far", 32)):
            rows = [r for r in data["rows"] if r["view"] == view]
            acceptable = [r["segments"] for r in rows if r["rim_px"] <= 0.5]
            self.assertEqual(min(acceptable), choice)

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
