"""Portable checks for starter files, UV packing, scope and local production assets."""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / ".agents" / "skills" / "theugry-armor-builder"
CLASSIC = SKILL / "assets" / "classic.bbmodel"
sys.path.insert(0, str(SKILL / "scripts"))
import armor


class ArmorTests(unittest.TestCase):
    def setUp(self):
        self.model = armor.load(CLASSIC)

    def test_guides_and_arm_variants(self):
        for name, width in [("classic", 4), ("slim", 3)]:
            model = armor.load(SKILL / "assets" / (name + ".bbmodel"))
            slots, _ = armor.validate(model, 8, 2)
            arm = next(c for c in model["elements"] if c["name"] == "Arm_L")
            self.assertEqual(slots[arm["uuid"]], "L0_" + name)
            self.assertEqual(arm["to"][0] - arm["from"][0], width)
            self.assertFalse(arm["export"])

    def test_reused_element(self):
        root = self.model["outliner"][0]
        root["children"][1]["children"].append(self.model["elements"][0]["uuid"])
        with self.assertRaisesRegex(ValueError, "Repeated"):
            armor.structure(self.model)

    def test_mismatched_feet(self):
        foot = next(g for g in self.model["groups"] if g["name"] == "foot_R")
        foot["origin"][0] += 1
        with self.assertRaisesRegex(ValueError, "leg/foot"):
            armor.structure(self.model)

    def test_collision_and_stretch(self):
        faces = self.model["elements"][0]["faces"]
        faces["south"]["uv"] = faces["north"]["uv"][:]
        with self.assertRaisesRegex(ValueError, "overlap"):
            armor.validate(self.model, 8, 2)
        faces["south"]["uv"][2] -= 1
        with self.assertRaisesRegex(ValueError, "expected"):
            armor.validate(self.model, 8, 2)

    def test_patch_scope(self):
        base = armor.load(CLASSIC)
        cube = next(c for c in self.model["elements"] if c["name"] == "brow")
        cube["from"][2] -= 0.01
        self.assertEqual(armor.compare(base, self.model, "head"), ["brow"])
        self.model["elements"][-1]["rotation"][0] += 1
        with self.assertRaisesRegex(ValueError, "outside head"):
            armor.compare(base, self.model, "head")

    def test_editor_defaults_are_not_geometry_changes(self):
        base = armor.load(CLASSIC)
        self.model["groups"][0].update(isOpen=True, scope=0, shade=True)
        self.model["textures"][0].update(saved=False, render_sides="auto")
        self.model["elements"][0].pop("rotation")
        self.assertEqual(armor.compare(base, self.model, "head"), [])
        self.model["groups"][0]["origin"][1] += 1
        with self.assertRaisesRegex(ValueError, "group"):
            armor.compare(base, self.model, "head")

    def test_projected_joint(self):
        # A rotated offset from a nonzero pivot meets B at (1, 3, 0).
        a = dict(uuid="a", name="a", origin=[1, 2, 0], rotation=[0, 0, 90],
                 **{"from": [2, 1, 0], "to": [4, 2, 1]})
        b = dict(uuid="b", name="b", origin=[2, 2, 0],
                 **{"from": [1, 2, 0], "to": [3, 3, 1]})
        result = next(armor.joints({"elements": [a, b]}, {"a": 1, "b": 1}, ("a", "b")))
        self.assertAlmostEqual(float(result.split()[-1]), 0)

    def test_uv_grid_matches_paint_copy(self):
        grid = armor.load(CLASSIC)
        pattern = armor.pack(grid, 4, 1, 512, True, "grid.png")
        blank = armor.pack(self.model, 4, 1, 512, False, "paint.png")
        self.assertNotEqual(pattern, blank)
        self.assertEqual(grid["elements"], self.model["elements"])
        armor.validate(grid, 4, 1)
        with self.assertRaisesRegex(ValueError, "Atlas full"):
            armor.pack(grid, 8, 2, 128, False, "tiny.png")

    def test_no_overwrite_and_wrong_external_texture(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "out"
            src = Path(td) / "input.bbmodel"
            src.write_bytes(CLASSIC.read_bytes())
            cmd = [sys.executable, "-B", armor.__file__, "pack", str(src), str(path)]
            subprocess.run(cmd, check=True, capture_output=True)
            saved = armor.load(path / "armor.bbmodel")
            tex = path / "atlas.png"
            armor.validate(saved, 8, 2, tex)
            tex.write_bytes(b"keep existing data")
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(tex.read_bytes(), b"keep existing data")
            self.assertEqual(src.read_bytes(), CLASSIC.read_bytes())
            with self.assertRaisesRegex(ValueError, "External PNG"):
                armor.validate(saved, 8, 2, tex)


class CollectionTests(unittest.TestCase):
    def test_approved_references(self):
        directory = ROOT / "references" / "armor"
        for item in armor.load(directory / "manifest.json").values():
            self.assertEqual(hashlib.sha256((directory / item["file"]).read_bytes()).hexdigest(),
                             item["sha256"])

    def test_local_collection(self):
        # Private production outputs need not be present in a portable checkout.
        names = armor.load(ROOT / "references" / "armor" / "manifest.json")
        paths = [ROOT / "projects" / name for name in names]
        if not any(p.exists() for p in paths):
            self.skipTest("No local production assets")
        for path in paths:
            if not path.exists():
                continue
            with self.subTest(material=path.name):
                model = armor.load(path / "armor.bbmodel")
                armor.validate(model, 8, 2, path / "textures" / (path.name + ".png"))
                for view in ("front", "back", "side", "three-quarter"):
                    preview = path / "previews" / (view + ".png")
                    self.assertTrue(preview.read_bytes().startswith(armor.PNG))
                self.assertTrue((path / "review.md").is_file())


if __name__ == "__main__":
    unittest.main()
