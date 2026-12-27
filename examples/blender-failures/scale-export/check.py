"""Check applied transforms and expected dimensions in a clean Blender process."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "bad.blend"
)
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
bpy.ops.wm.open_mainfile(filepath=str(ns.blend), use_scripts=False)
obj = bpy.context.scene.objects.get("ExportPart")
if not obj or obj.type != "MESH" or not obj.data.polygons:
    raise SystemExit("FAIL missing ExportPart")
issues = []
scale = tuple(round(v, 5) for v in obj.scale)
if scale != (1, 1, 1):
    issues.append(f"unapplied_scale={scale}")
dims = tuple(round(v, 5) for v in obj.dimensions)
if dims != (4, 1, 2):
    issues.append(f"dimensions={dims}, expected=(4, 1, 2)")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print("PASS", {"scale": scale, "dimensions": dims})
