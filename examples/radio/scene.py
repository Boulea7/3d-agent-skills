"""Harbor No. 7 | original procedural still life. Blender 5.x, CPU Cycles."""

import argparse
import array
import hashlib
import json
import random
import struct
import sys
from math import cos, pi, radians, sin, sqrt
from pathlib import Path

import bpy
from mathutils import Euler, Vector

parser = argparse.ArgumentParser()
parser.add_argument("--width", type=int, default=1440)
parser.add_argument("--samples", type=int, default=24)
parser.add_argument("--threads", type=int, default=2)
parser.add_argument(
    "--views",
    nargs="+",
    default=["00", "10", "01", "11", "rear"],
    choices=["00", "10", "01", "11", "rear", "proof"],
)
parser.add_argument("--out", type=Path, default=Path(__file__).parent / "render")
parser.add_argument("--blend", action="store_true")
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    raise RuntimeError(
        "Run from a separate background Blender process with --factory-startup."
    )
if args.width < 64 or args.samples < 1:
    parser.error("Use a width of at least 64 and at least one sample.")
args.out = args.out.resolve()
args.out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.scale_length = 0.1  # 1 unit = 100 mm
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.max_bounces = 4
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.cycles.sample_clamp_indirect = 6
scene.cycles.use_denoising = True
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.047
scene.render.threads_mode = "FIXED"
scene.render.threads = min(5, max(1, args.threads))
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 5 / 8)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = 0
rng = random.Random(4507)
tau = pi * 2
P = pi / 2
materials = {}
switches = []


def group(name):
    global collection
    collection = bpy.data.collections.new(name)
    scene.collection.children.link(collection)


def material(
    name, color, rough=0.35, metal=0, coat=0, grain=0, amp=0.1, scale=35, glow=0, tint=0
):
    """Store constant and procedural branches of the same BSDF."""
    mat = bpy.data.materials.new(name)
    materials[name] = mat
    if mat.node_tree is None:
        mat.use_nodes = True
    nt = mat.node_tree
    bs = nt.nodes["Principled BSDF"]
    bs.location = (350, 100)
    nt.nodes["Material Output"].location = (680, 100)
    inp = bs.inputs
    inp["Base Color"].default_value = (*color, 1)
    inp["Metallic"].default_value = metal
    inp["Coat Weight"].default_value = coat
    inp["Coat Roughness"].default_value = 0.19
    inp["Roughness"].default_value = rough
    if glow:
        inp["Emission Color"].default_value = (*color, 1)
        inp["Emission Strength"].default_value = glow
    if not grain:
        return mat

    def node(typ, x, y, **kw):
        n = nt.nodes.new("ShaderNode" + typ)
        n.location = (x, y)
        for k, v in kw.items():
            if isinstance(v, bpy.types.NodeSocket):
                nt.links.new(v, n.inputs[k])
            else:
                n.inputs[k].default_value = v
        return n

    coord = node("TexCoord", -1030, 100).outputs["Object"]
    # Runoff follows local gravity on the enamel. Keep the small paint grain isotropic.
    weather = coord
    if name == "Porcelain enamel":
        stretch = node("VectorMath", -1010, 430)
        stretch.operation = "MULTIPLY"
        nt.links.new(coord, stretch.inputs[0])
        stretch.inputs[1].default_value = (1.35, 1.1, 0.45)
        weather = stretch.outputs[0]
    coarse = node(
        "TexNoise", -800, 260, Vector=weather, Scale=scale, Detail=5.0, Roughness=0.72
    ).outputs["Fac"]
    fine = node(
        "TexNoise", -800, -160, Vector=coord, Scale=grain, Detail=2.5, Roughness=0.65
    ).outputs["Fac"]
    roughmap = node(
        "MapRange",
        -520,
        200,
        **{
            "Value": coarse,
            "From Min": 0.29,
            "From Max": 0.71,
            "To Min": max(0.04, rough - amp),
            "To Max": rough + amp,
        },
    )
    bump = node(
        "Bump",
        -270,
        -190,
        Height=fine,
        Distance=0.52 / grain,
        Strength=0.46 if grain < 95 else 0.23,
    )
    switches.extend(
        [
            (nt, roughmap.outputs[0], inp["Roughness"]),
            (nt, bump.outputs[0], inp["Normal"]),
        ]
    )
    if tint:
        mix = node(
            "MixRGB",
            -240,
            430,
            Fac=roughmap.outputs[0],
            Color1=(*(c * (1 - tint) for c in color), 1),
            Color2=(*(c * (1 + tint) for c in color), 1),
        )
        switches.append((nt, mix.outputs[0], inp["Base Color"]))
    return mat


cream = material(
    "Porcelain enamel",
    (0.86, 0.754, 0.525),
    0.315,
    0.08,
    0.22,
    345,
    0.12,
    13,
    0.0,
    0.072,
)
orange = material(
    "Signal orange", (0.93, 0.116, 0.013), 0.31, 0.04, 0.25, 257, 0.14, 10, 0, 0.09
)
red = material("Burnt vermilion", (0.59, 0.048, 0.006), 0.34, 0.08, 0.15, 210)
navy = material(
    "Petrol powdercoat", (0.022, 0.046, 0.060), 0.31, 0.37, 0.16, 315, 0.16, 19, 0, 0.22
)
dark = material("Neoprene", (0.009, 0.015, 0.018), 0.54, 0, 0, 190)
rubber = material("Knurl", (0.026, 0.043, 0.049), 0.44, 0.06, 0, 250)
black = material("Speaker cloth", (0.003, 0.005, 0.006), 0.81, 0, 0, 140)
chrome = material("Satin nickel", (0.61, 0.62, 0.56), 0.25, 0.91, 0.1, 460, 0.15, 26)
silver = material(
    "Brushed aluminium", (0.61, 0.65, 0.63), 0.35, 0.78, 0.07, 350, 0.16, 51
)
ink = material("Print", (0.017, 0.037, 0.047), 0.42)
ivory = material("Bone print", (0.93, 0.858, 0.704), 0.41)
glass = material(
    "Instrument window", (0.004, 0.034, 0.036), 0.185, 0.12, 0.28, 630, 0.095, 29
)
mint = material("Phosphor", (0.33, 1, 0.78), 0.27, glow=2.6)
dim = material("Reticle", (0.136, 0.63, 0.52), 0.29, glow=1.25)
amber = material("Tally", (1, 0.21, 0.017), 0.35, glow=4)
stone = material(
    "Wet basalt", (0.074, 0.094, 0.10), 0.37, 0.06, 0, 57, 0.366, 1.76, 0, 0.87
)
sea = material("Swell", (0.018, 0.056, 0.073), 0.22, 0.16, 0, 6, 0.12, 1.8)
rope = material("Hemp", (0.244, 0.162, 0.085), 0.67, 0, 0, 150, 0.23, 16, 0, 0.5)


def link(name, data, loc, rot=(0, 0, 0), mat=None):
    ob = bpy.data.objects.new(name, data)
    collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if mat:
        data.materials.append(mat)
    return ob


def mesh(name, verts, faces, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0):
    data = bpy.data.meshes.new(name)
    data.from_pydata(verts, [], faces)
    data.update()
    ob = link(name, data, loc, rot, mat)
    if bevel:
        mod = ob.modifiers.new("Edge radius", "BEVEL")
        mod.width, mod.segments = bevel, 3
        mod.harden_normals = True
        mod.limit_method = "ANGLE"
        mod.angle_limit = 0.48
        ob.modifiers.new("Face normals", "WEIGHTED_NORMAL")
    return ob


def extrude(name, loc, points, d, mat, b=0, rot=(0, 0, 0)):
    # Cross section in x,z, positive CCW viewed from the front.
    n = len(points)
    verts = [(x, y, z) for y in (-d / 2, d / 2) for x, z in points]
    faces = [tuple(range(n)), tuple(reversed(range(n, n * 2)))]
    faces += [(j, i, i + n, j + n) for i in range(n) for j in [(i + 1) % n]]
    ob = mesh(name, verts, faces, mat, loc, rot, b)
    if n > 12:
        for f in list(ob.data.polygons)[2:]:
            f.use_smooth = True
    return ob


def plate(name, loc, w, d, h, r, mat, b=0, rot=(0, 0, 0)):
    if r:
        r = min(r, w * 0.499, h * 0.499)
        pts = [
            (
                sx * (w / 2 - r) + r * cos(i * P + j * P / 10),
                sz * (h / 2 - r) + r * sin(i * P + j * P / 10),
            )
            for i, (sx, sz) in enumerate([(1, 1), (-1, 1), (-1, -1), (1, -1)])
            for j in range(11)
        ]
    else:
        pts = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    return extrude(name, loc, pts, d, mat, b, rot)


def disc(name, loc, r, d, mat, b=0, rot=(0, 0, 0), n=64):
    return extrude(
        name,
        loc,
        [(r * cos(tau * i / n), r * sin(tau * i / n)) for i in range(n)],
        d,
        mat,
        b,
        rot,
    )


def ring(name, loc, r, t, mat, rot=(0, 0, 0), n=96):
    pts = [
        (
            (r + t * cos(j * tau / 12)) * cos(i * tau / n),
            t * sin(j * tau / 12),
            (r + t * cos(j * tau / 12)) * sin(i * tau / n),
        )
        for i in range(n)
        for j in range(12)
    ]
    faces = [
        (a, b, b - j + (j + 1) % 12, a - j + (j + 1) % 12)
        for i in range(n)
        for j in range(12)
        for a, b in [(i * 12 + j, ((i + 1) % n) * 12 + j)]
    ]
    ob = mesh(name, pts, [f[::-1] for f in faces], mat, loc, rot)
    for f in ob.data.polygons:
        f.use_smooth = True
    return ob


def tube(name, pts, r, mat, smooth=True):
    data = bpy.data.curves.new(name, "CURVE")
    data.dimensions = "3D"
    data.bevel_depth = r
    data.bevel_resolution = 4
    data.resolution_u = 12
    data.use_fill_caps = True
    line = data.splines.new("BEZIER" if smooth else "POLY")
    if smooth:
        line.bezier_points.add(len(pts) - 1)
        for p, v in zip(line.bezier_points, pts):
            p.co = v
            p.handle_left_type = p.handle_right_type = "AUTO"
    else:
        line.points.add(len(pts) - 1)
        for p, v in zip(line.points, pts):
            p.co = (*v, 1)
    return link(name, data, (0, 0, 0), mat=mat)


def label(body, x, y, z, size, mat, spacing=1, angle=0, back=False):
    data = bpy.data.curves.new(body, "FONT")
    data.body = body
    data.align_x = "CENTER"
    data.align_y = "CENTER"
    data.size = size
    data.space_character = spacing
    data.offset = size * 0.011
    data.extrude = 0.00052
    data.resolution_u = 5
    return link(body, data, (x, y, z), (P, angle, pi if back else 0), mat)


side = (0, 0, P)
up = (P, 0, 0)


def bolt(x, y, z, orientation=0):
    rot = (0, 0, orientation)
    outward = Vector((sin(orientation), -cos(orientation), 0))
    pos = Vector((x, y, z))
    disc("Countersink", pos, 0.039, 0.004, dark, 0.001, rot, 32)
    disc("Machine screw", pos + outward * 0.003, 0.031, 0.009, chrome, 0.004, rot, 32)
    a = rng.uniform(-P, P)
    for step in [0, P]:
        plate(
            "Cross recess",
            pos + outward * 0.0076,
            0.038,
            0.001,
            0.007,
            0,
            black,
            rot=(0, a + step, orientation),
        )


group("01  |  Chassis")
for x in [-1.28, 1.28]:
    for y in [-0.33, 0.33]:
        disc("Foot", (x, y, 0.05), 0.148, 0.1, dark, 0.019, up)
        disc("Foot ferrule", (x, y, 0.094), 0.15, 0.028, navy, 0.006, up)
plate("Engine housing", (0, 0.02, 1.04), 3.51, 0.738, 1.89, 0.26, orange, 0.065)
plate("Rear seal", (0, 0.368, 1.04), 3.49, 0.064, 1.87, 0.248, dark, 0.017)
plate("Service cover", (0, 0.482, 1.04), 3.5, 0.187, 1.88, 0.25, navy, 0.061)
plate("Front seal", (0, -0.353, 1.04), 3.534, 0.059, 1.898, 0.26, dark, 0.012)
plate("Fascia", (0, -0.479, 1.04), 3.55, 0.213, 1.90, 0.26, cream, 0.067)
for x in [-1.566, 1.566]:
    for z in [0.288, 1.792]:
        bolt(x, -0.586, z)
        bolt(x, 0.576, z, pi)
for s in [-1, 1]:
    plate(
        "I/O surround",
        (1.756 * s, 0, 0.85),
        0.48,
        0.057,
        0.924,
        0.111,
        red,
        0.021,
        side,
    )
    plate(
        "I/O boot", (1.783 * s, 0, 0.85), 0.405, 0.063, 0.87, 0.083, navy, 0.023, side
    )
    disc("Socket collar", (1.818 * s, 0, 1.073), 0.147, 0.024, chrome, 0.008, side)
    disc("Weather cap", (1.85 * s, 0, 1.073), 0.128, 0.071, dark, 0.014, side)
    plate(
        "Cap ridge",
        (1.89 * s, 0, 1.073),
        0.188,
        0.028,
        0.05,
        0.024,
        rubber,
        0.007,
        side,
    )
    for i in range(5):
        plate(
            "Vent",
            (1.816 * s, 0, 0.547 + i * 0.067),
            0.246,
            0.014,
            0.034,
            0.016,
            dark,
            0.004,
            side,
        )

group("02  |  Loudspeaker")
sx, sz = -0.825, 1.04
for radius, depth, y, mat in [
    (0.805, 0.028, -0.592, ink),
    (0.789, 0.044, -0.61, chrome),
    (0.764, 0.05, -0.63, navy),
    (0.702, 0.024, -0.654, black),
]:
    disc("Baffle", (sx, y, sz), radius, depth, mat, 0.009, n=128)
ring("Seal", (sx, -0.647, sz), 0.75, 0.011, orange, n=144)
ring("Rolled edge", (sx, -0.669, sz), 0.706, 0.035, navy, n=144)
for i in range(-6, 7):
    x = i * 0.1
    plate(
        "Backing web",
        (sx + x, -0.67, sz),
        0.013,
        0.014,
        2 * sqrt(0.68**2 - x * x),
        0.005,
        rubber,
        0.003,
    )
for i in range(-11, 12):
    z = 0.058 * i
    w = 2 * sqrt(0.69**2 - z * z)
    plate(
        "Grille vane",
        (sx, -0.697, sz + z),
        w,
        0.043,
        0.033,
        0.015,
        navy,
        0.008,
        rot=(0.15, 0, 0),
    )
plate("Crest bezel", (sx, -0.726, sz), 0.367, 0.033, 0.246, 0.052, chrome, 0.008)
plate("Crest", (sx, -0.746, sz), 0.342, 0.017, 0.221, 0.04, orange, 0.005)
for j in [-1, 0, 1]:
    tube(
        "Swell mark",
        [
            (sx + 0.118 * i / 12, -0.756, sz + 0.043 * j + 0.018 * sin(i * pi / 10))
            for i in range(-12, 13)
        ],
        0.008,
        ivory,
        False,
    )

group("03  |  Receiver")
mx, mz = 0.795, 1.405
for width, height, y, d, r, mat in [
    (1.42, 0.633, -0.602, 0.053, 0.109, chrome),
    (1.38, 0.60, -0.627, 0.05, 0.096, navy),
    (1.294, 0.514, -0.653, 0.012, 0.052, dark),
    (1.263, 0.489, -0.66, 0.006, 0.043, glass),
]:
    plate("Readout", (mx, y, mz), width, d, height, r, mat, min(0.016, d * 0.28))
fy = -0.66345
label("CH", 0.326, fy, 1.462, 0.143, mint, 1.08)
label("VHF", 0.328, fy, 1.336, 0.064, dim, 1.2)


def number(x, digit):
    z = 1.419
    for i in {"0": "abcdef", "7": "abc"}[digit]:
        dx, dz = {
            "a": (0, 0.155),
            "b": (0.093, 0.0775),
            "c": (0.093, -0.0775),
            "d": (0, -0.155),
            "e": (-0.093, -0.0775),
            "f": (-0.093, 0.0775),
        }[i]
        vert = bool(dx)
        w = 0.071 if vert else 0.086
        h = 0.018
        pts = [(-w, 0), (-w + h, -h), (w - h, -h), (w, 0), (w - h, h), (-w + h, h)]
        extrude(
            "Segment",
            (x + dx, fy, z + dz),
            pts,
            0.001,
            mint,
            rot=(0, P if vert else 0, 0),
        )


number(0.619, "0")
number(0.882, "7")
label("156.350", 1.202, fy, 1.439, 0.091, mint)
label("MHz", 1.299, fy, 1.337, 0.059, dim, 1.18)
for i in range(6):
    height = 0.017 + 0.011 * i
    plate(
        "Signal strength",
        (1.074 + 0.027 * i, fy, 1.52 + height / 2),
        0.017,
        0.001,
        height,
        0,
        dim,
    )
plate("Battery", (1.321, fy, 1.553), 0.097, 0.001, 0.046, 0.006, dim)
plate("Battery terminal", (1.376, fy, 1.553), 0.009, 0.001, 0.024, 0, dim)
for i in range(3):
    plate("Cell", (1.302 + i * 0.026, fy - 0.001, 1.553), 0.008, 0.001, 0.033, 0, glass)
for i in range(28):
    plate(
        "Meter",
        (0.287 + 0.039 * i, fy, 1.21),
        0.028,
        0.001,
        0.013,
        0,
        dim if i < 23 else amber,
    )
label("H A V E N    /    M R - 7", 0.792, -0.58595, 1.835, 0.091, ink)
label("VOLUME", 0.267, -0.58595, 0.941, 0.067, ink, 1.09)
label("SQUELCH", 0.663, -0.58595, 0.941, 0.067, ink, 1.09)
label("CHANNEL", 1.248, -0.58595, 0.238, 0.064, ink, 1.14)


def knob(x, z, r, a, mat, large=False):
    disc("Base seal", (x, -0.6, z), r * 1.085, 0.045, dark, 0.01)
    disc("Trim", (x, -0.627, z), r * 1.05, 0.033, chrome, 0.008)
    disc("Knob body", (x, -0.714, z), r, 0.16, rubber, 0.013)
    count = 48 if large else 32
    for i in range(count):
        t = tau * i / count
        plate(
            "Knurl rib",
            (x + r * sin(t), -0.712, z + r * cos(t)),
            0.016,
            0.121,
            0.012,
            0.004,
            navy,
            0.003,
            (0, t, 0),
        )
    disc("Bezel", (x, -0.793, z), r * 0.915, 0.031, chrome, 0.009)
    disc("Insert", (x, -0.81, z), r * 0.819, 0.031, mat, 0.012)
    plate(
        "Indicator",
        (x + r * 0.595 * sin(a), -0.827, z + r * 0.595 * cos(a)),
        0.024 if large else 0.013,
        0.003,
        r * 0.383,
        0.006,
        ivory if large else ink,
        0,
        (0, a, 0),
    )
    nticks = 41 if large else 21
    for i in range(nticks):
        t = radians(-132 + 264 * i / (nticks - 1))
        long = i % 5 == 0
        l = (0.059 if long else 0.026) * (1 if large else 0.65)
        radius = r * 1.085 + 0.025 + l * 0.5
        plate(
            "Scale",
            (x + radius * sin(t), -0.58595, z + radius * cos(t)),
            0.012 if long else 0.006,
            0.002,
            l,
            0,
            orange if i == nticks - 1 else ink,
            0,
            (0, t, 0),
        )


knob(0.267, 0.684, 0.137, -0.44, cream)
knob(0.663, 0.684, 0.137, 0.65, cream)
knob(1.248, 0.645, 0.267, 0.52, orange, True)
for x, text, color in [(0.267, "WX", navy), (0.663, "16", orange)]:
    plate("Switch seat", (x, -0.598, 0.326), 0.301, 0.035, 0.158, 0.049, dark, 0.01)
    plate("Key", (x, -0.642, 0.326), 0.27, 0.082, 0.132, 0.04, color, 0.018)
    label(text, x, -0.68345, 0.326, 0.082, ivory, 1.23)

group("04  |  Carry bail")
for s in [-1, 1]:
    x = s * 1.061
    plate("Socket gasket", (x, 0, 1.991), 0.313, 0.428, 0.056, 0.025, dark, 0.019)
    plate("Bail socket", (x, 0, 2.036), 0.278, 0.394, 0.1, 0.04, navy, 0.023)
    disc("Pivot", (x, -0.202, 2.045), 0.071, 0.035, chrome, 0.006)
    bolt(x, -0.22, 2.045)
    plate("Spigot", (x, 0, 2.152), 0.156, 0.239, 0.181, 0.018, chrome, 0.011)


# Continuous radiused U section with a matching underside.
def bail(name, y, d, mat, b, trim=0):
    pts = []
    for r, order in [(0.16 + trim, [-1, 1]), (0.16 - 0.172 + trim + 0.055, [1, -1])]:
        for s in order:
            p = [(s * (0.9 + r), 2.185)]
            p.extend(
                [
                    (s * (0.9 + r * cos(i * pi / 40)), 2.313 + r * sin(i * pi / 40))
                    for i in range(21)
                ]
            )
            pts.extend(p if s == order[0] else p[::-1])
    return extrude(name, (0, y, 0), pts[::-1], d, mat, b)


bail("Bail", 0, 0.257, navy, 0.021, 0.056)
plate("Grip", (0, 0, 2.472), 1.68, 0.292, 0.195, 0.074, orange, 0.049)
for s in [-1, 1]:
    plate("End clip", (0.803 * s, 0, 2.47), 0.061, 0.295, 0.183, 0.024, chrome, 0.019)
for i in range(-6, 7):
    plate("Grip grooves", (i * 0.105, 0, 2.376), 0.02, 0.198, 0.016, 0.006, red, 0.006)
disc("Aerial boot", (-1.477, 0.099, 2.016), 0.122, 0.093, dark, 0.018, up)
disc("Aerial swivel", (-1.477, 0.099, 2.084), 0.086, 0.093, chrome, 0.012, up)
origin = Vector((-1.477, 0.099, 2.105))
tilt = -0.34
axis = Vector((sin(tilt), 0, cos(tilt)))
for low, high, r, mat in [
    (0, 0.15, 0.068, navy),
    (0.14, 0.45, 0.033, chrome),
    (0.44, 0.69, 0.026, silver),
    (0.68, 0.85, 0.021, chrome),
    (0.415, 0.46, 0.038, chrome),
    (0.65, 0.69, 0.032, chrome),
    (0.824, 0.911, 0.039, navy),
]:
    disc(
        "Telescopic aerial",
        origin + axis * (low + high) / 2,
        r,
        high - low,
        mat,
        0.005,
        (P, tilt, 0),
    )

group("05  |  Battery door")
plate("Rear door seal", (0, 0.58, 0.68), 2.49, 0.037, 0.817, 0.092, dark, 0.009)
plate("Battery door", (0, 0.602, 0.68), 2.435, 0.053, 0.766, 0.075, navy, 0.013)
for x in [-1.05, 1.05]:
    for z in [0.433, 0.927]:
        bolt(x, 0.63, z, pi)
plate("Data plate", (0, 0.637, 0.68), 1.54, 0.019, 0.513, 0.036, cream, 0.006)
for z, txt, size in [
    (0.802, "H A V E N     /     M R - 7", 0.097),
    (0.661, "VHF    MARINE    RECEIVER", 0.075),
    (0.556, "DC  9 V    /    SERIAL  NO.  0072", 0.068),
]:
    label(txt, 0, 0.64695, z, size, ink, 1.12, back=True)
for i in range(29):
    x = (i - 14) * 0.098
    plate("Rear louvre", (x, 0.581, 1.51), 0.068, 0.031, 0.462, 0.032, navy, 0.013)
    plate("Vent slot", (x, 0.596, 1.51), 0.039, 0.004, 0.425, 0.018, black, 0.001)
    plate("Vane", (x + 0.017, 0.6, 1.51), 0.016, 0.019, 0.412, 0.007, navy, 0.004)

group("06  |  Breakwater")
plate("Quay", (0, -1.997, -0.64), 13, 6.95, 1.28, 0.052, stone, 0.046)
plate("Basin", (0, 11, -1.04), 160, 60, 0.2, 0.01, sea)
# One coil, three strands with independent lay and several yarns per strand.
for phi in range(3):

    def strand(t, phi=phi):
        a = 0.49 + t
        c = Vector((-3.28 + 0.996 * cos(a), -0.704 + 0.996 * sin(a), 0.086))
        radial = Vector((cos(a), sin(a), 0))
        normal = Vector((0, 0, 1))
        theta = 20 * t + phi * tau / 3
        return c + 0.043 * (radial * cos(theta) + normal * sin(theta))

    pts = [strand(i / 160) for i in range(-340, 461)]
    tube("Mooring line", pts, 0.043, rope, False)
    for j in range(5):
        yarn = []
        for i, pt in enumerate(pts[:-1]):
            tangent = (pts[i + 1] - pt).normalized()
            u = tangent.cross(Vector((0, 0, 1))).normalized()
            v = tangent.cross(u)
            theta = i * 0.26 + j * tau / 5
            yarn.append(pt + 0.041 * (cos(theta) * u + sin(theta) * v))
        tube("Yarn", yarn, 0.004, rope, False)

# Water beads on upward faces, a few rain beads on the exposed front.
water = material("Rain", (0.942, 0.98, 0.99), 0.075)
water_bs = water.node_tree.nodes.get("Principled BSDF")
water_bs.inputs["Transmission Weight"].default_value = 1
water_bs.inputs["IOR"].default_value = 1.333
beads, caps = [], []


def bead(x, y, z, r, slope=0):
    c = Vector((x, y, z))
    first = len(beads)
    rot = Euler((slope, 0, 0)).to_matrix()
    for j in range(5):
        a = (j + 0.035) * pi / 8
        for i in range(12):
            theta = i * tau / 12
            offset = Vector(
                (cos(theta) * sin(a), sin(theta) * sin(a) * 1.18, 0.64 * cos(a))
            )
            beads.append(c + rot @ offset * r)
            if j:
                k = first + 12 * j + i
                n = first + 12 * j + (i + 1) % 12
                caps.append((k - 12, k, n, n - 12))
    caps.append(tuple(range(first, first + 12)))
    caps.append(tuple(range(first + 59, first + 47, -1)))


for xmin, xmax, ymin, ymax, z, num, size in [
    (-0.89, 0.89, -0.255, 0.26, 1.985, 65, 0.022),
    (-1.42, 1.42, -0.518, -0.441, 1.99, 42, 0.012),
    (-0.715, 0.715, -0.09, 0.09, 2.5695, 37, 0.018),
    (-3.2, 3.2, -2.75, -0.729, 0, 174, 0.028),
    (1.86, 3.2, -0.7, 1.41, 0, 75, 0.025),
]:
    used = []
    for i in range(num):
        x, y = rng.uniform(xmin, xmax), rng.uniform(ymin, ymax)
        r = size * (0.2 + 0.8 * rng.random() ** 3)
        if any((x - u) ** 2 + (y - v) ** 2 < (1.22 * (r + w)) ** 2 for u, v, w in used):
            continue
        used.append((x, y, r))
        bead(x, y, z, r)
for x, z in [
    (-1.563, 1.615),
    (-1.6, 1.506),
    (-1.628, 1.57),
    (-1.47, 1.63),
    (-0.348, 1.825),
    (-0.307, 1.796),
    (-0.289, 1.756),
    (-0.23, 1.809),
    (0.089, 1.784),
    (0.119, 1.754),
    (1.63, 1.37),
    (1.625, 1.321),
    (1.606, 1.267),
]:
    bead(x, -0.5855, z, rng.uniform(0.005, 0.019), P)
ob = mesh("Beads", beads, caps, water)
# Avoid the opaque shadows of small transmissive drops without path-guided caustics.
ob.visible_shadow = False
for f in ob.data.polygons:
    f.use_smooth = True

group("06b  |  Across the channel")
warm = material("Sodium vapor", (1, 0.29, 0.072), 0.35, glow=14)
cool = material("Pier lamp", (0.43, 0.81, 1), 0.35, glow=8)
redlamp = material("Beacon", (1, 0.063, 0.009), 0.35, glow=16)
haze = material("Blue distance", (0.024, 0.073, 0.091), 0.7, glow=0.31)


def pier(x, d, h):
    return (0.9 * x - 0.435 * d, 0.435 * x + 0.9 * d, h)


for i in range(19):
    x, d = rng.uniform(-11, 10), rng.uniform(15, 20)
    plate(
        "Distant shed",
        pier(x, d, -0.385),
        rng.uniform(1, 3),
        2,
        rng.uniform(2.2, 3.6),
        0,
        haze,
    )
for x, z in [(-6.25, 1.983), (7.5, 1.74), (-7.4, 1.7)]:
    d = 12
    tube(
        "Tower",
        [pier(x - 0.56, d, -1), pier(x, d, z + 0.62), pier(x + 0.57, d, -1)],
        0.052,
        haze,
        False,
    )
    tube(
        "Boom",
        [pier(x - 1.65, d, z - 0.12), pier(x + 2.37, d, z + 0.25)],
        0.079,
        haze,
        False,
    )
    tube(
        "Stay",
        [
            pier(x - 1.46, d, z - 0.12),
            pier(x, d, z + 0.62),
            pier(x + 2.31, d, z + 0.25),
        ],
        0.027,
        haze,
        False,
    )
    disc("Beacon", pier(x, d, z + 0.62), 0.064, 0.06, redlamp)
for i in range(32):
    x, d = rng.uniform(-8, 8), rng.uniform(10, 14)
    if abs(x) < 3.8:
        continue
    if x > 0:
        x += 0.61
    z = rng.choice([0.12, 0.72, 1.05]) + rng.uniform(-0.07, 0.07)
    disc("Lamppost", pier(x, d, -1 + z / 2), 0.02, 2 + z, haze, rot=up, n=12)
    disc(
        "Port",
        pier(x, d, z),
        rng.uniform(0.018, 0.081),
        0.03,
        rng.choice([warm, warm, cool]),
    )
for x, d, h in [(-4.22, 5, 1.19), (-4.55, 5, 0.73), (4.89, 6, 0.56), (4.32, 6, 0.43)]:
    disc("Pile", pier(x, d, -0.97 + h / 2), 0.185, 2 + h, navy, 0.021, up)
    disc("Pile band", pier(x, d, h - 0.14), 0.19, 0.105, cream, 0.004, up)
for x, d, h in [(-4.11, 4.59, 1.83), (4.827, 6.43, 1.8)]:
    disc("Fixture", pier(x, d, -0.97 + h / 2), 0.035, 2 + h, navy, 0.004, up)
    disc("Marker", pier(x, d, h), 0.085, 0.175, warm, 0.012, up)

group("07  |  Cinematography")
scene.world = bpy.data.worlds.new("Sky")
if scene.world.node_tree is None:
    scene.world.use_nodes = True
sky = scene.world.node_tree.nodes.get("Background")
lights = []


def area(name, loc, target, w, h, power, color):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = w, h
    data.energy, data.color = power, color
    lights.append((data, power))
    return link(
        name,
        data,
        loc,
        (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(),
    )


area(
    "Dockside softbox",
    (-4.75, -2.48, 4.78),
    (-0.5, 0, 1),
    3.19,
    1.84,
    581,
    (1, 0.799, 0.585),
)
area("Open sky", (1.5, 2.83, 4.6), (0, 0, 1), 4.2, 1.1, 700, (0.426, 0.762, 1))
area("White card", (3.96, -2.9, 2.6), (0, 0, 0.9), 1.2, 3.6, 76, (0.564, 0.78, 1))
area("Port sodium", (-4.27, 2.28, 1.92), (-1, 0, 1), 1.35, 1.74, 146, (1, 0.303, 0.09))
cam = link("Camera", bpy.data.cameras.new("Camera"), (0, 0, 0))
scene.camera = cam
cam.data.lens = 53
cam.data.dof.use_dof = True
cam.data.dof.aperture_fstop = 0.38


def shot(rear=False):
    cam.location = (-4.65, 7.9, 3.55) if rear else (3.85, -8.03, 3.14)
    target = Vector((-0.06, 0, 1.329))
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.dof.focus_distance = (
        Vector((0.26, 0.54 if rear else -0.59, 1.25)) - cam.location
    ).length


def configure(detail, lit):
    for nt, src, dst in switches:
        for old in list(dst.links):
            nt.links.remove(old)
        if detail:
            nt.links.new(src, dst)
    for lamp, power in lights:
        lamp.energy = power if lit else 0
    sky.inputs["Color"].default_value = (
        (0.025, 0.067, 0.093, 1) if lit else (0.68, 0.68, 0.68, 1)
    )


def capture():
    """Compare evaluated vertices and polygon topology, including converted text and curves."""
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    sig = hashlib.sha256()
    objects = vertices = polygons = 0
    for ob in sorted(scene.objects, key=lambda obj: obj.name):
        if ob.type not in {"MESH", "FONT", "CURVE"}:
            continue
        ev = ob.evaluated_get(depsgraph)
        geo = ev.to_mesh()
        try:
            nv, nf = len(geo.vertices), len(geo.polygons)
            sig.update(ob.name.encode() + b"\0")
            sig.update(struct.pack("<II", nv, nf))
            matrix = ev.matrix_world
            for v in geo.vertices:
                sig.update(struct.pack("<fff", *(matrix @ v.co)))
            for prop, items in [
                ("loop_total", geo.polygons),
                ("vertex_index", geo.loops),
            ]:
                buf = array.array("i", [0]) * len(items)
                items.foreach_get(prop, buf)
                sig.update(buf.tobytes())
            objects += 1
            vertices += nv
            polygons += nf
        finally:
            ev.to_mesh_clear()
    camera = {
        "matrix": [list(row) for row in cam.matrix_world],
        "transform": scene.view_settings.view_transform,
        "look": scene.view_settings.look,
        "dof": cam.data.dof.use_dof,
        "shift": [cam.data.shift_x, cam.data.shift_y],
        "exposure": scene.view_settings.exposure,
        "lens_mm": cam.data.lens,
        "sensor_mm": cam.data.sensor_width,
        "focus_distance": cam.data.dof.focus_distance,
        "fstop": cam.data.dof.aperture_fstop,
        "size": [scene.render.resolution_x, scene.render.resolution_y],
    }
    camera_hash = hashlib.sha256(
        json.dumps(camera, sort_keys=True).encode()
    ).hexdigest()
    return {
        "objects": objects,
        "vertices": vertices,
        "polygons": polygons,
        "geometry": sig.hexdigest(),
        "camera": camera,
        "camera_hash": camera_hash,
    }


hero = None
records = {}
for view in args.views:
    shot(view == "rear")
    configure(view not in ("00", "01"), view not in ("00", "10"))
    record = capture()
    if view != "rear":
        if hero is None:
            hero = record
        assert hero == record, "Geometry or camera drift"
    records[view] = {
        **record,
        "detail": view not in ("00", "01"),
        "lighting": view not in ("00", "10"),
        "blender": bpy.app.version_string,
        "max_samples": args.samples,
    }
    print("HARBOR", view, record["geometry"], record["camera_hash"], flush=True)
    scene.render.filepath = str(args.out / (view + ".png"))
    bpy.ops.render.render(write_still=True)
    records[view]["png_sha256"] = hashlib.sha256(
        Path(scene.render.filepath).read_bytes()
    ).hexdigest()
assert len({row["geometry"] for row in records.values()}) == 1
(args.out / "checks.json").write_text(json.dumps(records, indent=2) + "\n")
if args.blend:
    shot()
    configure(True, True)
    scene.render.filepath = "//11.png"
    bpy.ops.wm.save_as_mainfile(filepath=str(args.out / "harbor.blend"))
