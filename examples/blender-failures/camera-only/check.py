"""Check that a scene includes an unseen-camera review and a visible cable."""

import argparse
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "scene.blend"
)
ns = parser.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=str(ns.blend), use_scripts=False)
scene = bpy.context.scene
rear = scene.objects.get("RearCheck")
cable = scene.objects.get("Cable")
issues = []
if not rear or rear.type != "CAMERA":
    issues.append("missing_rear_camera")
if not cable or cable.type != "MESH" or cable.hide_render:
    issues.append("cable_not_rendered")
if not issues:
    origin = rear.matrix_world.translation
    target = cable.matrix_world.translation
    x, y, depth = world_to_camera_view(scene, rear, target)
    if origin.y <= target.y or not (
        0 < x < 1 and 0 < y < 1 and rear.data.clip_start < depth < rear.data.clip_end
    ):
        issues.append("cable_outside_rear_frame")
    else:
        hit = scene.ray_cast(
            bpy.context.evaluated_depsgraph_get(), origin, target - origin
        )
        if hit[4] != cable:
            issues.append("cable_occluded")
if issues:
    print("FAIL " + ", ".join(issues))
    raise SystemExit(1)
print("PASS rear camera and cable visibility")
