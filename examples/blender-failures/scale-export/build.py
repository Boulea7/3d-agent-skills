"""Build an asset with unapplied scale or a repaired transform."""

import argparse
import sys
from pathlib import Path

import bpy

args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
p.add_argument("--fixed", action="store_true")
ns = p.parse_args(args)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
ns.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 0.01
bpy.ops.mesh.primitive_cube_add(size=2, location=(0, 0, 0))
obj = bpy.context.object
obj.name = "ExportPart"
obj.scale = (2.0, 0.5, 1.0)
if ns.fixed:
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.select_set(False)
bpy.ops.wm.save_as_mainfile(
    filepath=str(ns.out / ("fixed.blend" if ns.fixed else "bad.blend"))
)
print("wrote", ns.out / ("fixed.blend" if ns.fixed else "bad.blend"))
