"""Check the scene unit contract."""

import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
args = parser.parse_args(argv)
if not bpy.app.background:
    raise RuntimeError("Run Blender in background mode.")
bpy.ops.wm.open_mainfile(filepath=args.blend, use_scripts=False)
units = bpy.context.scene.unit_settings
issues = []
if units.system != "METRIC":
    issues.append(f"unit_system={units.system or 'NONE'}")
if abs(units.scale_length - 0.01) > 1e-6:
    issues.append(f"scale_length={units.scale_length:g},expected=0.01")
asset = bpy.context.scene.objects.get("MeasuredAsset")
if not asset or asset.type != "MESH":
    issues.append("missing_measured_asset")
else:
    dimensions_mm = tuple(
        round(d * units.scale_length * 1000, 3) for d in asset.dimensions
    )
    if dimensions_mm != (20, 20, 20):
        issues.append(f"dimensions_mm={dimensions_mm},expected=(20,20,20)")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print(
    "PASS",
    {
        "system": units.system,
        "scale_length": units.scale_length,
        "dimensions_mm": dimensions_mm,
    },
)
