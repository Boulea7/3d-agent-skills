"""Build a deliberately floating prop. Add --fixed for the repaired artifact."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
parser.add_argument("--fixed", action="store_true")
ns = parser.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
ns.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0


def cube(name, dimensions, location, color):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    mat = bpy.data.materials.new(f"{name} material")
    mat.diffuse_color = (*color, 1)
    obj.data.materials.append(mat)
    return obj


cube("Base", (4.0, 2.0, 1.0), (0, 0, 0.5), (0.12, 0.16, 0.2))
handle_z = 1.75 if not ns.fixed else 1.25
cube("Handle", (1.0, 1.0, 0.5), (0, 0, handle_z), (0.8, 0.35, 0.08))
scene["failure_mode"] = "floating_handle" if not ns.fixed else "repaired_contact"
bpy.ops.wm.save_as_mainfile(filepath=str(ns.out / "scene.blend"))
print("wrote", ns.out / "scene.blend", "fixed=" + str(ns.fixed))
