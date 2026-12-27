"""Check outward polygon normals. Exit 1 for the deliberately broken fixture."""

import argparse
import sys
from pathlib import Path

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "bad.blend"
)
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=str(args.blend), use_scripts=False)
objects = [obj for obj in bpy.context.scene.objects if obj.type == "MESH"]
if len(objects) != 1:
    raise SystemExit(f"expected one mesh, found {len(objects)}")
mesh = objects[0].data
if len(mesh.vertices) != 8 or len(mesh.polygons) != 6:
    raise SystemExit("FAIL incomplete_cube")
centroid = sum((Vector(vertex.co) for vertex in mesh.vertices), Vector()) / len(
    mesh.vertices
)
bad = []
for polygon in mesh.polygons:
    outward = Vector(polygon.center) - centroid
    if polygon.normal.dot(outward) <= 0:
        bad.append(polygon.index)
if bad:
    print(f"FAIL inward_normals={bad}")
    raise SystemExit(1)
print(f"PASS polygons={len(mesh.polygons)} outward_normals=true")
