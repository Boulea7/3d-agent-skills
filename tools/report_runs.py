#!/usr/bin/env python3
"""Report one task. Only true and false count as measurements."""

import argparse
import json
import math
import statistics
import sys
from itertools import groupby
from operator import itemgetter
from pathlib import Path
from urllib.parse import urlsplit

if __package__:
    from .eval_runner import CARDS, counts, load, parse_json
else:
    from eval_runner import CARDS, counts, load, parse_json

SETTINGS = ("client", "skill_commit", "blender", "input_sha256")
METADATA = ("run_date", *SETTINGS)
NOTES = {
    "public_run_metadata": "Public metadata only. The editable files were not tested. Cost and time describe these runs, not asset quality.",
    "local_replay_fixture": "Synthetic examples for testing the report format. No model was run.",
    "local_run": "Local results supplied by the evaluator. Check the underlying artifacts before comparing models.",
}


def records_from(path):
    text = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".jsonl":
        for i, line in enumerate(text.splitlines(), 1):
            if line.strip():
                try:
                    yield i, parse_json(line)
                except ValueError as exc:
                    raise ValueError(f"{path}:{i} invalid JSON: {exc}") from exc
        return
    data = parse_json(text)
    if isinstance(data, dict) and "records" in data:
        if type(data.get("schema_version")) is not int or not isinstance(
            data["records"], list
        ):
            raise ValueError(f"{path} needs schema_version and a records array")
        for i, item in enumerate(data["records"], 1):
            if (
                not isinstance(item, dict)
                or item.get("schema_version", data["schema_version"])
                != data["schema_version"]
            ):
                raise ValueError(
                    f"{path}:{i} invalid record or conflicting schema_version"
                )
            yield i, {"schema_version": data["schema_version"], **item}
    else:
        yield from enumerate(data if isinstance(data, list) else [data], 1)


def number(value, name, *, integer=False):
    if value is None:
        return None
    if (
        type(value) not in (float, int)
        or (isinstance(value, float) and not math.isfinite(value))
        or value < 0
        or (integer and type(value) is not int)
    ):
        raise ValueError(f"invalid {name}: {value!r}")
    return value


def url(value):
    if value is None:
        return None
    if not isinstance(value, str) or any(c.isspace() or c in "<>|" for c in value):
        raise ValueError("invalid source link")
    parsed = urlsplit(value)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ValueError("expected an HTTP(S) source link")
    return value


def make_row(cards, record, source, *, strict):
    if not isinstance(record, dict) or not isinstance(record.get("run"), dict):
        raise TypeError("expected a run object")
    run = record["run"]
    task = record.get("task", {})
    provenance = record.get("provenance", run.get("provenance", {}))
    if not isinstance(task, dict) or not isinstance(provenance, dict):
        raise TypeError("task and provenance must be objects")
    kind = record.get("record_type", "local_run")
    if kind not in NOTES:
        raise ValueError("unknown record_type")
    model = run.get("model_id")
    ids = [
        d[k] for d, k in ((record, "task_id"), (task, "id"), (run, "task_id")) if k in d
    ]
    if (
        not all(isinstance(i, str) and i.strip() not in ("", "fill-me") for i in ids)
        or len({i.strip() for i in ids}) > 1
    ):
        raise ValueError("invalid or conflicting task identifiers")
    task_id = ids[0] if ids else "unspecified"
    if not isinstance(model, str) or model.strip() in ("", "fill-me"):
        raise ValueError("model_id is required")
    for key in METADATA:
        if run.get(key) is not None and not isinstance(run[key], str):
            raise ValueError(f"{key} must be text")
    level = record.get(
        "evidence_level", provenance.get("evidence_level", run.get("evidence_level"))
    )
    if level not in (None, "A", "B", "C"):
        raise ValueError("evidence_level must be A, B or C")
    source_url = (
        record.get("source_url")
        or task.get("source_url")
        or run.get("source_url")
        or provenance.get("url")
    )
    return {
        "source": source,
        "record_type": kind,
        "task_id": task_id.strip(),
        "model_id": model.strip(),
        "evidence_level": level or "unknown",
        "source_url": url(source_url),
        "run_url": url(run.get("run_url")),
        "model_url": url(run.get("model_url", run.get("mode_url"))),
        **{k: run[k] for k in METADATA if k in run},
        **{
            k: number(run.get(k), k, integer=True)
            for k in ("repeat", "tool_calls", "turns", "visible_image_call_labels")
        },
        **{k: number(run.get(k), k) for k in ("cost_usd", "duration_seconds")},
        **counts(cards, record, partial=not strict),
    }


def read_rows(cards, paths, *, strict=False):
    rows, seen, settings = [], set(), {}
    root = CARDS.parents[1]
    for path in paths:
        resolved = path.resolve()
        display = resolved.relative_to(root) if resolved.is_relative_to(root) else path
        for line, record in records_from(path):
            source = f"{display.as_posix()}:{line}"
            try:
                row = make_row(cards, record, source, strict=strict)
                if rows and row["record_type"] != rows[0]["record_type"]:
                    raise ValueError(
                        "keep fixtures, public metadata and local runs separate"
                    )
                for key in SETTINGS:
                    if settings.setdefault(
                        (row["task_id"], key), row.get(key)
                    ) != row.get(key):
                        raise ValueError(f"different {key} for the same task")
                keys = {(resolved, line)}
                if row["run_url"]:
                    keys.add(row["run_url"])
                if row["repeat"] is not None:
                    keys.add((row["task_id"], row["model_id"], row["repeat"]))
                if seen & keys:
                    raise ValueError("duplicate run")
                seen.update(keys)
                rows.append(row)
            except (TypeError, ValueError, KeyError) as exc:
                raise ValueError(f"{source} {exc}") from exc
    if not rows:
        raise ValueError("no result records found")
    return rows


def groups(rows, key):
    field = itemgetter(key)
    for name, group in groupby(sorted(rows, key=field), field):
        yield name, list(group)


def summarize(rows, *, totals=False):
    def median(field):
        values = [row[field] for row in rows if row[field] is not None]
        return statistics.median(values) if values else None

    passed = sum(r["passed"] for r in rows)
    failed = sum(r["failed"] for r in rows)
    measured = passed + failed
    return {
        "model_id": rows[0]["model_id"],
        "records": len(rows),
        "evidence_levels": sorted({r["evidence_level"] for r in rows}),
        "measured_checks": measured,
        "passed_checks": passed,
        "failed_checks": failed,
        "unknown_checks": sum(r["unknown"] for r in rows),
        "measured_pass_rate": passed / measured if measured else None,
        "cost_usd_median": median("cost_usd"),
        "duration_seconds_median": median("duration_seconds"),
        **(
            {"tasks": sorted({r["task_id"] for r in rows})}
            if totals
            else {"runs": rows}
        ),
    }


def report(cards, paths, *, strict=False):
    """Report hard checks and unknowns for a single task."""
    rows = read_rows(cards, paths, strict=strict)
    if len({r["task_id"] for r in rows}) != 1:
        raise ValueError("use cross_task_report.py for multiple tasks")
    return {
        "schema_version": cards["schema_version"],
        "records": len(rows),
        "record_type": rows[0]["record_type"],
        "task_id": rows[0]["task_id"],
        "models": [summarize(group) for _, group in groups(rows, "model_id")],
        "disclaimer": NOTES[rows[0]["record_type"]],
    }


def label(text):
    return " ".join(text.split()).replace("|", r"\|").replace("<", "&lt;")


def table(models):
    coverage = {
        (r["unknown"], frozenset(r.get("measurements", {})))
        for model in models
        for r in model["runs"]
    }
    lines = []
    if len(coverage) > 1:
        lines += [
            "**Different checks were measured.** Compare only shared checks. See `measurements` in the JSON for partial runs.",
            "",
        ]
    lines += [
        "| Model | Runs | Evidence | Passed / measured | Rate | Unknown | Median USD | Median s | Sources |",
        "| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for m in models:
        links = []
        for i, row in enumerate(m["runs"], 1):
            link = row["run_url"] or row["source_url"]
            if link:
                links.append(f"[{label(row.get('run_date') or str(i))}](<{link}>)")
        rate, cost, duration = (
            m["measured_pass_rate"],
            m["cost_usd_median"],
            m["duration_seconds_median"],
        )
        cells = [
            label(m["model_id"]),
            m["records"],
            ", ".join(m["evidence_levels"]),
            f"{m['passed_checks']} / {m['measured_checks']}"
            if m["measured_checks"]
            else "—",
            f"{rate:.1%}" if rate is not None else "n/a",
            m["unknown_checks"],
            f"{cost:.2f}" if cost is not None else "—",
            f"{duration:g}" if duration is not None else "—",
            " ".join(links) or "—",
        ]
        lines.append("| " + " | ".join(map(str, cells)) + " |")
    return lines + [""]


def markdown(value):
    return "\n".join(
        [
            f"# Run report · {label(value['task_id'])}",
            "",
            value["disclaimer"],
            "",
            "Rates exclude unknown checks. Compare only matching criteria.",
            "",
            *table(value["models"]),
        ]
    )


def cli(build, render=None):
    parser = argparse.ArgumentParser(description=build.__doc__)
    parser.add_argument("--cards", type=Path, default=CARDS)
    parser.add_argument("--results", type=Path, nargs="+", required=True)
    parser.add_argument("--json-out", type=Path)
    if render:
        parser.add_argument("--markdown-out", type=Path)
    args = parser.parse_args()
    try:
        targets = [
            p.resolve()
            for p in (args.json_out, getattr(args, "markdown_out", None))
            if p
        ]
        if len(set(targets)) != len(targets) or any(
            p.resolve() in targets for p in [args.cards, *args.results]
        ):
            raise ValueError("use distinct input and output files")
        value = build(load(args.cards), args.results)
        output = json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        display = render(value) if render else output
        if args.json_out:
            args.json_out.write_text(output, encoding="utf-8")
        if render and args.markdown_out:
            args.markdown_out.write_text(display, encoding="utf-8")
        print(display, end="")
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(cli(report, markdown))
