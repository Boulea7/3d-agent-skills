"""Coast station No. 7. Change the bell tessellation, keep the shot fixed."""

import argparse
import json
import sys
from math import cos, pi, sin, tau
from pathlib import Path
from time import perf_counter

import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

parser = argparse.ArgumentParser()
parser.add_argument("--out", type=Path, required=True)
parser.add_argument("--width", type=int, default=1024)
parser.add_argument("--samples", type=int, default=24)
parser.add_argument("--segments", type=int, nargs="+", default=[16, 32, 64, 192])
parser.add_argument(
    "--views", choices=["near", "far"], nargs="+", default=["near", "far"]
)
parser.add_argument("--blend", action="store_true")
parser.add_argument(
    "--geometry-only", action="store_true", help="Measure without rendering PNGs."
)
args = parser.parse_args(
    sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
)
if not bpy.app.background:
    parser.error("Run in a fresh background Blender process.")
if args.width < 64 or args.samples < 1 or min(args.segments) < 3:
    parser.error("Use width >= 64, samples >= 1 and segments >= 3.")
if len(set(args.segments)) != len(args.segments) or len(set(args.views)) != len(
    args.views
):
    parser.error("Each view and segment count must be unique.")
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.unit_settings.system = "METRIC"
scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = args.samples
scene.cycles.seed = 7
scene.cycles.use_adaptive_sampling = False
scene.cycles.max_bounces = 5
scene.cycles.use_denoising = True
scene.render.resolution_x = args.width
scene.render.resolution_y = round(args.width * 0.75)
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGB"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"


def finish(name, rgb, rough, metal=0, grain=False):
    mat = bpy.data.materials.new(name)
    tree = mat.node_tree
    node = tree.nodes["Principled BSDF"]
    node.inputs["Base Color"].default_value = (*rgb, 1)
    node.inputs["Metallic"].default_value = metal
    node.inputs["Roughness"].default_value = rough
    if grain:

        def add(kind, x, y, **values):
            n = tree.nodes.new("ShaderNode" + kind)
            n.location = x, y
            for key, val in values.items():
                if isinstance(val, bpy.types.NodeSocket):
                    tree.links.new(val, n.inputs[key])
                else:
                    n.inputs[key].default_value = val
            return n.outputs[0]

        xyz = tree.nodes.new("ShaderNodeTexCoord")
        xyz.location = -1260, 0
        # Physical object coordinates keep the grain independent of the LOD.
        p = xyz.outputs["Object"]
        patch = add("TexNoise", -970, 260, Vector=p, Scale=14, Detail=4)
        gloss = add(
            "MapRange",
            -675,
            270,
            **{
                "Value": patch,
                "From Min": 0.25,
                "From Max": 0.75,
                "To Min": rough - 0.15,
                "To Max": rough + 0.16,
            },
        )
        fine = add("TexNoise", -970, -140, Vector=p, Scale=168, Detail=2)
        bump = add("Bump", -650, -110, Height=fine, Strength=0.48, Distance=0.00086)
        tree.links.new(bump, node.inputs["Normal"])
        tree.links.new(gloss, node.inputs["Roughness"])
    return mat


ivory = finish("Porcelain enamel", (0.77, 0.635, 0.407), 0.31, grain=True)
red = finish("Rescue orange", (0.595, 0.047, 0.014), 0.28, grain=True)
ink = finish("Blue black rubber", (0.007, 0.014, 0.023), 0.48)
brass = finish("Naval brass", (0.65, 0.34, 0.088), 0.29, 1, True)
# Oxide accumulates where the collar traps moisture against the enamel.
tree = ivory.node_tree
coat = tree.nodes["Principled BSDF"]
split = tree.nodes.new("ShaderNodeSeparateXYZ")
split.location = -940, 660
tree.links.new(tree.nodes["Texture Coordinate"].outputs["Object"], split.inputs[0])
distance = tree.nodes.new("ShaderNodeMath")
distance.operation = "MULTIPLY_ADD"
distance.location = -700, 685
tree.links.new(tree.nodes["Noise Texture"].outputs[0], distance.inputs[0])
distance.inputs[1].default_value = 0.128
tree.links.new(split.outputs[0], distance.inputs[2])
rust = tree.nodes.new("ShaderNodeValToRGB")
rust.location = -490, 695
rust.color_ramp.elements[0].position = 0.791
rust.color_ramp.elements[1].position = 0.798
tree.links.new(distance.outputs[0], rust.inputs[0])
for socket, value, oxide, x, y in [
    ("Base Color", (0.77, 0.635, 0.407, 1), (0.22, 0.052, 0.009, 1), -197, 645),
    (
        "Roughness",
        coat.inputs["Roughness"].links[0].from_socket,
        (0.73,) * 4,
        -204,
        295,
    ),
]:
    mix = tree.nodes.new("ShaderNodeMixRGB")
    mix.location = x, y
    tree.links.new(rust.outputs[0], mix.inputs[0])
    if isinstance(value, bpy.types.NodeSocket):
        tree.links.new(value, mix.inputs[1])
    else:
        mix.inputs[1].default_value = value
    mix.inputs[2].default_value = oxide
    tree.links.new(mix.outputs[0], coat.inputs[socket])

steel = finish("Brushed steel", (0.43, 0.5, 0.54), 0.28, 1, True)
slate = finish("Lacquered slate", (0.021, 0.074, 0.09), 0.26, grain=True)


def assign(ob, name, mat, edge=0):
    ob.name = name
    ob.data.materials.append(mat)
    if edge:
        mod = ob.modifiers.new("Edge roll", "BEVEL")
        mod.width = edge
        mod.segments = 3
        mod.harden_normals = True
    return ob


def cyl(name, xyz, r, depth, mat, axis="X", n=48, edge=0.003):
    rot = {"X": (0, pi / 2, 0), "Y": (pi / 2, 0, 0), "Z": (0, 0, 0)}
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=n, radius=r, depth=depth, location=xyz, rotation=rot[axis]
    )
    ob = assign(bpy.context.object, name, mat, edge)
    for poly in ob.data.polygons:
        poly.use_smooth = len(poly.vertices) == 4 and n > 8
    return ob


blocks = {}


def box(name, pos, size, mat, edge=0.008):
    key = (size, mat, edge)
    if key in blocks:
        ob = blocks[key].copy()
        scene.collection.objects.link(ob)
        ob.name = name
    else:
        x, y, z = (v / 2 for v in size)
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(
            [
                (u, v, w)
                for w in [-z, z]
                for u, v in [(-x, -y), (x, -y), (x, y), (-x, y)]
            ],
            [],
            [(3, 2, 1, 0), (4, 5, 6, 7)]
            + [(i, (i + 1) % 4, (i + 1) % 4 + 4, i + 4) for i in range(4)],
        )
        ob = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(ob)
        blocks[key] = assign(ob, name, mat, edge)
    ob.location = pos
    return ob


def cord(points):
    curve = bpy.data.curves.new("Power cable", "CURVE")
    curve.dimensions = "3D"
    curve.bevel_depth = 0.011
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(len(points) - 1)
    for pt, xyz in zip(spline.bezier_points, points):
        pt.co = xyz
        pt.handle_left_type = pt.handle_right_type = "AUTO"
    ob = bpy.data.objects.new("Power cable", curve)
    scene.collection.objects.link(ob)
    return assign(ob, "Power cable", ink)


# The profile winds along the outside, around the rolled lip and back inside.
RADIUS = 0.485
RIM_X = 0.740
flare = [
    (0.04 + 0.685 * t, 0.107 + 0.357 * (0.24 * t + 0.76 * t**3))
    for t in (i / 24 for i in range(25))
]
lip = [
    (RIM_X + 0.015 * sin(a), RADIUS - 0.015 + 0.015 * cos(a))
    for a in ((i - 3) * pi / 8 for i in range(12))
]
profile = flare + lip + [(x, r - 0.007) for x, r in reversed(flare)]


def shell(n):
    verts = [
        (x, r * cos(tau * i / n), r * sin(tau * i / n))
        for x, r in profile
        for i in range(n)
    ]
    faces = []
    for row in range(len(profile)):
        a, b = row * n, (row + 1) % len(profile) * n
        for i in range(n):
            j = (i + 1) % n
            faces.append((a + i, a + j, b + j, b + i))
    mesh = bpy.data.meshes.new(f"Spun bell {n}")
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(ivory)
    mesh.materials.append(brass)
    for poly in mesh.polygons:
        poly.use_smooth = True
        poly.material_index = int(
            len(flare) <= poly.index // n < len(flare) + len(lip) - 1
        )
    return mesh


bell = bpy.data.objects.new("Bell", shell(args.segments[0]))
scene.collection.objects.link(bell)
cyl("Coil", (-0.165, 0, 0), 0.172, 0.36, ivory, edge=0.027)
cyl("Rear cap", (-0.37, 0, 0), 0.149, 0.08, slate, edge=0.03)
cyl("Shoulder", (-0.01, 0, 0), 0.184, 0.043, slate, edge=0.006)
cyl("Lock ring", (0.021, 0, 0), 0.164, 0.026, brass)
cyl("Throat", (0.04, 0, 0), 0.127, 0.03, slate)
cyl("Phase plug", (0.205, 0, 0), 0.066, 0.314, slate, edge=0.015)
cyl("Collar", (0.35, 0, 0), 0.068, 0.018, brass)
cyl("Dust cap", (0.377, 0, 0), 0.064, 0.051, slate, edge=0.022)
cyl("Plug badge", (0.403, 0, 0), 0.028, 0.003, brass, edge=0.001)
for i in range(10):
    a = tau * i / 10
    cyl(
        "Fastener",
        (0.039, 0.143 * cos(a), 0.143 * sin(a)),
        0.009,
        0.014,
        steel,
        n=6,
        edge=0.001,
    )
for x in (-0.31, -0.278, -0.246):
    cyl("Cooling rib", (x, 0, 0), 0.179, 0.014, ivory, edge=0.005)
cyl("Strap", (-0.139, 0, 0), 0.182, 0.095, red)
cyl("Gland", (-0.437, 0, 0), 0.043, 0.074, brass, n=6)
cyl("Outlet", (-0.49, 0, 0), 0.028, 0.04, ink)
cord(
    [
        (-0.50, 0, 0),
        (-0.585, 0, -0.042),
        (-0.56, -0.06, -0.36),
        (-0.365, -0.115, -0.575),
        (-0.139, 0, -0.621),
    ]
)
for side in [-1, 1]:

    def arm(name, y, r, depth, mat, n=48, side=side):
        return cyl(name, (-0.14, side * y, 0), r, depth, mat, "Y", n)

    arm("Pivot", 0.185, 0.069, 0.043, slate)
    arm("Top of fork", 0.218, 0.067, 0.035, red)
    box("Fork", (-0.14, side * 0.218, -0.1845), (0.134, 0.036, 0.369), red)
    arm("Washer", 0.24, 0.053, 0.013, steel)
    arm("Clamp", 0.258, 0.036, 0.028, brass, 6)
    arm("Axle", 0.273, 0.018, 0.01, steel)

# A service number faces the maintenance walkway.
box("ID plate", (-0.14, -0.24, -0.223), (0.094, 0.008, 0.139), slate, 0.004)
bpy.ops.object.text_add(location=(-0.14, -0.244, -0.221), rotation=(pi / 2, 0, 0))
letters = assign(bpy.context.object, "Station mark", ivory)
letters.data.body = "07"
letters.data.size = 0.071
letters.data.align_x = letters.data.align_y = "CENTER"
letters.data.extrude = 0.0004
for z in [-0.171, -0.275]:
    cyl("Rivet", (-0.14, -0.241, z), 0.006, 0.011, brass, "Y", 16, 0.001)
box("Yoke", (-0.14, 0, -0.392), (0.134, 0.472, 0.046), red)
for z, r, d, mat in [
    (-0.446, 0.089, 0.067, brass),
    (-0.515, 0.127, 0.095, red),
    (-0.57, 0.142, 0.034, slate),
    (-1.088, 0.077, 1.016, red),
]:
    cyl("Signal mast", (-0.14, 0, z), r, d, mat, "Z")


# Keep the radio room and aerial in the scene at both distances.
def beam(name, a, b, r, mat):
    a, b = Vector(a), Vector(b)
    ob = cyl(name, (a + b) / 2, r, (b - a).length, mat, "Z", 12, 0)
    ob.rotation_euler = (b - a).to_track_quat("Z", "Y").to_euler()


cyl("Mast shoe", (-0.14, 0, -1.585), 0.16, 0.26, slate, "Z")
for z in (-1.397, -1.276):
    cyl("Safety band", (-0.14, 0, z), 0.079, 0.063, ivory, "Z")
box("Lookout", (-1.52, 2, -5.01), (5.68, 6, 3.018), red)
box("Eave", (-1.52, 2, -2.045), (6.46, 6.73, 0.17), slate)
# The flue anchors the right side of the skyline.
for z, r, h, m in [
    (-0.82, 0.105, 1.37, slate),
    (-1.41, 0.172, 0.31, red),
    (-0.356, 0.108, 0.049, brass),
    (-0.17, 0.139, 0.048, steel),
    (-0.12, 0.102, 0.137, ink),
    (-0.024, 0.181, 0.072, slate),
]:
    cyl("Flue", (-0.39, 4.12, z), r, h, m, "Z", 24, 0.008)
for i in range(16):
    box(
        "Gable",
        (-1.52, -1.236, -1.972 + i * 0.04),
        (6.35 - 0.393 * i, 0.12, 0.047),
        red,
        0.003,
    )
for side in (-1, 1):
    for y in (-1.34, 5.34):
        for z in (0, 0.13):
            beam(
                "Roof fascia",
                (-1.52, y, -1.35 - z),
                (-1.52 + side * 3.2, y, -1.9 - z),
                0.085,
                red,
            )
    roof = box("Seamed roof", (-1.52 + side * 1.60, 2, -1.645), (3.26, 6.76, 0.11), red)
    roof.rotation_euler.y = side * 0.17
    for i in range(15):
        y = -1.32 + 0.475 * i
        beam(
            "Standing seam",
            (-1.52, y, -1.285),
            (-1.52 + side * 3.2, y, -1.835),
            0.02,
            red,
        )
beam("Ridge", (-1.52, -1.4, -1.316), (-1.52, 5.4, -1.316), 0.091, red)
beam("Aerial", (-2.72, -0.65, -1.62), (-2.72, -0.65, 1.3), 0.044, red)
beam("Upper spar", (-2.72, -0.65, 1.3), (-2.36, -0.32, 2.3), 0.021, steel)
for z in [0.42, 1.25]:
    beam("Crossbar", (-3.1, -0.65, z), (-2.31, -0.65, z), 0.036, slate)
for x, y, z in [(-4.53, -1, -1.884), (-1.81, -1.22, -1.39), (-2.7, 0.2, -1.54)]:
    beam("Stay", (x, y, z), (-2.72, -0.65, 1.22), 0.009, ink)
for pos in [(-4.43, -1, -1.86), (-0.96, -0.7, -1.44)]:
    beam("Aerial brace", pos, (-2.72, -0.65, 0.21), 0.031, red)
# Recessed instrument room, warm against the open sky.
glass = finish("Glazing", (0.94, 0.985, 1), 0.039)
pane = glass.node_tree.nodes["Principled BSDF"]
pane.inputs["Transmission Weight"].default_value = 1
pane.inputs["IOR"].default_value = 1.5
lamp = finish("Frosted bulbs", (1, 0.89, 0.61), 0.27)
emission = lamp.node_tree.nodes["Principled BSDF"].inputs
emission["Emission Color"].default_value = (1, 0.58, 0.163, 1)
emission["Emission Strength"].default_value = 6
box("Back wall", (-4.32, 2, -2.8), (0.11, 6, 1.48), ivory)
box("Station chart", (-1.52, 4.95, -2.8), (5.67, 0.15, 1.48), ivory)
box("Deck", (-1.52, 2, -3.542), (6, 6.21, 0.126), slate)
box("Desk", (-1.54, -0.696, -3.432), (5.54, 0.48, 0.094), brass)
for i in range(8):
    x, y = -4.005 + 0.71 * i, -0.625 + 0.75 * i
    box("West pane", (x, -0.957, -2.813), (0.71, 0.011, 1.38), glass, 0)
    box("South pane", (1.276, y, -2.813), (0.011, 0.75, 1.38), glass, 0)
    if i in (1, 4, 7):
        box("Receiver", (x, -0.733, -3.241), (0.435, 0.245, 0.288), slate)
        beam(
            "Receiver aerial",
            (x, -0.722, -3.128),
            (x + 0.105, -0.722, -2.87),
            0.011,
            steel,
        )
    if i in (1, 3, 6):
        cyl("Opal light", (x, -0.487, -2.548), 0.098, 0.125, lamp, "Z", 16)
        cyl("Shade", (x, -0.487, -2.455), 0.168, 0.072, slate, "Z", 16)
        beam("Drop", (x, -0.487, -2.46), (x, -0.487, -2.11), 0.012, ink)
    if i in (2, 3, 7):
        h = 0.42 if i == 3 else 0.265
        box("Instrument", (0.988, y, -3.479 + h / 2), (0.32, 0.52, h), slate)
        box("Dial", (1.15, y, -3.51 + h), (0.024, 0.32, 0.038), lamp, 0.002)
    if i in (0, 5):
        box("Slatted blind", (1.224, y, -2.366), (0.055, 0.73, 0.479), brass)
        for j in range(4):
            box(
                "Slat",
                (1.215, y, -2.646 - j * 0.076),
                (0.089, 0.73, 0.036),
                ivory,
                0.003,
            )
for i in range(3):
    box("Shelf", (-3.85, 1.85, -2.59 - 0.356 * i), (0.94, 4.85, 0.078), slate)
for i in range(6):
    z = -3.479 + 0.057 * (i + 0.5)
    box(
        "Stacked chart", (0.93, 2.375, z), (0.302, 0.45, 0.057), ivory
    ).rotation_euler.z = 0.4 * sin(i)
for i in range(9):
    x, y = -4.36 + 0.71 * i, -1 + 0.75 * i
    box("West post", (x, -0.983, -2.807), (0.058, 0.114, 1.42), slate)
    box("South post", (1.303, y, -2.807), (0.114, 0.058, 1.42), slate)
    box("Wall joint", (x, -1.016, -5), (0.044, 0.044, 2.918), red)
    box("Wall joint", (1.33, y, -5), (0.043, 0.042, 2.918), red)
for xyz in [(-2.43, 0.53, -2.82), (0.25, 2.87, -2.817)]:
    bpy.ops.object.light_add(type="POINT", location=xyz)
    bulb = bpy.context.object
    bulb.name = "Radio room"
    bulb.data.energy = 164
    bulb.data.color = (1, 0.426, 0.096)
    bulb.data.shadow_soft_size = 0.53
    # The fixtures are modeled above. Keep soft fills out of the glass view.
    bulb.visible_transmission = False
for z in [-2.18, -2.62, -3.51]:
    box("West rail", (-1.52, -1.041, z), (5.73, 0.102, 0.063), slate)
    box("South rail", (1.371, 2, z), (0.102, 6.15, 0.063), slate)
for i in range(5):
    x, y = -4.36 + 1.42 * i, -1 + 1.5 * i
    beam("Knee", (x, -1.038, -2.63), (x, -1.34, -2.11), 0.043, slate)
    beam("Knee", (1.35, y, -2.63), (1.66, y, -2.11), 0.043, slate)
# Vent and ladder sit below the windows, clear of the signal.
for i in range(6):
    box(
        "Vent", (1.347, 0.093, -3.867 - 0.068 * i), (0.133, 0.947, 0.038), slate
    ).rotation_euler.y = 0.41
for x in (-3.36, -2.89):
    beam("Ladder", (x, -1.156, -6.51), (x, -1.156, -3.573), 0.037, steel)
for i in range(10):
    z = -3.674 - 0.29 * i
    beam("Rung", (-3.36, -1.156, z), (-2.89, -1.156, z), 0.027, steel)
for z in [-3.66, -5.39, -6.44]:
    for x in [-3.36, -2.89]:
        beam("Stand-off", (x, -1.17, z), (x, -0.98, z), 0.037, slate)


def aim(ob, target):
    ob.rotation_euler = (
        (Vector(target) - ob.location).to_track_quat("-Z", "Y").to_euler()
    )


def source(name, xyz, color, watts, w, h):
    bpy.ops.object.light_add(type="AREA", location=xyz)
    ob = bpy.context.object
    ob.name = name
    ob.data.shape = "RECTANGLE"
    ob.data.color = color
    ob.data.size = w
    ob.data.size_y = h
    ob.data.energy = watts
    aim(ob, (0.1, 0, 0))


scene.world = bpy.data.worlds.new("After the squall")
nt = scene.world.node_tree
sky = nt.nodes["Background"]
sky.inputs["Strength"].default_value = 0.347
coord = nt.nodes.new("ShaderNodeTexCoord")
coord.location = -945, 0
split = nt.nodes.new("ShaderNodeSeparateXYZ")
split.location = -687, 0
spread = nt.nodes.new("ShaderNodeMapRange")
spread.location = -490, 0
spread.inputs["From Min"].default_value = -0.165
spread.inputs["From Max"].default_value = 0.235
ramp = nt.nodes.new("ShaderNodeValToRGB")
ramp.location = -256, 0
ramp.color_ramp.elements[0].color = (0.44, 0.656, 0.85, 1)
ramp.color_ramp.elements[1].color = (0.032, 0.085, 0.175, 1)
nt.links.new(coord.outputs["Generated"], split.inputs[0])
nt.links.new(split.outputs[2], spread.inputs[0])
nt.links.new(spread.outputs[0], ramp.inputs[0])
# Break up the overhead sky with long bands of low cloud.
sky.location = 370, 60
nt.nodes["World Output"].location = 620, 60
wind = nt.nodes.new("ShaderNodeVectorMath")
wind.location = -660, -235
wind.operation = "MULTIPLY"
wind.inputs[1].default_value = (1, 1, 3.7)
nt.links.new(coord.outputs["Generated"], wind.inputs[0])
cloud = nt.nodes.new("ShaderNodeTexNoise")
cloud.location = -480, -270
cloud.inputs["Scale"].default_value = 1.87
cloud.inputs["Detail"].default_value = 7
cloud.inputs["Roughness"].default_value = 0.6
nt.links.new(wind.outputs[0], cloud.inputs["Vector"])
wisps = nt.nodes.new("ShaderNodeValToRGB")
wisps.location = -246, -275
wisps.color_ramp.elements[0].position = 0.431
wisps.color_ramp.elements[1].position = 0.711
nt.links.new(cloud.outputs[0], wisps.inputs[0])
mix = nt.nodes.new("ShaderNodeMixRGB")
mix.location = 80, 0
mix.inputs[2].default_value = (1.25, 1.275, 1.38, 1)
nt.links.new(wisps.outputs[0], mix.inputs[0])
nt.links.new(ramp.outputs[0], mix.inputs[1])
nt.links.new(mix.outputs[0], sky.inputs[0])
source("Sun through cloud", (-1.6, -1.85, 2.3), (1, 0.68, 0.4), 174, 1.5, 0.42)
source("Cold sky", (0.3, 1.3, 1.55), (0.35, 0.63, 1), 141, 2, 0.9)
source("Glint", (1.7, 1.3, 1.6), (1, 0.64, 0.34), 71, 0.37, 0.48)
source("Window", (1.9, -1.45, -0.35), (0.75, 0.86, 1), 17, 0.39, 1.65)
bpy.ops.object.light_add(type="SUN", location=(-1.4, -1.27, 0.82))
sun = bpy.context.object
sun.name = "Late opening in the clouds"
sun.data.angle = 0.084
sun.data.energy = 2.42
sun.data.color = (1, 0.655, 0.366)
aim(sun, (0, 0, 0))
bpy.ops.object.camera_add()
cam = scene.camera = bpy.context.object
cam.data.lens = 66
target = Vector((0.277, 0, 0.012))


def rim_error(n):
    """Project the arc midpoint and measure its distance to the chord, in pixels."""

    def screen(p):
        uv = world_to_camera_view(scene, cam, bell.matrix_world @ p)
        return Vector((uv.x * args.width, uv.y * scene.render.resolution_y))

    outer_row = max(range(len(lip)), key=lambda k: lip[k][1])
    start = (len(flare) + outer_row) * n
    ring = [screen(v.co) for v in bell.data.vertices[start : start + n]]
    errors = []
    for i, a in enumerate(ring):
        b = ring[(i + 1) % n]
        angle = tau * (i + 0.5) / n
        m = screen(Vector((RIM_X, RADIUS * cos(angle), RADIUS * sin(angle))))
        u = b - a
        errors.append((m - a - u * (m - a).dot(u) / u.length_squared).length)
    return max(errors)


def scene_triangles():
    # Count evaluated mesh instances, including bevels, text and cable.
    total = 0
    for entry in bpy.context.evaluated_depsgraph_get().object_instances:
        ob = entry.object
        if ob.type == "MESH":
            total += len(ob.data.loop_triangles)
        elif ob.type in {"FONT", "CURVE"}:
            total += len(ob.to_mesh().loop_triangles)
            ob.to_mesh_clear()
    return total


rows = []
for n in args.segments:
    if n != args.segments[0]:
        bell.data = shell(n)
    for view in args.views:
        cam.location = target + Vector((2.89, -2.55, -0.405)) * (
            1 if view == "near" else 5
        )
        aim(cam, target if view == "near" else Vector((-0.017, 0.221, -1.29)))
        bpy.context.view_layer.update()
        name = f"{view}-{n}"
        total = scene_triangles()
        if args.blend:
            scene.render.filepath = "//" + name + ".png"
            bpy.ops.wm.save_as_mainfile(
                filepath=str(out / (name + ".blend")), copy=True, relative_remap=False
            )
        elapsed = None
        if not args.geometry_only:
            scene.render.filepath = str(out / (name + ".png"))
            start = perf_counter()
            bpy.ops.render.render(write_still=True)
            elapsed = round(perf_counter() - start, 3)
        row = {
            "view": view,
            "segments": n,
            "bell_triangles": len(bell.data.loop_triangles),
            "rim_px": round(rim_error(n), 3),
            "scene_triangles": total,
            "seconds": elapsed,
        }
        rows.append(row)
        print(name, row, flush=True)
result = {
    "blender": bpy.app.version_string,
    "width": args.width,
    "height": scene.render.resolution_y,
    "samples": None if args.geometry_only else args.samples,
    "rows": rows,
}
(out / "measurements.json").write_text(
    json.dumps(result, indent=2) + "\n", encoding="utf-8"
)
