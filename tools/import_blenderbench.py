#!/usr/bin/env python3
"""Normalize a BlenderBench task CSV offline. No asset scores are inferred."""

import argparse
import csv
import json
import math
import re
import statistics
from datetime import date
from pathlib import Path

BASE = "https://blenderbench.realityreprojector.com"
DEFAULT = Path(__file__).resolve().parents[1] / "docs/research/corgi.csv"
FIELDS = (
    "model",
    "run_date",
    "cost_usd",
    "duration_s",
    "tool_calls",
    "turns",
    "visible_image_call_labels",
    "model_url",
    "run_url",
)


def normalize(path):
    records, seen = [], set()
    with path.open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        # The original Corgi CSV called model_url "mode_url".
        headers = [
            "model_url" if h == "mode_url" else h for h in reader.fieldnames or ()
        ]
        if len(set(headers)) != len(headers) or set(FIELDS) - set(headers):
            raise ValueError(f"expected unique columns including {', '.join(FIELDS)}")
        reader.fieldnames = headers
        for index, row in enumerate(reader, 2):
            if (
                None in row
                or None in row.values()
                or any(not (row.get(k) or "").strip() for k in FIELDS)
            ):
                raise ValueError(f"row {index} has missing or extra fields")
            row = {k: v.strip() for k, v in row.items()}
            link = row["run_url"]
            if (
                not link.startswith(BASE + "/runs/")
                or not row["model_url"].startswith(BASE + "/models/")
                or not all(
                    re.fullmatch(r"[\w.-]+", row[k].split("/", 4)[-1])
                    for k in ("run_url", "model_url")
                )
                or link in seen
            ):
                raise ValueError(f"row {index} has duplicate or invalid links")
            seen.add(link)
            slug, sep, run_id = link.removeprefix(BASE + "/runs/").partition("__")
            task_id = row.get("task_id") or (
                "corgi-beach-ball-v2" if slug == "corgi-beach-ball" else ""
            )
            if (
                not sep
                or not run_id
                or not re.fullmatch(r"[a-z0-9-]+", slug)
                or not re.fullmatch(slug + r"-v[0-9]+", task_id)
            ):
                raise ValueError(f"row {index} needs a matching task_id ending in -vN")
            run = {
                "model_id": row["model"],
                "run_date": date.fromisoformat(row["run_date"]).isoformat(),
                "model_url": row["model_url"],
                "run_url": link,
                "cost_usd": float(row["cost_usd"]),
                "duration_seconds": float(row["duration_s"]),
                **{
                    k: int(row[k])
                    for k in ("tool_calls", "turns", "visible_image_call_labels")
                },
            }
            if any(
                isinstance(v, (int, float)) and (v < 0 or not math.isfinite(v))
                for v in run.values()
            ):
                raise ValueError(f"row {index} needs finite nonnegative measurements")
            task = {"id": task_id, "source_url": f"{BASE}/tasks/{slug}"}
            if records and records[0]["task"] != task:
                raise ValueError("use one CSV per task version")
            records.append(
                {
                    "record_type": "public_run_metadata",
                    "task": task,
                    "run": run,
                    "provenance": {
                        "source_csv": path.name,
                        "source_kind": "public_site_observation",
                        "evidence_level": "C",
                    },
                    "hard_checks": None,
                }
            )
    if not records:
        raise ValueError("CSV has no run records")
    by_model = {}
    for record in records:
        run = record["run"]
        by_model.setdefault(run["model_id"], []).append(run)
    summary = [
        {
            "model_id": model,
            "records": len(runs),
            **{
                f"{key}_median": statistics.median(run[key] for run in runs)
                for key in ("cost_usd", "duration_seconds", "tool_calls", "turns")
            },
        }
        for model, runs in sorted(by_model.items())
    ]
    return {
        "schema_version": 1,
        "task": records[0]["task"],
        "comparison_warning": "Public observations only. No editable asset checks were performed.",
        "records": records,
        "summary": summary,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, default=DEFAULT)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        if args.csv.resolve() == args.output.resolve():
            raise ValueError("choose an output separate from the input CSV")
        result = normalize(args.csv)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
    except (OSError, ValueError, csv.Error) as exc:
        parser.error(str(exc))
    print(f"wrote {args.output} records={len(result['records'])}")


if __name__ == "__main__":
    main()
