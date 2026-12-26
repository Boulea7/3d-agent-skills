"""Check the scene unit contract."""

import argparse
import sys

import bpy

argv = sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else []
parser = argparse.ArgumentParser()
parser.add_argument("--blend", required=True)
args = parser.parse_args(argv)
bpy.ops.wm.open_mainfile(filepath=args.blend)
units = bpy.context.scene.unit_settings
issues = []
if units.system != "METRIC":
    issues.append(f"unit_system={units.system or 'NONE'}")
if abs(units.scale_length - 0.01) > 1e-6:
    issues.append(f"scale_length={units.scale_length:g},expected=0.01")
if issues:
    print("FAIL", "; ".join(issues))
    raise SystemExit(1)
print("PASS", {"system": units.system, "scale_length": units.scale_length})
