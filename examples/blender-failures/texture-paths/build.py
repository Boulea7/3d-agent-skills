"""Build a missing texture-channel failure and repaired scene."""

import argparse
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path("out"))
parser.add_argument("--fixed", action="store_true")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add()
obj = bpy.context.object
obj.name = "TexturedAsset"
mat = bpy.data.materials.new("TexturedMaterial")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
if args.fixed:
    image = bpy.data.images.new("PackedBaseColor", width=2, height=2)
    # Write pixels so pack() embeds image bytes rather than a generator setting.
    image.pixels[:] = [0.1, 0.35, 0.8, 1.0] * 4
    image.pack()
    tex = mat.node_tree.nodes.new("ShaderNodeTexImage")
    tex.name = "BaseColorTexture"
    tex.image = image
    mat.node_tree.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
obj.data.materials.append(mat)
bpy.ops.wm.save_as_mainfile(
    filepath=str(args.out / ("fixed.blend" if args.fixed else "bad.blend"))
)
