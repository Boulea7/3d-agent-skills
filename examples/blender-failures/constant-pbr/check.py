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
bpy.ops.wm.open_mainfile(filepath=str(ns.blend), use_scripts=False)
panel = bpy.context.scene.objects.get("EnamelPanel")
mat = panel.active_material if panel and panel.type == "MESH" else None
output = mat.node_tree.get_output_node("CYCLES") if mat and mat.node_tree else None
links = output.inputs["Surface"].links if output else []
bs = links[0].from_node if links else None
if not bs or bs.type != "BSDF_PRINCIPLED" or bs.mute:
    raise SystemExit("FAIL missing Enamel nodes")
rough = bs.inputs["Roughness"].is_linked
normal = bs.inputs["Normal"].is_linked
issues = []
if not rough:
    issues.append("roughness_is_constant")
if not normal:
    issues.append("normal_link_missing")
if issues:
    print("FAIL", ", ".join(issues))
    raise SystemExit(1)
print("PASS", {"roughness_linked": rough, "normal_linked": normal})
