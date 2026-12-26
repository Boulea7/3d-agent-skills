"""Render two cards, reload the PNGs as data and test framing and sRGB values."""

import json
import sys
from pathlib import Path

import bpy

if not bpy.app.background:
    raise RuntimeError("Run with a separate blender -b --factory-startup process.")
args = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
output = Path(args[0]) if args else Path(__file__).parent / "render"
output = output.resolve()
output.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
render = scene.render
render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 2
scene.cycles.use_denoising = False
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 0
scene.cycles.filter_width = 0.1
render.resolution_x, render.resolution_y = 1920, 1080
render.resolution_percentage = 100
render.dither_intensity = 0
render.image_settings.file_format = "PNG"
render.image_settings.color_mode = "RGB"
render.image_settings.color_depth = "8"
scene.display_settings.display_device = "sRGB"
scene.view_settings.view_transform = "Standard"
scene.view_settings.look = "None"
scene.view_settings.exposure = 0.0
scene.view_settings.gamma = 1.0
bpy.ops.object.camera_add()
camera = scene.camera = bpy.context.object
camera.data.sensor_fit = "HORIZONTAL"
camera.data.sensor_width = 36
camera.data.dof.use_dof = False


def add_card(x, z, level):
    bpy.ops.mesh.primitive_plane_add(size=0.30, location=(x, 0, z))
    material = bpy.data.materials.new(f"Linear {level}")
    if material.node_tree is None:
        material.use_nodes = True
    graph = material.node_tree
    graph.nodes.clear()
    emission = graph.nodes.new("ShaderNodeEmission")
    emission.inputs["Color"].default_value = (level, level, level, 1)
    target = graph.nodes.new("ShaderNodeOutputMaterial")
    graph.links.new(emission.outputs[0], target.inputs["Surface"])
    bpy.context.object.data.materials.append(material)


def measure(path):
    image = bpy.data.images.load(str(path), check_existing=False)
    image.colorspace_settings.name = "Non-Color"
    w, h = image.size
    start = w * (h // 2) * 4
    gray = image.pixels[start : start + w * 4][::4]
    bpy.data.images.remove(image)
    spans = []
    first = None
    for i, value in enumerate([*gray, 0]):
        if value > 0.2 and first is None:
            first = i
        elif value <= 0.2 and first is not None:
            spans.append([i - first, round(255 * gray[(first + i) // 2])])
            first = None
    return spans


add_card(-0.20, -2, 0.18)
add_card(0.20, -4, 0.36)
results = []
for lens, z in [(35, 0), (70, 0), (70, 2)]:
    camera.data.lens = lens
    camera.location.z = z
    path = output / f"lens{lens}-z{z}.png"
    render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    spans = measure(path)
    print(path.name, spans, flush=True)
    assert len(spans) == 2, spans
    for (width, code), d, target in zip(spans, (2, 4), (118, 162), strict=True):
        assert abs(width - 1920 * lens / 36 * 0.30 / (d + z)) <= 2, spans
        assert abs(code - target) <= 1, spans
    results.append(
        {
            "png": path.name,
            "lens_mm": lens,
            "z_m": z,
            "width_px": [item[0] for item in spans],
            "sRGB8": [item[1] for item in spans],
        }
    )

summary = {
    "blender": bpy.app.version_string,
    "transform": scene.view_settings.view_transform,
    "resolution": [render.resolution_x, render.resolution_y],
    "tests": results,
}
(output / "results.json").write_text(json.dumps(summary, indent=2) + "\n")
