"""Build a unit scale failure and repaired scene."""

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
scene = bpy.context.scene
if args.fixed:
    scene.unit_settings.system = "METRIC"
    scene.unit_settings.scale_length = 0.01
bpy.ops.mesh.primitive_cube_add(size=2)
obj = bpy.context.object
obj.name = "MeasuredAsset"
bpy.ops.wm.save_as_mainfile(
    filepath=str(args.out / ("fixed.blend" if args.fixed else "bad.blend"))
)
