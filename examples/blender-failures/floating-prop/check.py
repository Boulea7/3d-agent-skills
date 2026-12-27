"""Check the Base/Handle contact in a Blender file."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "scene.blend"
)
ns = parser.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=str(ns.blend), use_scripts=False)


def bounds(name):
    obj = bpy.context.scene.objects.get(name)
    if not obj or obj.type != "MESH" or not obj.data.vertices:
        print(f"FAIL missing_mesh={name}")
        raise SystemExit(1)
    coords = [obj.matrix_world @ v.co for v in obj.data.vertices]
    return [(min(axis), max(axis)) for axis in zip(*coords)]


base = bounds("Base")
handle = bounds("Handle")
gap = (handle[2][0] - base[2][1]) * bpy.context.scene.unit_settings.scale_length
if gap > 0.01:
    print(f"FAIL floating_handle gap={gap:.3f}m")
    raise SystemExit(1)
if gap < -0.01:
    print(f"FAIL penetrating_handle gap={gap:.3f}m")
    raise SystemExit(1)
for (lo, hi), (a, b) in zip(base[:2], handle[:2]):
    if max(lo, a) >= min(hi, b):
        print("FAIL unsupported_handle")
        raise SystemExit(1)
print(f"PASS contact gap={gap:.3f}m")
