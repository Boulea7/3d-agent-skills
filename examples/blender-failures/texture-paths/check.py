"""Check that a base-color texture is linked and packed."""

import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=args.blend, use_scripts=False)
asset = bpy.context.scene.objects.get("TexturedAsset")
mat = asset.active_material if asset and asset.type == "MESH" else None


def source(node, socket):
    if not node or node.mute or not node.inputs[socket].is_linked:
        return None
    return node.inputs[socket].links[0].from_node


output = mat.node_tree.get_output_node("ALL") if mat and mat.node_tree else None
bsdf = source(output, "Surface")
tex = source(bsdf, "Base Color") if bsdf and bsdf.type == "BSDF_PRINCIPLED" else None
if not tex or tex.type != "TEX_IMAGE" or tex.mute:
    print("FAIL base_color_texture_missing")
    raise SystemExit(1)
image = tex.image
if not image or not image.packed_file:
    print("FAIL texture_not_packed")
    raise SystemExit(1)
if not image.pixels[:4] or not image.has_data:
    print("FAIL texture_unreadable")
    raise SystemExit(1)
print("PASS", {"base_color_linked": True, "packed": True, "size": image.size[:]})
