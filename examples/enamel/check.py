"""Validate the exported binary and import it into an empty scene."""

import json
import sys
from pathlib import Path
from struct import unpack_from
from tempfile import TemporaryDirectory

import bpy

if not bpy.app.background:
    raise RuntimeError("Run in a separate blender -b --factory-startup process.")

OUT = Path(__file__).resolve().parent / "out"
FILE = OUT / "plate.glb"


def read_glb():
    data = FILE.read_bytes()
    assert unpack_from("<4sII", data) == (b"glTF", 2, len(data))
    size, tag = unpack_from("<I4s", data, 12)
    assert tag == b"JSON"
    doc = json.loads(data[20 : 20 + size])
    length, tag = unpack_from("<I4s", data, 20 + size)
    binary = data[28 + size :]
    assert tag == b"BIN\0" and len(binary) == length
    assert len(doc["buffers"]) == 1 and len(doc["images"]) == 3
    # Reject external dependencies for this self-contained fixture.
    assert all("uri" not in item for item in doc["buffers"] + doc["images"])
    assert not doc.get("extensionsRequired")
    return doc, binary


def sample(doc, binary, info, directory):
    assert info.get("texCoord", 0) == 0 and "extensions" not in info
    image = doc["images"][doc["textures"][info["index"]]["source"]]
    assert image["mimeType"] == "image/png"
    view = doc["bufferViews"][image["bufferView"]]
    start = view.get("byteOffset", 0)
    raw = binary[start : start + view["byteLength"]]
    path = Path(directory) / f"{info['index']}.png"
    path.write_bytes(raw)
    loaded = bpy.data.images.load(str(path), check_existing=False)
    loaded.colorspace_settings.name = "Non-Color"  # Read original byte values.
    assert tuple(loaded.size) == (480, 240)
    pixels = loaded.pixels[:]
    bpy.data.images.remove(loaded)

    def rgb(x, y):
        i = (480 * y + x) * 4
        return tuple(round(255 * v) for v in pixels[i : i + 3])

    return rgb


def inspect():
    doc, binary = read_glb()
    (mat,) = doc["materials"]
    (prim,) = doc["meshes"][0]["primitives"]
    assert prim["material"] == 0
    assert {"TANGENT", "NORMAL", "TEXCOORD_0"} <= prim["attributes"].keys()
    pbr = mat["pbrMetallicRoughness"]
    assert pbr.get("baseColorFactor", [1] * 4) == [1] * 4
    assert pbr.get("metallicFactor", 1) == pbr.get("roughnessFactor", 1) == 1
    assert mat["normalTexture"].get("scale", 1) == 1 and "occlusionTexture" not in mat
    with TemporaryDirectory() as tmp:
        color, orm, normal = [
            sample(doc, binary, info, tmp)
            for info in (
                pbr["baseColorTexture"],
                pbr["metallicRoughnessTexture"],
                mat["normalTexture"],
            )
        ]
    for point in [(96, 110), (120, 120), (96, 120), (96, 100)]:
        print(point, color(*point), orm(*point), normal(*point))
    assert color(96, 110) == (188, 181, 168) and orm(96, 110) == (255, 102, 255)
    assert color(120, 120) == (10, 69, 151) and orm(120, 120) == (255, 64, 0)
    assert normal(96, 110) == normal(120, 120) == (128, 128, 255)
    assert normal(96, 120) == (128, 91, 250) and normal(96, 100) == (128, 164, 250)


def reimport():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(FILE))
    (plate,) = bpy.context.scene.objects
    size = tuple(round(v * 1000, 4) for v in plate.dimensions)
    assert size == (120, 60, 4), size
    (material,) = plate.data.materials
    nodes = material.node_tree.nodes
    (shader,) = [n for n in nodes if n.type == "BSDF_PRINCIPLED"]
    for key in ["Base Color", "Metallic", "Roughness", "Normal"]:
        assert shader.inputs[key].is_linked, key
    spaces = sorted(
        n.image.colorspace_settings.name for n in nodes if n.type == "TEX_IMAGE"
    )
    assert spaces == ["Non-Color", "Non-Color", "sRGB"], spaces
    print("PASS", size, "mm", material.name, spaces)


inspect()
reimport()
if "--preview" in sys.argv:
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = 8
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.denoising_use_gpu = False
    scene.render.threads_mode = "FIXED"
    scene.render.threads = 1
    scene.render.resolution_x, scene.render.resolution_y = 640, 400
    scene.render.resolution_percentage = 100
    scene.world = bpy.data.worlds.new("Studio")
    scene.world.color = (0.38, 0.42, 0.50)
    bpy.ops.object.camera_add(location=(0.045, -0.095, 0.23))
    scene.camera = bpy.context.object
    scene.camera.rotation_euler = (
        (-scene.camera.location).to_track_quat("-Z", "Y").to_euler()
    )
    scene.camera.data.type = "ORTHO"
    scene.camera.data.ortho_scale = 0.17
    scene.camera.data.clip_start = 0.001
    bpy.ops.object.light_add(type="AREA", location=(-0.08, 0.085, 0.1))
    light = bpy.context.object
    light.rotation_euler = (-light.location).to_track_quat("-Z", "Y").to_euler()
    light.data.size, light.data.energy = 0.085, 0.35
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.002))
    ground = bpy.data.materials.new("Ground")
    ground.diffuse_color = (0.16, 0.18, 0.20, 1)
    bpy.context.object.data.materials.append(ground)
    scene.render.use_stamp = False
    scene.render.filepath = str(OUT / "preview.png")
    bpy.ops.render.render(write_still=True)
    # Keep PNG image and color information only, excluding author and timestamps.
    preview = OUT / "preview.png"
    raw = preview.read_bytes()
    keep = bytearray(raw[:8])
    offset = 8
    while offset < len(raw):
        size, tag = unpack_from(">I4s", raw, offset)
        if tag in (b"IHDR", b"IDAT", b"IEND", b"sRGB", b"gAMA", b"cHRM"):
            keep.extend(raw[offset : offset + size + 12])
        offset += size + 12
    preview.write_bytes(keep)
