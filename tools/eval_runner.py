#!/usr/bin/env python3
"""Offline checker for the small, hard-gate 3D Agent evaluation format."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def load(path: Path) -> dict[str, Any]:
    with path.open(encoding="utf-8") as f:
        value = json.load(f)
    if not isinstance(value, dict):
        raise TypeError(f"{path} must contain a JSON object")
    return value


def template(cards: dict[str, Any]) -> dict[str, Any]:
    return {
        "schema_version": cards.get("schema_version", 1),
        "run": {
            "model_id": "fill-me",
            "client": "fill-me",
            "skill_commit": "fill-me",
            "blender": "fill-me",
            "seed": None,
            "input_sha256": "fill-me",
            "human_minutes": 0,
        },
        "cards": {
            card["id"]: {
                "checks": {check: False for check in card["checks"]},
                "notes": "",
            }
            for card in cards["cards"]
        },
    }


def evaluate(
    cards: dict[str, Any], result: dict[str, Any]
) -> tuple[int, int, list[str]]:
    expected = {card["id"]: set(card["checks"]) for card in cards.get("cards", [])}
    actual = result.get("cards")
    if not isinstance(actual, dict):
        raise TypeError("result.cards must be an object")
    errors: list[str] = []
    passed = total = 0
    unknown = set(actual) - set(expected)
    if unknown:
        errors.append("unknown cards: " + ", ".join(sorted(unknown)))
    for card_id, checks in expected.items():
        entry = actual.get(card_id)
        if not isinstance(entry, dict):
            errors.append(f"missing card: {card_id}")
            total += len(checks)
            continue
        values = entry.get("checks")
        if not isinstance(values, dict):
            errors.append(f"{card_id}.checks must be an object")
            total += len(checks)
            continue
        unknown_checks = set(values) - checks
        missing = checks - set(values)
        if unknown_checks:
            errors.append(
                f"{card_id} unknown checks: {', '.join(sorted(unknown_checks))}"
            )
        if missing:
            errors.append(f"{card_id} missing checks: {', '.join(sorted(missing))}")
        for check in sorted(checks):
            value = values.get(check)
            if not isinstance(value, bool):
                errors.append(f"{card_id}.{check} must be boolean")
                continue
            total += 1
            passed += int(value)
    return passed, total, errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cards", type=Path, default=Path("eval/cards.json"))
    parser.add_argument("--result", type=Path)
    parser.add_argument("--template", type=Path)
    args = parser.parse_args()
    cards = load(args.cards)
    if args.template:
        args.template.write_text(
            json.dumps(template(cards), indent=2) + "\n", encoding="utf-8"
        )
        print(f"wrote {args.template}")
        return 0
    if not args.result:
        parser.error("provide --result or --template")
    result = load(args.result)
    passed, total, errors = evaluate(cards, result)
    print(f"hard_checks {passed}/{total} ({passed / total:.1%})")
    for error in errors:
        print(f"ERROR {error}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
