"""Build a hero-only camera artifact. Add --fixed for rear coverage."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
parser.add_argument("--fixed", action="store_true")
ns = parser.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
ns.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)


def cube(name, dimensions, location):
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = dimensions
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def camera(name, location):
    data = bpy.data.cameras.new(name)
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = location
    obj.rotation_euler = (
        (shell.location - obj.location).to_track_quat("-Z", "Y").to_euler()
    )
    return obj


shell = cube("Shell", (3.0, 1.5, 2.0), (0, 0, 1.0))
cable = cube("Cable", (0.25, 2.0, 0.25), (0, 1.75, 0.5))
cable.hide_render = not ns.fixed
hero = camera("Hero", (5, -6, 4))
if ns.fixed:
    camera("RearCheck", (-5, 6, 3))
bpy.context.scene.camera = hero
bpy.context.scene["failure_mode"] = (
    "hero_only" if not ns.fixed else "multi_view_reviewed"
)
bpy.ops.wm.save_as_mainfile(filepath=str(ns.out / "scene.blend"))
print("wrote", ns.out / "scene.blend", "fixed=" + str(ns.fixed))
