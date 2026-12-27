#!/usr/bin/env python3
"""Compare repeats of one task with complete Boolean results."""

import statistics

if __package__:
    from . import report_runs as runs
else:
    import report_runs as runs

load = runs.load


def compare(cards, paths):
    """Summarize full, matched checklists across repeated runs."""
    value = runs.report(cards, paths, strict=True)
    for model in value["models"]:
        records = model["runs"]
        for run in records:
            run["score"] = run["passed"] / run["total"]
        scores = [r["score"] for r in records]
        model.update(
            repeats=[r["repeat"] for r in records],
            hard_check_median=statistics.median(scores),
            hard_check_min=min(scores),
            hard_check_max=max(scores),
        )
    return value


if __name__ == "__main__":
    raise SystemExit(runs.cli(compare))
