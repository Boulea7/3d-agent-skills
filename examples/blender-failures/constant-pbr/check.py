"""Check material links. Bad fixture exits 1, repaired fixture exits 0."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument(
    "--blend", type=Path, default=Path(__file__).parent / "out" / "bad.blend"
)
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
bpy.ops.wm.open_mainfile(filepath=str(ns.blend))
mat = bpy.data.materials.get("Enamel")
if mat is None or not mat.use_nodes:
    raise SystemExit("FAIL missing Enamel nodes")
bs = mat.node_tree.nodes.get("Principled BSDF")
rough = any(
    link.to_node == bs and link.to_socket.name == "Roughness"
    for link in mat.node_tree.links
)
normal = any(
    link.to_node == bs and link.to_socket.name == "Normal"
    for link in mat.node_tree.links
)
issues = []
if not rough:
    issues.append("roughness_is_constant")
if not normal:
    issues.append("normal_link_missing")
if issues:
    print("FAIL", ", ".join(issues))
    raise SystemExit(1)
print("PASS", {"roughness_linked": rough, "normal_linked": normal})
