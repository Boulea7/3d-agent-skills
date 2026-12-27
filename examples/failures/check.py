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


def floating_intersecting(data):
    by_name = {obj["name"]: obj for obj in data["objects"]}
    shell = by_name["shell"]
    speaker = by_name["speaker"]
    knob = by_name["knob"]
    issues = []
    gap = speaker["min"][2] - shell["max"][2]
    if abs(gap) > 0.5:
        issues.append(f"contact_gap={gap:g}{data['units']}")
    if any(
        speaker["max"][i] <= shell["min"][i] or speaker["min"][i] >= shell["max"][i]
        for i in (0, 1)
    ):
        issues.append("no_contact_footprint")
    overlaps = [
        min(knob["max"][axis], shell["max"][axis])
        - max(knob["min"][axis], shell["min"][axis])
        for axis in range(3)
    ]
    if all(overlap > 0 for overlap in overlaps):
        issues.append(
            "intersection=knob/shell (xyz overlap "
            + " x ".join(f"{overlap:g}" for overlap in overlaps)
            + data["units"]
            + ")"
        )
    return issues


def constant_pbr(data):
    nodes = data["nodes"]
    issues = []
    for channel, message in (
        ("base_color", "missing_base_color_map"),
        ("roughness", "constant_roughness"),
        ("metallic", "constant_metallic"),
        ("normal", "missing_normal_map"),
    ):
        node = nodes[channel]
        if node["type"] != "image" or not node.get("path"):
            issues.append(message)
    return issues


def hero_camera_only(data):
    issues = []
    rear = data["views"]["rear"]["visible_parts"]
    for part in data["required"]["rear"]:
        if part not in rear:
            issues.append(f"unseen_side:rear.{part}")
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
    # Python 3.11 applies argparse choices to the empty list for nargs="*".
    parser.add_argument("cases", nargs="*", metavar="CASE", help=", ".join(CHECKS))
    parser.add_argument(
        "--dir", type=Path, default=ROOT, help="directory containing the JSON artifacts"
    )
    args = parser.parse_args(argv)
    selected = args.cases or list(CHECKS)
    unknown = sorted(set(selected) - set(CHECKS))
    if unknown:
        parser.error(f"unknown case: {', '.join(unknown)}")
    cases = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))["cases"]
    files = {case["id"]: case["artifact"] for case in cases}
    failed = 0
    for case in selected:
        try:
            raw = (args.dir / files[case]).read_text(encoding="utf-8")
            issues = CHECKS[case](json.loads(raw))
        except (OSError, ValueError, TypeError, KeyError, IndexError) as error:
            parser.error(f"{case}: {error}")
        status = "FAIL (expected fixture)" if issues else "PASS"
        print(f"{case}: {status}")
        for issue in issues:
            print(f"  - {issue}")
        failed += bool(issues)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
