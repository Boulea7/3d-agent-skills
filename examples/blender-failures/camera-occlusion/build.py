"""Build a camera clipping failure and repaired scene."""

import argparse
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path("out"))
mode = parser.add_mutually_exclusive_group()
mode.add_argument("--fixed", action="store_true")
mode.add_argument("--occluded", action="store_true")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise SystemExit("Run in background mode")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 10))
target = bpy.context.object
target.name = "Target"
bpy.ops.object.camera_add(location=(0, -8, 2))
camera = bpy.context.object
camera.name = "Camera"
direction = target.location - camera.location
camera.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
camera.data.clip_end = 50 if args.fixed or args.occluded else 5
bpy.context.scene.camera = camera
name = "fixed" if args.fixed else "bad"
if args.occluded:
    bpy.ops.mesh.primitive_cube_add(size=1, location=camera.location + direction / 2)
    bpy.context.object.name = "Blocker"
    name = "occluded"
bpy.ops.wm.save_as_mainfile(filepath=str(args.out / f"{name}.blend"))
