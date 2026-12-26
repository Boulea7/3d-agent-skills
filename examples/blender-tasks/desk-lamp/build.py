"""Build the desk-lamp evaluation task in Blender 5.x."""

import argparse
import math
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
parser.add_argument("--fixed", action="store_true")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
scene.render.engine = "BLENDER_WORKBENCH"


def material(name, color, roughness, fixed=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = 0.2
    bsdf.inputs["Roughness"].default_value = roughness
    if fixed:
        noise = mat.node_tree.nodes.new("ShaderNodeTexNoise")
        noise.inputs["Scale"].default_value = 5.0
        ramp = mat.node_tree.nodes.new("ShaderNodeValToRGB")
        bump = mat.node_tree.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.12
        mat.node_tree.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
        mat.node_tree.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
        mat.node_tree.links.new(noise.outputs["Fac"], bump.inputs["Height"])
        mat.node_tree.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def cube(name, location, scale, mat):
    bpy.ops.mesh.primitive_cube_add(size=2, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


metal = material("Lamp metal", (0.12, 0.16, 0.2), 0.28, args.fixed)
shade_mat = material("Shade enamel", (0.05, 0.25, 0.65), 0.32, args.fixed)
base = cube("Base", (0, 0, 0.8), (3.0, 2.2, 0.8), metal)
arm = cube("Arm", (0, 0, 5.0), (0.45, 0.45, 3.5), metal)
shade = cube("Shade", (0, 0, 8.2), (2.2, 1.6, 0.35), shade_mat)
shade.rotation_euler[1] = math.radians(25 if args.fixed else 0)
bpy.ops.object.transform_apply(location=False, rotation=False, scale=False)

bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24, ring_count=12, radius=0.65, location=(0, 0, 7.65)
)
bulb = bpy.context.object
bulb.name = "Bulb"
bulb.data.materials.append(material("Bulb glass", (0.8, 0.8, 0.6), 0.18, args.fixed))

bpy.ops.object.light_add(type="AREA", location=(4.0, -4.0, 10.0))
key = bpy.context.object
key.name = "KeyLight"
key.data.energy = 700 if args.fixed else 0
key.data.shape = "DISK"
key.data.size = 4.0
key.rotation_euler = (math.radians(25), 0, math.radians(35))

bpy.ops.object.camera_add(location=(16, -20, 12))
camera = bpy.context.object
camera.name = "Camera"
scene.camera = camera

bpy.ops.wm.save_as_mainfile(
    filepath=str(args.out / ("fixed.blend" if args.fixed else "baseline.blend"))
)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.export_scene.gltf(
    filepath=str(args.out / ("fixed.glb" if args.fixed else "baseline.glb")),
    export_format="GLB",
    export_apply=True,
)
print("wrote", args.out, "fixed=", args.fixed)
