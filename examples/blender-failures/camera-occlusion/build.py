"""Build a camera clipping failure and repaired scene."""

import argparse
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path("out"))
parser.add_argument("--fixed", action="store_true")
args = parser.parse_args(argv)
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 10))
target = bpy.context.object
target.name = "Target"
bpy.ops.object.camera_add(location=(0, -8, 2))
camera = bpy.context.object
camera.name = "Camera"
camera.data.clip_end = 50 if args.fixed else 5
bpy.context.scene.camera = camera
bpy.ops.wm.save_as_mainfile(
    filepath=str(args.out / ("fixed.blend" if args.fixed else "bad.blend"))
)
