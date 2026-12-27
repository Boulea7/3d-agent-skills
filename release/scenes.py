"""Prepare camera-framed copies from a local verify_blender.py --renders --keep run."""

import argparse
import sys
from pathlib import Path

import bpy

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--replay", required=True, type=Path)
parser.add_argument("--out", required=True, type=Path)
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    parser.error("Use a fresh background Blender process.")
root = args.replay.resolve()
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)


def prepare(path, image):
    bpy.ops.wm.open_mainfile(filepath=str(path), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    if (
        bpy.utils.blend_paths()
        or bpy.data.texts
        or scene.render.filepath != "//" + image
    ):
        raise ValueError(f"Expected a self-contained replay file: {path.name}")

    # Blender can store the tail of a longer path after a shorter replacement.
    scene.render.filepath = " " * 1023
    scene.render.filepath = "//" + image
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type == "FILE_BROWSER" and space.params:
                    space.params.directory = b" " * 1023
                    space.params.directory = b"//"
                if space.type == "VIEW_3D":
                    space.camera = scene.camera
                    space.region_3d.view_perspective = "CAMERA"
                    space.region_3d.view_camera_zoom = 4
                    space.overlay.show_overlays = False
                    space.shading.color_type = "MATERIAL"
    # Give solid view a color key. Cycles still uses the original node graphs.
    for mat in bpy.data.materials:
        if mat.node_tree and (node := mat.node_tree.nodes.get("Principled BSDF")):
            mat.diffuse_color = node.inputs["Base Color"].default_value
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.wm.save_as_mainfile(
        filepath=str(out / path.name), copy=True, relative_remap=False
    )


for shot in ("near-64", "far-32"):
    prepare(root / "signal/render" / f"{shot}.blend", f"{shot}.png")
prepare(root / "radio/render/harbor.blend", "11.png")
