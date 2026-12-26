# Cross-task Blender evaluation

`tools/cross_task_report.py` groups the same result records by `task.id` and `run.model_id`. It keeps Boolean hard checks, unknown checks, evidence levels, cost, duration, and source links in separate fields.

The committed [real-run report](research/cross-task-report.md) is generated from the five public Corgi v2 metadata records.

## Run a report

```sh
python3 tools/cross_task_report.py \
  --cards eval/cards.json \
  --results docs/research/real-blenderbench-runs.json \
  --json-out /tmp/cross-task.json \
  --markdown-out /tmp/cross-task.md
```

Multiple result files can be passed together. A record without a task identifier is grouped under `unspecified`, which makes missing task metadata visible. A public run with `hard_checks: null` remains unknown across all 31 cards and receives no measured pass rate.

For local task replays, include a task object in each result

```json
{
  "schema_version": 1,
  "task": {"id": "desk-lamp-v1"},
  "run": {"model_id": "local-replay", "cost_usd": 0, "duration_seconds": 12},
  "cards": {"local_edit": {"checks": {"requested_change": true}}}
}
```

The report is a comparison aid. It does not normalize different task briefs, Blender versions, clients, prompts, or budgets into a single leaderboard. See [`examples/blender-tasks`](../examples/blender-tasks) for executable task packages and [`docs/research/real-runs.md`](research/real-runs.md) for the public evidence boundary.

## Offline two-task fixture

`examples/evaluation/multitask-results.jsonl` is an offline format fixture. It assigns the existing synthetic Boolean records to `desk-lamp-v1` and `camera-lighting-v1` so the grouping behavior can be tested without claiming a model ran either task.

```sh
python3 tools/cross_task_report.py \
  --results examples/evaluation/multitask-results.jsonl
```
