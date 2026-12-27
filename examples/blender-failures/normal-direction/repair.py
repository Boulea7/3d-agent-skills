"""Flip inward faces and save a repaired Blender file."""

import argparse
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "bad.blend"
)
parser.add_argument(
    "--out", type=Path, default=Path(__file__).parent / "out" / "fixed.blend"
)
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=str(args.blend), use_scripts=False)
for obj in [item for item in bpy.context.scene.objects if item.type == "MESH"]:
    mesh = obj.data
    centroid = sum((Vector(vertex.co) for vertex in mesh.vertices), Vector()) / len(
        mesh.vertices
    )
    bm = bmesh.new()
    bm.from_mesh(mesh)
    for face in bm.faces:
        center = sum((vertex.co for vertex in face.verts), Vector()) / len(face.verts)
        if face.normal.dot(center - centroid) <= 0:
            face.normal_flip()
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()
args.out.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(args.out))
print("wrote", args.out)
