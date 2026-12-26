"""Build a deliberately weak or repaired PBR material in headless Blender."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
p.add_argument("--fixed", action="store_true")
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
ns.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = "BLENDER_WORKBENCH"
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=3)
obj = bpy.context.object
obj.name = "EnamelPanel"
mat = bpy.data.materials.new("Enamel")
mat.use_nodes = True
bs = mat.node_tree.nodes.get("Principled BSDF")
bs.inputs["Base Color"].default_value = (0.02, 0.18, 0.8, 1)
bs.inputs["Roughness"].default_value = 0.28
bs.inputs["Metallic"].default_value = 0.0
if ns.fixed:
    noise = mat.node_tree.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 7.0
    ramp = mat.node_tree.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.35
    ramp.color_ramp.elements[1].position = 0.7
    bump = mat.node_tree.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.16
    mat.node_tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    mat.node_tree.links.new(ramp.outputs["Color"], bs.inputs["Roughness"])
    mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    mat.node_tree.links.new(bump.outputs["Normal"], bs.inputs["Normal"])
obj.data.materials.append(mat)
bpy.ops.wm.save_as_mainfile(
    filepath=str(ns.out / ("fixed.blend" if ns.fixed else "bad.blend"))
)
print("wrote", ns.out / ("fixed.blend" if ns.fixed else "bad.blend"))
