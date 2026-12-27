#!/usr/bin/env python3
"""Create a blank 3D evaluation or validate a complete Boolean result."""

import argparse
import json
from pathlib import Path

CARDS = Path(__file__).resolve().parents[1] / "eval/cards.json"


def parse_json(text):
    # Standard JSON decoding would silently keep only the last measurement.
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key: {key}")
            obj[key] = value
        return obj

    return json.loads(text, object_pairs_hook=unique)


def load(path):
    value = parse_json(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise TypeError(f"{path} must contain an object")
    return value


def checklist(cards):
    if type(cards.get("schema_version")) is not int or not cards.get("cards"):
        raise ValueError("expected an integer schema_version and nonempty cards")
    expected = {}
    for card in cards["cards"]:
        key, checks = card["id"], card["checks"]
        if not isinstance(key, str) or not key.strip() or key in expected:
            raise ValueError(f"invalid or duplicate card: {key}")
        if (
            not isinstance(checks, list)
            or not checks
            or not all(isinstance(c, str) and c.strip() for c in checks)
            or len(set(checks)) != len(checks)
        ):
            raise ValueError(f"{key} needs unique nonempty checks")
        expected[key] = checks
    return expected


def template(cards):
    return {
        "schema_version": cards["schema_version"],
        "run": dict.fromkeys(
            (
                "model_id",
                "client",
                "skill_commit",
                "blender",
                "seed",
                "input_sha256",
                "human_minutes",
                "repeat",
                "cost_usd",
                "duration_seconds",
            )
        ),
        "cards": {
            key: {"checks": dict.fromkeys(checks), "notes": ""}
            for key, checks in checklist(cards).items()
        },
    }


def counts(cards, result, *, partial=False):
    """Treat missing and null as unmeasured only in a partial report."""
    expected = checklist(cards)
    version = result.get("schema_version")
    if type(version) is not int or version != cards["schema_version"]:
        raise ValueError("schema_version mismatch")
    if result.get("hard_checks") is not None:
        raise ValueError("use cards.<id>.checks to record measurements")
    if result.get("record_type") == "public_run_metadata":
        if not partial or result.get("cards") not in (None, {}):
            raise ValueError("public metadata cannot contain measured checks")
        actual = {}
    else:
        actual = result.get("cards")
        if not isinstance(actual, dict) or not actual:
            raise ValueError("cards must be a nonempty object")
    if extra := actual.keys() - expected.keys():
        raise ValueError(f"unknown cards: {sorted(extra)}")
    measured = {}
    for key, checks in expected.items():
        if key not in actual and partial:
            continue
        entry = actual.get(key)
        if not isinstance(entry, dict) or not isinstance(entry.get("checks"), dict):
            raise TypeError(f"missing or malformed {key}.checks")
        values = entry["checks"]
        if extra := values.keys() - set(checks):
            raise ValueError(f"{key} unknown checks: {sorted(extra)}")
        if not partial and (missing := set(checks) - values.keys()):
            raise ValueError(f"{key} missing checks: {sorted(missing)}")
        for check, value in values.items():
            if value is None and partial:
                continue
            if type(value) is not bool:
                raise ValueError(f"{key}.{check} needs a boolean measurement")
            measured[f"{key}.{check}"] = value
    passed = sum(measured.values())
    total = sum(map(len, expected.values()))
    return {
        "passed": passed,
        "failed": len(measured) - passed,
        "unknown": total - len(measured),
        "total": total,
        **({"measurements": measured} if 0 < len(measured) < total else {}),
    }


def evaluate(cards, result):
    try:
        values = counts(cards, result)
    except (ValueError, TypeError, KeyError) as exc:
        return 0, 0, [str(exc)]
    return values["passed"], values["total"], []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", type=Path, default=CARDS)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--result", type=Path)
    mode.add_argument("--template", type=Path)
    args = parser.parse_args()
    try:
        cards = load(args.cards)
        if args.template:
            blank = template(cards)
            with args.template.open("x", encoding="utf-8") as stream:
                json.dump(blank, stream, indent=2)
                stream.write("\n")
            print(f"wrote {args.template}")
            return 0
        value = counts(cards, load(args.result))
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(f"ERROR {exc}")
        return 1
    passed, total = value["passed"], value["total"]
    print(f"hard_checks {passed}/{total} ({passed / total:.1%})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
