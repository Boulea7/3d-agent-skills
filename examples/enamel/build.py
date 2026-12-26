"""Generate a double-sided 120 mm enamel number plate."""

import zlib
from math import cos, hypot, pi, sin, sqrt
from pathlib import Path
from random import Random
from struct import pack

import bpy

if not bpy.app.background:
    raise RuntimeError("Run in a separate blender -b --factory-startup process.")

OUT = Path(__file__).resolve().parent / "out"
W, H = 480, 240  # Four pixels per mm, origin at bottom left.


def png(name, pixels):
    """Encode raw RGB8 without a display transform. PNG stores top row first."""

    def chunk(tag, data):
        return pack(">I", len(data)) + tag + data + pack(">I", zlib.crc32(tag + data))

    rows = b"".join(
        b"\0" + pixels[y * W * 3 : (y + 1) * W * 3] for y in reversed(range(H))
    )
    header = pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    path = OUT / (name + ".png")
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", header)
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )
    return bpy.data.images.load(str(path))


def box(x, y, a, b, radius):
    dx, dy = abs(x) - a + radius, abs(y) - b + radius
    return min(max(dx, dy), 0) + hypot(max(dx, 0), max(dy, 0)) - radius


def lettering(x, y):
    border = box(x - 240, y - 120, 218, 98, 17)
    zero = box(x - 187, y - 120, 44, 66, 37)
    seven = (
        248 <= x <= 337
        and 164 <= y <= 186
        or 54 <= y < 164
        and 312 <= x + (164 - y) * 0.46 <= 337
    )
    return -4 <= border <= 0 or -23 <= zero <= 0 or seven


def maps():
    # Each pit is a cluster of cuts. The paint height is in texels.
    rng = Random(7)
    height = [0.6] * (W * H)
    for cx, cy, size in [
        (96, 110, 10),
        (34, 203, 7),
        (328, 171, 5),
        (411, 43, 6),
        (250, 229, 6),
        (467, 94, 9),
        (119, 10, 11),
        (175, 75, 3),
    ]:
        for i in range(25):
            a = cx + round(rng.uniform(-1.6, 1.6) * size) if i else cx
            b = cy + round(rng.uniform(-0.8, 0.8) * size) if i else cy
            r = rng.uniform(0.06, 0.5) * size if i else size
            for y in range(max(0, b - size - 2), min(H, b + size + 3)):
                for x in range(max(0, a - size - 2), min(W, a + size + 3)):
                    j = y * W + x
                    height[j] = min(height[j], max(0, hypot(x - a, y - b) - r) * 0.6)

    color, orm, normal = bytearray(), bytearray(), bytearray()
    for y in range(H):
        for x in range(W):
            j = y * W + x
            exposed = height[j] < 0.3
            paint = (255, 241, 199) if lettering(x, y) else (10, 69, 151)
            color.extend((188, 181, 168) if exposed else paint)
            orm.extend((255, 102 if exposed else 64, 255 if exposed else 0))
            # Tangent +X follows U and +Y follows V, opposite the height gradient.
            nx = (height[j - 1] - height[j + 1]) / 2 if 0 < x < W - 1 else 0
            ny = (height[j - W] - height[j + W]) / 2 if 0 < y < H - 1 else 0
            length = sqrt(1 + nx * nx + ny * ny)
            normal.extend(round(127.5 * (1 + k / length)) for k in (nx, ny, 1))
    return png("color", color), png("orm", orm), png("normal", normal)


def enamel():
    material = bpy.data.materials.new("Enamel")
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes.get("Principled BSDF")
    textures = []
    for i, image in enumerate(maps()):
        image.colorspace_settings.name = "Non-Color" if i else "sRGB"
        texture = nodes.new("ShaderNodeTexImage")
        texture.image = image
        textures.append(texture.outputs["Color"])
    color, orm, normal = textures
    split = nodes.new("ShaderNodeSeparateColor")
    tangent = nodes.new("ShaderNodeNormalMap")
    links.new(color, shader.inputs["Base Color"])
    links.new(orm, split.inputs["Color"])
    links.new(split.outputs["Green"], shader.inputs["Roughness"])
    links.new(split.outputs["Blue"], shader.inputs["Metallic"])
    links.new(normal, tangent.inputs["Color"])
    links.new(tangent.outputs["Normal"], shader.inputs["Normal"])
    return material


def plate():
    ring = []
    for q, (x, y) in enumerate(((52, 22), (-52, 22), (-52, -22), (52, -22))):
        for step in range(13):
            angle = (q + step / 12) * pi / 2
            ring.append((x + 8 * cos(angle), y + 8 * sin(angle)))
    n = len(ring)
    vertices = [(x / 1000, y / 1000, z) for z in (-0.002, 0.002) for x, y in ring]
    faces = [list(reversed(range(n))), list(range(n, 2 * n))]
    faces.extend((i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n))
    mesh = bpy.data.meshes.new("Plate")
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("No. 07", mesh)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    bevel = obj.modifiers.new("Edge", "BEVEL")
    bevel.width, bevel.segments = 0.0014, 6
    bevel.angle_limit = pi / 4
    bpy.ops.object.modifier_apply(modifier=bevel.name)
    triangles = obj.modifiers.new("Triangles", "TRIANGULATE")
    bpy.ops.object.modifier_apply(modifier=triangles.name)
    uv = mesh.uv_layers.new()
    for face in mesh.polygons:
        a, b, c = face.normal
        for i in face.loop_indices:
            x, y, z = mesh.vertices[mesh.loops[i].vertex_index].co
            if abs(c) > 0.01:
                coord = (0.5 + (x if c > 0 else -x) / 0.12, 0.5 + y / 0.06)
            else:  # Rim samples a plain blue strip.
                coord = (0.16 + (a * y - b * x) / 1.8, 0.7 + z / 0.06)
            uv.data[i].uv = coord
    mesh.materials.append(enamel())


OUT.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
plate()
bpy.ops.export_scene.gltf(
    filepath=str(OUT / "plate.glb"),
    export_format="GLB",
    export_tangents=True,
    export_image_format="AUTO",
)
