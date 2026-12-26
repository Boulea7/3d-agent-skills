"""Check the desk-lamp task in a clean Blender process."""

import argparse
import math
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", type=Path, required=True)
parser.add_argument("--glb", type=Path, help="GLB to reopen after scene checks")
parser.add_argument("--expect", choices=("baseline", "fixed"), default="fixed")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
bpy.ops.wm.open_mainfile(filepath=str(args.blend))
issues = []
shade = bpy.data.objects.get("Shade")
if shade is None:
    issues.append("missing_Shade")
    shade_angle = None
else:
    shade_angle = round(math.degrees(shade.rotation_euler[1]), 2)
    if args.expect == "fixed" and not 23 <= shade_angle <= 27:
        issues.append(f"shade_angle={shade_angle:.2f}, expected=25")
    if args.expect == "baseline" and abs(shade_angle) > 0.1:
        issues.append(f"baseline_changed={shade_angle:.2f}")
mat = bpy.data.materials.get("Shade enamel")
bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat else None
roughness_linked = bool(
    mat
    and bsdf
    and any(
        link.to_node == bsdf and link.to_socket.name == "Roughness"
        for link in mat.node_tree.links
    )
)
if args.expect == "fixed" and not roughness_linked:
    issues.append("roughness_not_linked")
key = bpy.data.objects.get("KeyLight")
key_energy = key.data.energy if key else None
if args.expect == "fixed" and (key is None or key_energy < 100):
    issues.append("directional_key_missing")

glb_path = args.glb or args.blend.with_suffix(".glb")
glb_checked = False
if not glb_path.is_file():
    issues.append(f"missing_glb={glb_path}")
else:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(glb_path))
        imported = {obj.name for obj in bpy.context.scene.objects if obj.type == "MESH"}
        required = {"Base", "Arm", "Shade", "Bulb"}
        missing = sorted(required - imported)
        if missing:
            issues.append("glb_missing=" + ",".join(missing))
        else:
            glb_checked = True
    except RuntimeError as exc:
        issues.append(f"glb_import_failed={exc}")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print(
    "PASS",
    {
        "shade_angle": shade_angle,
        "roughness_linked": roughness_linked,
        "key_energy": key_energy,
        "glb_checked": glb_checked,
    },
)
