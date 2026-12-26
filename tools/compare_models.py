#!/usr/bin/env python3
"""Compare repeated, schema-locked 3D Agent result files offline."""

from __future__ import annotations

import argparse
import json
import statistics
from collections.abc import Iterable
from pathlib import Path
from typing import Any

from eval_runner import evaluate, load


def records_from(path: Path) -> Iterable[tuple[int, dict[str, Any]]]:
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".jsonl":
        for line_no, line in enumerate(text.splitlines(), 1):
            if not line.strip():
                continue
            value = json.loads(line)
            if not isinstance(value, dict):
                raise TypeError(f"{path}:{line_no} must be a JSON object")
            yield line_no, value
        return
    value = json.loads(text)
    if isinstance(value, dict):
        yield 1, value
    elif isinstance(value, list):
        for index, item in enumerate(value, 1):
            if not isinstance(item, dict):
                raise TypeError(f"{path}[{index}] must be a JSON object")
            yield index, item
    else:
        raise TypeError(f"{path} must contain an object or an array")


def number(run: dict[str, Any], key: str) -> float | None:
    value = run.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"run.{key} must be a number")
    return float(value)


def median(values: list[float | None]) -> float | None:
    present = [value for value in values if value is not None]
    return statistics.median(present) if present else None


def compare(cards: dict[str, Any], paths: list[Path]) -> dict[str, Any]:
    schema = cards.get("schema_version")
    if not isinstance(schema, int):
        raise TypeError("cards.schema_version must be an integer")
    grouped: dict[str, list[dict[str, Any]]] = {}
    sources: list[dict[str, Any]] = []
    for path in paths:
        for line_no, result in records_from(path):
            if result.get("schema_version") != schema:
                raise ValueError(
                    f"{path}:{line_no} schema_version {result.get('schema_version')!r} "
                    f"does not match cards {schema}"
                )
            run = result.get("run")
            if not isinstance(run, dict):
                raise TypeError(f"{path}:{line_no} run must be an object")
            model = run.get("model_id")
            if not isinstance(model, str) or not model.strip():
                raise ValueError(f"{path}:{line_no} run.model_id is required")
            passed, total, errors = evaluate(cards, result)
            if errors:
                raise ValueError(
                    f"{path}:{line_no} invalid result: " + "; ".join(errors)
                )
            cost = number(run, "cost_usd")
            duration = number(run, "duration_seconds")
            row = {
                "source": f"{path}:{line_no}",
                "model_id": model,
                "repeat": run.get("repeat", len(grouped.get(model, [])) + 1),
                "passed": passed,
                "total": total,
                "score": passed / total if total else 0.0,
                "cost_usd": cost,
                "duration_seconds": duration,
            }
            grouped.setdefault(model, []).append(row)
            sources.append({"path": str(path), "line": line_no})
    if not grouped:
        raise ValueError("no result records found")
    models = []
    for model, rows in sorted(grouped.items()):
        models.append(
            {
                "model_id": model,
                "records": len(rows),
                "repeats": [row["repeat"] for row in rows],
                "hard_check_median": statistics.median(row["score"] for row in rows),
                "hard_check_min": min(row["score"] for row in rows),
                "hard_check_max": max(row["score"] for row in rows),
                "cost_usd_median": median([row["cost_usd"] for row in rows]),
                "duration_seconds_median": median(
                    [row["duration_seconds"] for row in rows]
                ),
                "runs": rows,
            }
        )
    return {"schema_version": schema, "records": len(sources), "models": models}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", type=Path, default=Path("eval/cards.json"))
    parser.add_argument("--results", type=Path, nargs="+", required=True)
    parser.add_argument("--json-out", type=Path)
    args = parser.parse_args()
    report = compare(load(args.cards), args.results)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.json_out:
        args.json_out.write_text(output, encoding="utf-8")
    print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
