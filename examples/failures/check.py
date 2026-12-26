"""Run deterministic checks against intentionally flawed Agent artifacts.

Usage: python3 check.py [case-id ...]
The command exits 1 when a selected failure is detected. This makes the
fixture useful for testing an Agent's self-review loop.
"""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA_ROOT = ROOT


def load(name):
    return json.loads((DATA_ROOT / name).read_text())


def floating_intersecting():
    data = load("radio_front.json")
    by_name = {obj["name"]: obj for obj in data["objects"]}
    shell = by_name["shell"]
    speaker = by_name["speaker"]
    knob = by_name["knob"]
    issues = []
    gap = speaker["min"][2] - shell["max"][2]
    if gap > 0.5:
        issues.append(f"contact_gap={gap:g}{data['units']}")
    overlaps = [
        min(knob["max"][axis], shell["max"][axis])
        - max(knob["min"][axis], shell["min"][axis])
        for axis in range(3)
    ]
    if all(overlap > 0 for overlap in overlaps):
        axes = "xyz"
        issues.append(
            f"intersection=knob/shell ({axes} overlap "
            + " x ".join(f"{overlap:g}" for overlap in overlaps)
            + data["units"]
            + ")"
        )
    return issues


def constant_pbr():
    data = load("enamel_material.json")
    nodes = data["nodes"]
    issues = []
    if nodes["roughness"]["type"] != "image":
        issues.append("constant_roughness")
    if nodes["metallic"]["type"] != "image":
        issues.append("constant_metallic")
    if nodes["normal"]["type"] != "image":
        issues.append("missing_normal_map")
    return issues


def hero_camera_only():
    data = load("camera_views.json")
    issues = []
    rear = data["views"]["rear"]["visible_parts"]
    if "cable" not in rear:
        issues.append("unseen_side:rear.cable")
    clearance = data["views"]["bottom"]["ground_clearance"]
    if clearance < data["required"]["bottom_min_clearance"]:
        issues.append(f"clearance={clearance:g}{data['units']}")
    return issues


CHECKS = {
    "floating-intersecting": floating_intersecting,
    "constant-pbr": constant_pbr,
    "hero-camera-only": hero_camera_only,
}


def main(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases", nargs="*", choices=sorted(CHECKS))
    parser.add_argument(
        "--dir", type=Path, default=ROOT, help="directory containing the JSON artifacts"
    )
    args = parser.parse_args(argv)
    global DATA_ROOT
    DATA_ROOT = args.dir.resolve()
    selected = args.cases or list(CHECKS)
    unknown = sorted(set(selected) - set(CHECKS))
    if unknown:
        raise SystemExit(f"unknown case: {', '.join(unknown)}")
    failed = 0
    for case in selected:
        issues = CHECKS[case]()
        status = "FAIL (expected fixture)" if issues else "PASS"
        print(f"{case}: {status}")
        for issue in issues:
            print(f"  - {issue}")
        failed += bool(issues)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
