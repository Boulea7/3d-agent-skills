"""Check perspective clipping, framing and the center sightline."""

import argparse
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True, type=Path)
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background or not args.blend.is_file():
    raise SystemExit("Run in background mode with an existing .blend file")
try:
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), use_scripts=False)
except RuntimeError as exc:
    raise SystemExit(f"Cannot open scene: {exc}") from exc
scene = bpy.context.scene
camera = scene.camera
obj = scene.objects.get("Target")
if not camera or camera.type != "CAMERA" or camera.data.type != "PERSP":
    raise SystemExit("FAIL missing_camera")
if not obj or obj.type != "MESH" or obj.hide_render or not obj.data.polygons:
    raise SystemExit("FAIL missing_target")

depsgraph = bpy.context.evaluated_depsgraph_get()
coords = [
    world_to_camera_view(scene, camera, obj.matrix_world @ Vector(v))
    for v in obj.bound_box
]
near, far = camera.data.clip_start, camera.data.clip_end
depths = [v.z for v in coords]
if not (near <= min(depths) and max(depths) <= far):
    raise SystemExit(
        f"FAIL target_clipped=depth:{min(depths):.2f}..{max(depths):.2f},clip:{near:.2f}..{far:.2f}"
    )
if not all(0 <= v.x <= 1 and 0 <= v.y <= 1 for v in coords):
    raise SystemExit("FAIL target_out_of_frame")

# Start on the near plane so geometry behind it does not block the test.
origin = camera.matrix_world.translation
delta = obj.matrix_world.translation - origin
depth = world_to_camera_view(scene, camera, obj.matrix_world.translation).z
ray_start = origin + delta * (near / depth)
hit = scene.ray_cast(depsgraph, ray_start, delta.normalized(), distance=delta.length)[4]
if hit != obj:
    raise SystemExit(f"FAIL target_occluded={hit.name if hit else 'no_hit'}")
print(
    "PASS",
    {
        "clip_end": far,
        "depth_range": (round(min(depths), 2), round(max(depths), 2)),
        "center_hit": hit.name,
    },
)
