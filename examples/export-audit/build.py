"""Build a tiny export-audit asset for Agent 3D delivery checks."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
ns.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01  # one Blender unit is one centimetre


def mat(name, color, metallic=0.0, roughness=0.4):
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    bs = m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value = (*color, 1)
    bs.inputs["Metallic"].default_value = metallic
    bs.inputs["Roughness"].default_value = roughness
    return m


# A handle and two end caps expose common transform, naming and export failures.
bpy.ops.mesh.primitive_cylinder_add(
    vertices=32, radius=1.2, depth=8.0, location=(0, 0, 0)
)
handle = bpy.context.object
handle.name = "Handle__A"
handle.data.materials.append(mat("Rubber", (0.04, 0.06, 0.08), roughness=0.62))
bev = handle.modifiers.new("Small edge radius", "BEVEL")
bev.width = 0.12
bev.segments = 3
bpy.context.view_layer.objects.active = handle
bpy.ops.object.modifier_apply(modifier=bev.name)

for x, name in [(-4.05, "Cap__L"), (4.05, "Cap__R")]:
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=32, radius=1.48, depth=0.28, location=(x, 0, 0)
    )
    cap = bpy.context.object
    cap.name = name
    cap.data.materials.append(
        mat("Aluminum", (0.28, 0.32, 0.36), metallic=0.82, roughness=0.25)
    )
    bevel = cap.modifiers.new("Cap edge", "BEVEL")
    bevel.width = 0.08
    bevel.segments = 2
    bpy.context.view_layer.objects.active = cap
    bpy.ops.object.modifier_apply(modifier=bevel.name)

for obj in bpy.context.scene.objects:
    if obj.type == "MESH":
        obj.select_set(True)
        obj.rotation_mode = "XYZ"
        obj.location = tuple(round(v, 6) for v in obj.location)
        obj.scale = (1, 1, 1)

bpy.ops.wm.save_as_mainfile(filepath=str(ns.out / "asset.blend"))
for obj in bpy.context.selected_objects:
    obj.select_set(False)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=str(ns.out / "asset.glb"), export_format="GLB", export_apply=True
)
print("wrote", ns.out / "asset.glb")
