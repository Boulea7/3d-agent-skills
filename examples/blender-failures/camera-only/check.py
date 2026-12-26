"""Check that a scene includes an unseen-camera review and a visible cable."""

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
issues = []
if "RearCheck" not in {obj.name for obj in bpy.data.objects if obj.type == "CAMERA"}:
    issues.append("missing_rear_camera")
cable = bpy.data.objects.get("Cable")
if cable is None or cable.hide_render:
    issues.append("cable_not_rendered")
if issues:
    print("FAIL " + ", ".join(issues))
    raise SystemExit(1)
print("PASS rear camera and cable visibility")
