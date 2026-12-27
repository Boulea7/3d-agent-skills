"""Check the GLB in a fresh Blender scene, including both contact planes."""

import argparse
import sys
from pathlib import Path

import bpy

parser = argparse.ArgumentParser()
parser.add_argument(
    "--glb", "--blend", type=Path, default=Path(__file__).parent / "out/asset.glb"
)
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=str(args.glb.resolve()))
meshes = {o.name: o for o in bpy.context.scene.objects if o.type == "MESH"}
# Expected radial extent, bottom and top in millimetres, plus the bound material.
parts = {
    "Handle__A": (12, -40, 40, "Rubber"),
    "Cap__L": (14.8, -42.8, -40, "Aluminum"),
    "Cap__R": (14.8, 40, 42.8, "Aluminum"),
}
assert meshes.keys() == parts.keys(), list(meshes)
points = []
for name, (radius, lo, hi, material) in parts.items():
    obj = meshes[name]
    assert tuple(round(v, 5) for v in obj.scale) == (1, 1, 1), name
    assert [m.name for m in obj.data.materials] == [material], name
    mesh = obj.data
    assert mesh.polygons and all(p.area > 1e-12 for p in mesh.polygons), name
    assert len({i for p in mesh.polygons for i in p.vertices}) == len(mesh.vertices), (
        name
    )
    coords = [obj.matrix_world @ v.co * 1000 for v in mesh.vertices]
    points.extend(coords)
    bounds = [(round(min(a), 2), round(max(a), 2)) for a in zip(*coords)]
    assert bounds == [(-radius, radius), (-radius, radius), (lo, hi)], (name, bounds)
print(
    "PASS",
    {
        "objects": len(meshes),
        "dimensions_mm": tuple(round(max(a) - min(a), 2) for a in zip(*points)),
        "mesh_sanity": True,
    },
)
