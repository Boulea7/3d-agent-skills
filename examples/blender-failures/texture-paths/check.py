"""Check that a base-color texture is linked and packed."""

import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
args = parser.parse_args(argv)
bpy.ops.wm.open_mainfile(filepath=args.blend)
mat = bpy.data.materials.get("TexturedMaterial")
bsdf = mat.node_tree.nodes.get("Principled BSDF") if mat else None
links = (
    [
        link
        for link in mat.node_tree.links
        if bsdf and link.to_node == bsdf and link.to_socket.name == "Base Color"
    ]
    if mat
    else []
)
issues = []
if not links:
    issues.append("base_color_texture_missing")
else:
    image = links[0].from_node.image
    if image is None or (image.source == "FILE" and not image.packed_file):
        issues.append("texture_not_packed")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print("PASS", {"base_color_linked": True, "packed": True})
