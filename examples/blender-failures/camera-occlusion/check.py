"""Check that the target is within the active camera clip range."""

import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
args = parser.parse_args(argv)
bpy.ops.wm.open_mainfile(filepath=args.blend)
scene = bpy.context.scene
camera = scene.camera
obj = bpy.data.objects.get("Target")
issues = []
if camera is None:
    issues.append("missing_camera")
if obj is None:
    issues.append("missing_target")
if camera and obj:
    distance = (obj.location - camera.location).length
    if camera.data.clip_end < distance:
        issues.append(
            f"target_clipped=distance:{distance:.2f},clip_end:{camera.data.clip_end:.2f}"
        )
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print("PASS", {"clip_end": camera.data.clip_end, "target_distance": round(distance, 2)})
