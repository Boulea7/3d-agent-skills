"""Run with Blender --background --python check.py -- --blend out/asset.glb."""

import argparse
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "asset.glb"
)
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(ns.blend))
meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
assert {o.name for o in meshes} == {"Handle__A", "Cap__L", "Cap__R"}, [
    o.name for o in meshes
]
assert all(tuple(round(v, 5) for v in o.scale) == (1, 1, 1) for o in meshes)
assert all(len(o.data.materials) == 1 for o in meshes)
for obj in meshes:
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    assert not any(len(v.link_edges) == 0 for v in bm.verts), obj.name
    assert not any(face.calc_area() <= 1e-8 for face in bm.faces), obj.name
    bm.free()
points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
mins = [min(v[i] for v in points) for i in range(3)]
maxs = [max(v[i] for v in points) for i in range(3)]
size = tuple(round(maxs[i] - mins[i], 3) for i in range(3))
assert 10.9 < size[0] < 11.2 and 2.8 < size[1] < 3.2 and 7.8 < size[2] < 8.2, size
print("PASS", {"objects": len(meshes), "dimensions_cm": size, "mesh_sanity": True})
