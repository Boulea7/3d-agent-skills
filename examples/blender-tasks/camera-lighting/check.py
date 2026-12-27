"""Check the active camera, two area lights and the exported subject."""

import argparse
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view

parser = argparse.ArgumentParser()
parser.add_argument("--blend", type=Path, required=True)
parser.add_argument("--glb", type=Path)
parser.add_argument("--expect", choices=("baseline", "fixed"), default="fixed")
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
glb = (args.glb or args.blend.with_suffix(".glb")).resolve()
if not bpy.app.background or not args.blend.is_file():
    raise SystemExit("Run in background mode with an existing .blend file")
try:
    bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), use_scripts=False)
except RuntimeError as exc:
    raise SystemExit(f"Cannot open scene: {exc}") from exc
scene = bpy.context.scene
bpy.context.view_layer.update()
fixed = args.expect == "fixed"
issues = []
values = {}


def subject_points(error="missing_subject"):
    obj = bpy.context.scene.objects.get("Subject")
    if not obj or obj.type != "MESH" or obj.hide_render or not obj.data.polygons:
        raise SystemExit(f"FAIL {error}")
    evaluated = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return [evaluated.matrix_world @ v.co for v in evaluated.data.vertices]


def signature(points):
    # GLB export may split vertices along UV seams.
    return {tuple(round(x, 4) for x in p) for p in points}


points = subject_points()
# UV sphere has two poles and eleven rings of 24 vertices.
original = signature(points)
if (
    abs(scene.unit_settings.scale_length - 1) > 1e-6
    or len(original) != 2 + 24 * 11
    or any(abs(p.length - 1.5) > 0.001 for p in points)
):
    issues.append("subject_changed")
target = scene.objects.get("CameraTarget")
if (
    not target
    or target.type != "EMPTY"
    or target.matrix_world.translation.length > 0.001
):
    raise SystemExit("FAIL camera_target_changed")
camera = scene.camera
if (
    not camera
    or camera.type != "CAMERA"
    or camera.name != "Camera"
    or camera.data.type != "PERSP"
):
    raise SystemExit("FAIL active_camera_missing")
lens = values["camera_lens"] = camera.data.lens
if abs(lens - (50 if fixed else 24)) > (2 if fixed else 0.1):
    issues.append(f"camera_lens={lens}")
if not any(
    c.type == "TRACK_TO" and c.target == target and not c.mute and c.influence == 1
    for c in camera.constraints
):
    issues.append("camera_track_missing")
for point in points:
    x, y, z = world_to_camera_view(scene, camera, point)
    if not (
        0 <= x <= 1
        and 0 <= y <= 1
        and camera.data.clip_start <= z <= camera.data.clip_end
    ):
        issues.append("subject_out_of_frame")
        break

for name, label, minimum in [
    ("WarmKey", "warm_key", 800),
    ("CoolFill", "cool_fill", 150),
]:
    light = scene.objects.get(name)
    if (
        not light
        or light.type != "LIGHT"
        or light.data.type != "AREA"
        or light.hide_render
    ):
        issues.append(f"{label}_missing")
        continue
    energy = values[f"{label}_energy"] = light.data.energy
    if (fixed and energy < minimum) or (not fixed and energy != 0):
        issues.append(f"{label}_energy={energy}")
    red, _, blue = light.data.color
    values[label] = red > 1.5 * blue if name == "WarmKey" else blue > 1.5 * red
    if not values[label]:
        issues.append(f"{label}_color")
    toward = target.matrix_world.translation - light.matrix_world.translation
    axis = -light.matrix_world.col[2].xyz.normalized()
    if toward.length <= 1.5 or toward.normalized().dot(axis) < 0.99:
        issues.append(f"{label}_direction")

if scene.render.engine == "BLENDER_WORKBENCH":
    issues.append("scene_lights_ignored")
if not glb.is_file():
    issues.append("missing_glb")
else:
    with glb.open("rb") as stream:
        if stream.read(4) != b"glTF":
            raise SystemExit("FAIL invalid_glb")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        if "FINISHED" not in bpy.ops.import_scene.gltf(filepath=str(glb)):
            raise RuntimeError("import cancelled")
    except (RuntimeError, ValueError, OSError) as exc:
        raise SystemExit(f"FAIL glb_import_failed={exc}") from exc
    meshes = [o.name for o in bpy.context.scene.objects if o.type == "MESH"]
    if (
        meshes != ["Subject"]
        or signature(subject_points("glb_subject_changed")) != original
    ):
        issues.append("glb_subject_changed")
if issues:
    raise SystemExit("FAIL " + "; ".join(issues))
print("PASS", {**values, "glb_checked": True})
