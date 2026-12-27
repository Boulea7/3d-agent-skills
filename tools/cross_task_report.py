#!/usr/bin/env python3
"""Show measured coverage per task with separate cross-model totals."""

if __package__:
    from . import report_runs as runs
else:
    import report_runs as runs

load = runs.load


def report(cards, paths):
    """Report one row per task and model. Keep incomplete results visible."""
    rows = runs.read_rows(cards, paths)
    tasks = [
        {
            "task_id": name,
            "records": len(items),
            "models": [
                runs.summarize(group) for _, group in runs.groups(items, "model_id")
            ],
        }
        for name, items in runs.groups(rows, "task_id")
    ]
    kind = rows[0]["record_type"]
    return {
        "schema_version": cards["schema_version"],
        "records": len(rows),
        "record_type": kind,
        "tasks": tasks,
        "cross_model": [
            runs.summarize(group, totals=True)
            for _, group in runs.groups(rows, "model_id")
        ],
        "disclaimer": runs.NOTES[kind],
    }


def markdown(value):
    lines = [
        "# Blender runs by task",
        "",
        value["disclaimer"],
        "",
        "Rates exclude unknown checks. Compare only matching criteria.",
        "",
    ]
    for task in value["tasks"]:
        lines += [f"## {runs.label(task['task_id'])}", "", *runs.table(task["models"])]
    if len(value["tasks"]) > 1:
        lines += [
            "## Coverage",
            "",
            "| Model | Tasks | Runs | Measured | Unknown |",
            "| --- | ---: | ---: | ---: | ---: |",
        ]
        for m in value["cross_model"]:
            lines.append(
                f"| {runs.label(m['model_id'])} | {len(m['tasks'])} | {m['records']} | {m['measured_checks']} | {m['unknown_checks']} |"
            )
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit(runs.cli(report, markdown))
