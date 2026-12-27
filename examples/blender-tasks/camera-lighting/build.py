"""Build a camera and lighting evaluation task in Blender 5.x."""

import argparse
import sys
from pathlib import Path

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "out")
parser.add_argument("--fixed", action="store_true")
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run with blender --background --factory-startup")
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.unit_settings.scale_length = 1.0
scene.render.engine = "CYCLES"

# A small subject gives the camera and light checks a concrete target.
bpy.ops.mesh.primitive_uv_sphere_add(
    segments=24, ring_count=12, radius=1.5, location=(0, 0, 0)
)
subject = bpy.context.object
subject.name = "Subject"
mat = bpy.data.materials.new("Subject material")
mat.diffuse_color = (0.12, 0.28, 0.55, 1.0)
subject.data.materials.append(mat)

bpy.ops.object.empty_add(type="PLAIN_AXES", location=(0, 0, 0))
target = bpy.context.object
target.name = "CameraTarget"

bpy.ops.object.camera_add(location=(8.0, -10.0, 6.0))
camera = bpy.context.object
camera.name = "Camera"
camera.data.lens = 50.0 if args.fixed else 24.0
camera.data.sensor_width = 36.0
scene.camera = camera
track = camera.constraints.new(type="TRACK_TO")
track.target = target
track.track_axis = "TRACK_NEGATIVE_Z"
track.up_axis = "UP_Y"

bpy.ops.object.light_add(type="AREA", location=(4.0, -4.0, 7.0))
key = bpy.context.object
key.name = "WarmKey"
key.data.energy = 900.0 if args.fixed else 0.0
key.data.shape = "DISK"
key.data.size = 4.0
key.data.color = (1.0, 0.42, 0.18)


bpy.ops.object.light_add(type="AREA", location=(-4.0, 2.0, 4.0))
fill = bpy.context.object
fill.name = "CoolFill"
fill.data.energy = 250.0 if args.fixed else 0.0
fill.data.shape = "RECTANGLE"
fill.data.size = 3.0
fill.data.color = (0.18, 0.38, 1.0)
for light in (key, fill):
    light.rotation_euler = (
        (subject.location - light.location).to_track_quat("-Z", "Y").to_euler()
    )

bpy.ops.wm.save_as_mainfile(
    filepath=str(args.out / ("fixed.blend" if args.fixed else "baseline.blend"))
)
bpy.ops.object.select_all(action="DESELECT")
subject.select_set(True)
bpy.ops.export_scene.gltf(
    filepath=str(args.out / ("fixed.glb" if args.fixed else "baseline.glb")),
    export_format="GLB",
    use_selection=True,
    export_apply=True,
)
print("wrote", args.out, "fixed=", args.fixed)
