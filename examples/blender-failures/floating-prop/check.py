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
bpy.ops.wm.open_mainfile(filepath=str(ns.blend))
base = bpy.data.objects["Base"]
handle = bpy.data.objects["Handle"]
base_top = max((base.matrix_world @ v.co).z for v in base.data.vertices)
handle_bottom = min((handle.matrix_world @ v.co).z for v in handle.data.vertices)
gap = handle_bottom - base_top
if gap > 0.01:
    print(f"FAIL floating_handle gap={gap:.3f}m")
    raise SystemExit(1)
print(f"PASS contact gap={gap:.3f}m")
