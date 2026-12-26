#!/usr/bin/env python3
"""Normalize public BlenderBench run metadata without inventing hard checks."""

from __future__ import annotations

import argparse
import csv
import json
import statistics
from pathlib import Path
from typing import Any

REQUIRED = {
    "model",
    "run_date",
    "cost_usd",
    "duration_s",
    "tool_calls",
    "turns",
    "visible_image_call_labels",
    "mode_url",
    "run_url",
}


def number(value: str, field: str) -> float:
    try:
        result = float(value)
    except ValueError as exc:
        raise ValueError(f"{field} must be numeric: {value!r}") from exc
    if result < 0:
        raise ValueError(f"{field} must be non-negative")
    return result


def integer(value: str, field: str) -> int:
    result = number(value, field)
    if not result.is_integer():
        raise ValueError(f"{field} must be an integer")
    return int(result)


def normalize(path: Path) -> dict[str, Any]:
    with path.open(newline="", encoding="utf-8") as stream:
        reader = csv.DictReader(stream)
        headers = set(reader.fieldnames or ())
        missing = REQUIRED - headers
        if missing:
            raise ValueError(f"missing CSV columns: {', '.join(sorted(missing))}")
        rows = list(reader)
    if not rows:
        raise ValueError("CSV has no run records")
    records = []
    for index, row in enumerate(rows, 2):
        if any(not row.get(field, "").strip() for field in REQUIRED):
            raise ValueError(f"row {index} has an empty required field")
        record = {
            "record_type": "public_run_metadata",
            "task": {
                "id": "corgi-beach-ball-v2",
                "title": "Corgi vs. beach ball v2",
                "source_url": "https://blenderbench.realityreprojector.com/tasks/corgi-beach-ball",
            },
            "run": {
                "model_id": row["model"],
                "run_date": row["run_date"],
                "cost_usd": number(row["cost_usd"], "cost_usd"),
                "duration_seconds": number(row["duration_s"], "duration_s"),
                "tool_calls": integer(row["tool_calls"], "tool_calls"),
                "turns": integer(row["turns"], "turns"),
                "visible_image_call_labels": integer(
                    row["visible_image_call_labels"], "visible_image_call_labels"
                ),
                "mode_url": row["mode_url"],
                "run_url": row["run_url"],
            },
            "provenance": {
                "source_csv": str(path),
                "source_kind": "public_site_observation",
                "site_status": "ok",
                "evidence_level": "C",
            },
            "hard_checks": None,
            "unmeasured": [
                "editable_geometry",
                "topology",
                "material_channel_links",
                "clean_reopen",
                "unseen_view",
                "manufacturing_or_animation_gates",
            ],
        }
        records.append(record)
    by_model = {}
    for record in records:
        model = record["run"]["model_id"]
        by_model.setdefault(model, []).append(record["run"])
    summary = []
    for model, runs in sorted(by_model.items()):
        summary.append(
            {
                "model_id": model,
                "records": len(runs),
                "cost_usd_median": statistics.median(r["cost_usd"] for r in runs),
                "duration_seconds_median": statistics.median(
                    r["duration_seconds"] for r in runs
                ),
                "tool_calls_median": statistics.median(r["tool_calls"] for r in runs),
                "turns_median": statistics.median(r["turns"] for r in runs),
            }
        )
    return {
        "schema_version": 1,
        "title": "Observed BlenderBench run metadata",
        "task": records[0]["task"],
        "comparison_warning": "Metadata is real public run evidence. hard_checks is null because this import did not inspect editable artifacts.",
        "records": records,
        "summary": summary,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=Path("docs/research/corgi.csv"))
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = normalize(args.csv)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"wrote {args.output} records={len(result['records'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
