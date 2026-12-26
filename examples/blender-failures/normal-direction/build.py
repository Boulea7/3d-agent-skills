"""Create a deliberately broken cube with one inward face."""

import argparse
import sys
from pathlib import Path

import bmesh
import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
obj = bpy.context.object
obj.name = "NormalFailureCube"
mesh = obj.data
bm = bmesh.new()
bm.from_mesh(mesh)
face = min(bm.faces, key=lambda item: item.index)
face.normal_flip()
bm.to_mesh(mesh)
bm.free()
mesh.update()
bpy.ops.wm.save_as_mainfile(filepath=str(args.out / "bad.blend"))
print("wrote", args.out / "bad.blend", "with one inward face")
