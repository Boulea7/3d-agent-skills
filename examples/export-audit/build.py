"""Make a handle with two end caps. All coordinates are in metres."""

import argparse
import sys
from pathlib import Path

import bpy

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
out = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
).out.resolve()
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.scene.unit_settings.system = "METRIC"


def material(name, color, metallic, roughness):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    inputs = mat.node_tree.nodes["Principled BSDF"].inputs
    inputs["Base Color"].default_value = (*color, 1)
    inputs["Metallic"].default_value = metallic
    inputs["Roughness"].default_value = roughness
    return mat


def cylinder(name, radius, depth, z, edge, mat):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=radius, depth=depth, location=(0, 0, z)
    )
    obj = bpy.context.object
    obj.name = name
    obj.data.materials.append(mat)
    bevel = obj.modifiers.new("Edge radius", "BEVEL")
    bevel.width = edge
    bevel.segments = 3
    bpy.ops.object.modifier_apply(modifier=bevel.name)


rubber = material("Rubber", (0.04, 0.06, 0.08), 0, 0.62)
aluminum = material("Aluminum", (0.28, 0.32, 0.36), 0.82, 0.25)
cylinder("Handle__A", 0.012, 0.080, 0, 0.0012, rubber)
cylinder("Cap__L", 0.0148, 0.0028, -0.0414, 0.0008, aluminum)
cylinder("Cap__R", 0.0148, 0.0028, 0.0414, 0.0008, aluminum)
bpy.ops.wm.save_as_mainfile(filepath=str(out / "asset.blend"))
bpy.ops.export_scene.gltf(filepath=str(out / "asset.glb"), export_format="GLB")
print("wrote", out / "asset.glb")
