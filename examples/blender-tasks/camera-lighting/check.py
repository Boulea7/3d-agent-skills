"""Check camera and lighting claims in a clean Blender process."""

import argparse
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", type=Path, required=True)
parser.add_argument("--glb", type=Path)
parser.add_argument("--expect", choices=("baseline", "fixed"), default="fixed")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
bpy.ops.wm.open_mainfile(filepath=str(args.blend))
issues = []

camera = bpy.data.objects.get("Camera")
lens = camera.data.lens if camera and camera.type == "CAMERA" else None
if args.expect == "fixed" and (lens is None or not 48 <= lens <= 52):
    issues.append(f"camera_lens={lens}, expected=50")
if args.expect == "baseline" and (lens is None or abs(lens - 24) > 0.1):
    issues.append(f"baseline_lens_changed={lens}")


def energy(name):
    obj = bpy.data.objects.get(name)
    return obj.data.energy if obj and obj.type == "LIGHT" else None


key_energy = energy("WarmKey")
fill_energy = energy("CoolFill")
if args.expect == "fixed" and (key_energy is None or key_energy < 800):
    issues.append(f"warm_key_energy={key_energy}")
if args.expect == "fixed" and (fill_energy is None or fill_energy < 150):
    issues.append(f"cool_fill_energy={fill_energy}")

key = bpy.data.objects.get("WarmKey")
fill = bpy.data.objects.get("CoolFill")
warm_ok = bool(key and key.data.color[0] > key.data.color[2] * 1.5)
cool_ok = bool(fill and fill.data.color[2] > fill.data.color[0] * 1.5)
if args.expect == "fixed" and not warm_ok:
    issues.append("warm_key_color_missing")
if args.expect == "fixed" and not cool_ok:
    issues.append("cool_fill_color_missing")

glb_path = args.glb or args.blend.with_suffix(".glb")
glb_checked = False
if not glb_path.is_file():
    issues.append(f"missing_glb={glb_path}")
else:
    try:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.ops.import_scene.gltf(filepath=str(glb_path))
        imported = {obj.name for obj in bpy.context.scene.objects if obj.type == "MESH"}
        if "Subject" not in imported:
            issues.append("glb_missing=Subject")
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
        "camera_lens": lens,
        "warm_key_energy": key_energy,
        "cool_fill_energy": fill_energy,
        "warm_key": warm_ok,
        "cool_fill": cool_ok,
        "glb_checked": glb_checked,
    },
)
