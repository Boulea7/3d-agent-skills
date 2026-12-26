#!/usr/bin/env python3
"""Aggregate Blender runs by task and model while preserving unknown checks."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from eval_runner import load
from report_runs import (
    card_counts,
    evidence,
    median,
    number,
    report_records,
    source_url,
)


def task_id(result: dict[str, Any], run: dict[str, Any]) -> str:
    value = result.get("task_id")
    if value is None and isinstance(result.get("task"), dict):
        value = result["task"].get("id")
    if value is None:
        value = run.get("task_id")
    if value is None:
        return "unspecified"
    if not isinstance(value, str) or not value.strip():
        raise ValueError("task.id must be a non-empty string")
    return value


def make_row(
    path: Path, line: int, result: dict[str, Any], cards: dict[str, Any]
) -> dict[str, Any]:
    run = result.get("run")
    if not isinstance(run, dict):
        raise TypeError(f"{path}:{line} run must be an object")
    model = run.get("model_id")
    if not isinstance(model, str) or not model.strip():
        raise ValueError(f"{path}:{line} run.model_id is required")
    counts = card_counts(cards, result)
    return {
        "source": f"{path}:{line}",
        "task_id": task_id(result, run),
        "model_id": model,
        "evidence_level": evidence(result, run),
        "source_url": source_url(result, run),
        "run_url": run.get("run_url"),
        "cost_usd": number(run, "cost_usd"),
        "duration_seconds": number(run, "duration_seconds"),
        **counts,
    }


def summarize(model: str, rows: list[dict[str, Any]]) -> dict[str, Any]:
    measured = sum(row["passed"] + row["failed"] for row in rows)
    passed = sum(row["passed"] for row in rows)
    return {
        "model_id": model,
        "records": len(rows),
        "evidence_levels": sorted({row["evidence_level"] for row in rows}),
        "measured_checks": measured,
        "passed_checks": passed,
        "failed_checks": sum(row["failed"] for row in rows),
        "unknown_checks": sum(row["unknown"] for row in rows),
        "measured_pass_rate": passed / measured if measured else None,
        "cost_usd_median": median([row["cost_usd"] for row in rows]),
        "duration_seconds_median": median([row["duration_seconds"] for row in rows]),
        "runs": rows,
    }


def report(cards: dict[str, Any], paths: list[Path]) -> dict[str, Any]:
    schema = cards.get("schema_version")
    if not isinstance(schema, int):
        raise TypeError("cards.schema_version must be an integer")
    grouped: dict[str, dict[str, list[dict[str, Any]]]] = {}
    all_rows: list[dict[str, Any]] = []
    for path in paths:
        for line, result, inherited_schema in report_records(path):
            row_schema = result.get("schema_version", inherited_schema)
            if row_schema is not None and row_schema != schema:
                raise ValueError(f"{path}:{line} schema_version mismatch")
            row = make_row(path, line, result, cards)
            grouped.setdefault(row["task_id"], {}).setdefault(
                row["model_id"], []
            ).append(row)
            all_rows.append(row)
    if not all_rows:
        raise ValueError("no result records found")
    tasks = []
    for task, models in sorted(grouped.items()):
        tasks.append(
            {
                "task_id": task,
                "records": sum(len(rows) for rows in models.values()),
                "models": [
                    summarize(model, rows) for model, rows in sorted(models.items())
                ],
            }
        )
    by_model: dict[str, list[dict[str, Any]]] = {}
    for row in all_rows:
        by_model.setdefault(row["model_id"], []).append(row)
    return {
        "schema_version": schema,
        "records": len(all_rows),
        "tasks": tasks,
        "cross_model": [
            summarize(model, rows) | {"tasks": sorted({row["task_id"] for row in rows})}
            for model, rows in sorted(by_model.items())
        ],
        "disclaimer": "Unknown checks are excluded from measured_pass_rate. Public metadata is not a local Blender verification.",
    }


def markdown(value: dict[str, Any]) -> str:
    lines = [
        "# Cross-task Blender run report",
        "",
        "Unknown checks remain explicit and are excluded from measured pass rates.",
        "",
    ]
    for task in value["tasks"]:
        lines += [
            f"## Task `{task['task_id']}`",
            "",
            "| Model | Runs | Evidence | Pass rate | Unknown | Cost median | Time median |",
            "| --- | ---: | --- | ---: | ---: | ---: | ---: |",
        ]
        for model in task["models"]:
            rate = (
                "n/a"
                if model["measured_pass_rate"] is None
                else f"{model['measured_pass_rate']:.1%}"
            )
            cost = (
                "n/a"
                if model["cost_usd_median"] is None
                else f"${model['cost_usd_median']:.2f}"
            )
            duration = (
                "n/a"
                if model["duration_seconds_median"] is None
                else f"{model['duration_seconds_median']:.1f}s"
            )
            lines.append(
                f"| {model['model_id']} | {model['records']} | {', '.join(model['evidence_levels'])} | {rate} | {model['unknown_checks']} | {cost} | {duration} |"
            )
        lines.append("")
    lines += [
        "## Cross-model totals",
        "",
        "| Model | Tasks | Runs | Pass rate | Unknown |",
        "| --- | ---: | ---: | ---: | ---: |",
    ]
    for model in value["cross_model"]:
        rate = (
            "n/a"
            if model["measured_pass_rate"] is None
            else f"{model['measured_pass_rate']:.1%}"
        )
        lines.append(
            f"| {model['model_id']} | {len(model['tasks'])} | {model['records']} | {rate} | {model['unknown_checks']} |"
        )
    lines += ["", value["disclaimer"], ""]
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cards", type=Path, default=Path("eval/cards.json"))
    parser.add_argument("--results", type=Path, nargs="+", required=True)
    parser.add_argument("--json-out", type=Path)
    parser.add_argument("--markdown-out", type=Path)
    args = parser.parse_args()
    value = report(load(args.cards), args.results)
    output = json.dumps(value, indent=2, ensure_ascii=False) + "\n"
    if args.json_out:
        args.json_out.write_text(output, encoding="utf-8")
    if args.markdown_out:
        args.markdown_out.write_text(markdown(value), encoding="utf-8")
    print(markdown(value), end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
