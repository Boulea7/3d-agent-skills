"""Build the miniature lamp using metres in both Blender and glTF."""

import argparse
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
parser.add_argument("--fixed", action="store_true")
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.engine = "CYCLES"
scene.world = bpy.data.worlds.new("Studio")
scene.world.color = (0.22, 0.22, 0.22)


def material(name, color, roughness):
    mat = bpy.data.materials.new(name)
    if not mat.node_tree:
        mat.use_nodes = True
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = (*color, 1)
    bsdf.inputs["Metallic"].default_value = 0.2
    bsdf.inputs["Roughness"].default_value = roughness
    return mat


def cube(name, location, dimensions, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.data.materials.append(mat)
    return obj


metal = material("Lamp metal", (0.12, 0.16, 0.2), 0.28)
enamel = material("Shade enamel", (0.05, 0.25, 0.65), 0.32)
cube("Base", (0, 0, 0.008), (0.060, 0.044, 0.016), metal)
cube("Arm", (-0.013, 0, 0.050), (0.009, 0.009, 0.070), metal)
shade = cube("Shade", (0, 0, 0.082), (0.044, 0.032, 0.007), enamel)
if args.fixed:
    shade.rotation_euler.y = math.radians(25)
    graph = enamel.node_tree
    noise = graph.nodes.new("ShaderNodeTexNoise")
    graph.links.new(
        noise.outputs["Fac"], graph.nodes["Principled BSDF"].inputs["Roughness"]
    )

bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24, ring_count=12, radius=0.0065, location=(0, 0, 0.074)
)
bulb = bpy.context.object
bulb.name = "Bulb"
bulb.data.materials.append(material("Bulb glass", (0.8, 0.8, 0.6), 0.18))

bpy.ops.object.light_add(type="AREA", location=(2, -2, 4))
key = bpy.context.object
key.name = "KeyLight"
key.data.energy = 700 if args.fixed else 0
key.data.shape = "DISK"
key.data.size = 2
key.rotation_euler = (shade.location - key.location).to_track_quat("-Z", "Y").to_euler()

bpy.ops.object.camera_add(location=(0.135, -0.27, 0.055))
camera = bpy.context.object
camera.name = "Camera"
camera.data.clip_start = 0.001
camera.rotation_euler = (
    (Vector((0, 0, 0.045)) - camera.location).to_track_quat("-Z", "Y").to_euler()
)
scene.camera = camera

stem = args.out.resolve() / ("fixed" if args.fixed else "baseline")
bpy.ops.wm.save_as_mainfile(filepath=str(stem.with_suffix(".blend")))
bpy.ops.export_scene.gltf(
    filepath=str(stem.with_suffix(".glb")), export_format="GLB", export_apply=True
)
