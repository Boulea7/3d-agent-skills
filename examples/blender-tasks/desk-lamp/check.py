"""Reopen a lamp and compare its geometry with a fresh GLB import."""

import argparse
import math
import sys
from pathlib import Path

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector


def mesh_signature():
    # Seam splits change vertex counts in glTF. Compare distinct positions instead.
    result = {}
    for obj in bpy.context.scene.objects:
        if obj.type == "MESH":
            points = {
                tuple(round(x, 5) for x in obj.matrix_world @ v.co)
                for v in obj.data.vertices
            }
            result[obj.name] = (points, len(obj.data.loop_triangles))
    return result


def same_shape(obj, size):
    # A matching bounding box alone would let a cube replace the bulb.
    mesh = obj.data
    if obj.name == "Bulb":
        return (
            len(mesh.vertices) == 266
            and len(mesh.loop_triangles) == 528
            and all(abs(v.co.length * 1000 - 6.5) < 0.01 for v in mesh.vertices)
        )
    corners = {tuple(round(x * 2000, 2) for x in v.co) for v in mesh.vertices}
    return (
        len(corners) == 8
        and len(mesh.loop_triangles) == 12
        and all(tuple(map(abs, point)) == size for point in corners)
    )


def aimed(obj, point):
    axis = -obj.matrix_world.col[2].xyz.normalized()
    return axis.dot((Vector(point) - obj.matrix_world.translation).normalized()) > 0.999


def noise_linked(mat):
    if not mat or not mat.node_tree:
        return False
    output = mat.node_tree.get_output_node("CYCLES")
    if not output or not output.inputs["Surface"].is_linked:
        return False
    shader = output.inputs["Surface"].links[0].from_node
    if (
        shader.type != "BSDF_PRINCIPLED"
        or shader.mute
        or not shader.inputs["Roughness"].is_linked
    ):
        return False
    link = shader.inputs["Roughness"].links[0]
    node = link.from_node
    return (
        node.type == "TEX_NOISE"
        and not node.mute
        and link.from_socket == node.outputs["Fac"]
        and node.noise_dimensions == "3D"
        and not node.inputs["Vector"].is_linked
        and not node.inputs["Scale"].is_linked
        and node.inputs["Scale"].default_value > 0
    )


parser = argparse.ArgumentParser()
parser.add_argument("--blend", type=Path, required=True)
parser.add_argument("--glb", type=Path)
parser.add_argument("--expect", choices=("baseline", "fixed"), default="fixed")
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
glb = (args.glb or args.blend.with_suffix(".glb")).resolve()
if not args.blend.is_file():
    parser.error(f"missing_blend={args.blend}")
bpy.ops.wm.open_mainfile(filepath=str(args.blend.resolve()), use_scripts=False)
scene = bpy.context.scene
issues = []
fixed = args.expect == "fixed"
# World-space centres and unrotated sizes in millimetres.
parts = {
    "Base": ((0, 0, 8), (60, 44, 16)),
    "Arm": ((-13, 0, 50), (9, 9, 70)),
    "Shade": ((0, 0, 82), (44, 32, 7)),
    "Bulb": ((0, 0, 74), (13, 13, 13)),
}
source = mesh_signature()
if set(source) != set(parts) or abs(scene.unit_settings.scale_length - 1) > 1e-6:
    issues.append("mesh_or_units_changed")
for name, (center, size) in parts.items():
    obj = scene.objects.get(name)
    if (
        name not in source
        or obj.hide_render
        or obj.modifiers
        or not same_shape(obj, size)
        or any(
            abs(angle) > 1e-4
            for i, angle in enumerate(obj.matrix_world.to_euler())
            if name != "Shade" or i != 1
        )
        or (1000 * obj.matrix_world.translation - Vector(center)).length > 0.01
        or (1000 * obj.dimensions - Vector(size)).length > 0.01
    ):
        issues.append(f"changed_{name}")
camera = scene.camera
if (
    not camera
    or camera.type != "CAMERA"
    or camera.data.type != "PERSP"
    or camera.data.shift_x != 0
    or camera.data.shift_y != 0
    or camera.data.sensor_width != 36
    or (camera.matrix_world.translation - Vector((0.135, -0.27, 0.055))).length > 1e-5
    or not aimed(camera, (0, 0, 0.045))
    or camera.data.lens != 50
):
    issues.append("camera_changed")
else:
    for positions, _ in source.values():
        frame = (world_to_camera_view(scene, camera, Vector(p)) for p in positions)
        if not all(
            0 <= x <= 1
            and 0 <= y <= 1
            and camera.data.clip_start <= z <= camera.data.clip_end
            for x, y, z in frame
        ):
            issues.append("lamp_out_of_frame")
            break

shade = scene.objects.get("Shade")
shade_angle = math.degrees(shade.matrix_world.to_euler().y) if shade else 0
if fixed and not 23 <= shade_angle <= 27:
    issues.append(f"shade_angle={shade_angle:z.2f}, expected=25")
if not fixed and abs(shade_angle) > 0.1:
    issues.append(f"baseline_changed={shade_angle:.2f}")
roughness_linked = bool(
    shade and len(shade.material_slots) == 1 and noise_linked(shade.active_material)
)
if fixed and not roughness_linked:
    issues.append("roughness_not_linked")
key = scene.objects.get("KeyLight")
key_energy = key.data.energy if key and key.type == "LIGHT" else 0
if fixed and (
    scene.render.engine == "BLENDER_WORKBENCH"
    or key_energy < 100
    or key.data.type != "AREA"
    or key.hide_render
    or max(key.data.color) == 0
    or not aimed(key, (0, 0, 0.082))
):
    issues.append("directional_key_missing")
if not fixed and (roughness_linked or key_energy):
    issues.append("baseline_material_or_light_changed")

if not glb.is_file():
    issues.append(f"missing_glb={glb}")
else:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    try:
        imported = "FINISHED" in bpy.ops.import_scene.gltf(filepath=str(glb))
    except (RuntimeError, ValueError, OSError) as exc:
        raise SystemExit(f"FAIL glb_import_failed={exc}") from exc
    if not imported or mesh_signature() != source:
        issues.append("glb_geometry_mismatch")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print(
    "PASS",
    {
        "shade_angle": round(shade_angle, 2),
        "roughness_linked": roughness_linked,
        "key_energy": key_energy,
        "glb_checked": True,
    },
)
