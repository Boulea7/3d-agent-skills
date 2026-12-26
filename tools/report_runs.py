#!/usr/bin/env python3
"""Build an auditable Markdown/JSON report from measured or public run records.

A check may be true, false, or null. Null and missing checks remain unknown and
are excluded from the measured pass rate. This keeps public run metadata from
being mistaken for a local Blender verification.
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from compare_models import records_from
from eval_runner import load


def report_records(path: Path) -> Iterable[tuple[int, dict[str, Any], int | None]]:
    """Yield ordinary result rows and normalized public-run wrapper rows."""
    if path.suffix.lower() == ".jsonl":
        for line, item in records_from(path):
            yield line, item, None
        return
    value = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(value, dict) and isinstance(value.get("records"), list):
        inherited = value.get("schema_version")
        if not isinstance(inherited, int):
            inherited = None
        for index, item in enumerate(value["records"], 1):
            if not isinstance(item, dict):
                raise TypeError(f"{path}.records[{index}] must be an object")
            yield index, item, inherited
        return
    for line, item in records_from(path):
        yield line, item, None


def number(run: dict[str, Any], key: str) -> float | None:
    value = run.get(key)
    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"run.{key} must be a number")
    return float(value)


def median(values: list[float | None]) -> float | None:
    present = [v for v in values if v is not None]
    return statistics.median(present) if present else None


def card_counts(cards: dict[str, Any], result: dict[str, Any]) -> dict[str, int]:
    passed = failed = unknown = 0
    actual = result.get("cards")
    if not isinstance(actual, dict):
        actual = {}
    for card in cards.get("cards", []):
        entry = actual.get(card["id"], {})
        values = entry.get("checks", {}) if isinstance(entry, dict) else {}
        if not isinstance(values, dict):
            values = {}
        for check in card["checks"]:
            value = values.get(check)
            if value is True:
                passed += 1
            elif value is False:
                failed += 1
            elif value is None:
                unknown += 1
            else:
                raise TypeError(
                    f"{card['id']}.{check} must be boolean or null when present"
                )
    return {
        "passed": passed,
        "failed": failed,
        "unknown": unknown,
        "total": passed + failed + unknown,
    }


def evidence(record: dict[str, Any], run: dict[str, Any]) -> str:
    value = record.get("provenance")
    if not isinstance(value, dict):
        value = run.get("provenance")
    if not isinstance(value, dict):
        value = {}
    level = record.get("evidence_level", value.get("evidence_level"))
    if level is None:
        level = run.get("evidence_level")
    if level is None:
        return "unknown"
    if not isinstance(level, str) or level not in {"A", "B", "C"}:
        raise ValueError("evidence_level must be A, B, or C")
    return level


def source_url(record: dict[str, Any], run: dict[str, Any]) -> str | None:
    value = record.get("source_url")
    if value is None and isinstance(record.get("task"), dict):
        value = record["task"].get("source_url")
    if value is None:
        value = run.get("source_url")
    if value is None and isinstance(record.get("provenance"), dict):
        value = record["provenance"].get("url")
    if value is None and isinstance(run.get("provenance"), dict):
        value = run["provenance"].get("url")
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError("source_url must be a string")
    return value


def report(cards: dict[str, Any], paths: list[Path]) -> dict[str, Any]:
    schema = cards.get("schema_version")
    if not isinstance(schema, int):
        raise TypeError("cards.schema_version must be an integer")
    groups: dict[str, list[dict[str, Any]]] = {}
    records = []
    for path in paths:
        for line, result, inherited_schema in report_records(path):
            source = f"{path}:{line}"
            row_schema = result.get("schema_version", inherited_schema)
            if row_schema is not None and row_schema != schema:
                raise ValueError(f"{source} schema_version mismatch")
            run = result.get("run")
            if not isinstance(run, dict):
                raise TypeError(f"{source} run must be an object")
            model = run.get("model_id")
            if not isinstance(model, str) or not model.strip():
                raise ValueError(f"{source} run.model_id is required")
            counts = card_counts(cards, result)
            row = {
                "source": source,
                "model_id": model,
                "repeat": run.get("repeat"),
                "evidence_level": evidence(result, run),
                "source_url": source_url(result, run),
                "run_url": run.get("run_url"),
                "mode_url": run.get("mode_url"),
                "run_date": run.get("run_date"),
                "client": run.get("client"),
                "tool_calls": run.get("tool_calls"),
                "turns": run.get("turns"),
                "visible_image_call_labels": run.get("visible_image_call_labels"),
                "cost_usd": number(run, "cost_usd"),
                "duration_seconds": number(run, "duration_seconds"),
                **counts,
            }
            groups.setdefault(model, []).append(row)
            records.append(row)
    if not records:
        raise ValueError("no result records found")
    models = []
    for model, rows in sorted(groups.items()):
        measured = sum(row["passed"] + row["failed"] for row in rows)
        passed = sum(row["passed"] for row in rows)
        models.append(
            {
                "model_id": model,
                "records": len(rows),
                "evidence_levels": sorted({row["evidence_level"] for row in rows}),
                "measured_checks": measured,
                "passed_checks": passed,
                "failed_checks": sum(row["failed"] for row in rows),
                "unknown_checks": sum(row["unknown"] for row in rows),
                "measured_pass_rate": passed / measured if measured else None,
                "cost_usd_median": median([row["cost_usd"] for row in rows]),
                "duration_seconds_median": median(
                    [row["duration_seconds"] for row in rows]
                ),
                "runs": rows,
            }
        )
    return {
        "schema_version": schema,
        "records": len(records),
        "models": models,
        "disclaimer": "Unknown checks are excluded from measured_pass_rate. Public metadata is not a local Blender verification.",
    }


def markdown(value: dict[str, Any]) -> str:
    lines = [
        "# 3D Agent run report",
        "",
        "This report keeps measured checks, unknown checks, and public run metadata separate.",
        "Unknown checks are excluded from the measured pass rate.",
        "",
        "| Model | Runs | Evidence | Measured pass rate | Unknown | Cost median | Time median |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: |",
    ]
    for model in value["models"]:
        rate = model["measured_pass_rate"]
        rate_text = "n/a" if rate is None else f"{rate:.1%}"
        cost = model["cost_usd_median"]
        cost_text = "n/a" if cost is None else f"${cost:.2f}"
        duration = model["duration_seconds_median"]
        duration_text = "n/a" if duration is None else f"{duration:.1f}s"
        lines.append(
            f"| {model['model_id']} | {model['records']} | "
            f"{', '.join(model['evidence_levels'])} | {rate_text} | "
            f"{model['unknown_checks']} | {cost_text} | {duration_text} |"
        )
    lines.extend(["", f"Records: {value['records']}", "", value["disclaimer"], ""])
    sources = []
    for model in value["models"]:
        for row in model["runs"]:
            url = row.get("run_url") or row.get("source_url")
            if url:
                sources.append(f"- {row['model_id']} · {url}")
    if sources:
        lines.extend(["## Sources", "", *sources, ""])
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
