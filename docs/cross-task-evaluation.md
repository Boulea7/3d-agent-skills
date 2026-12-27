# Compare Blender tasks

[Two-task example](research/cross-task-report.md) · [JSON report](research/cross-task-report.json) · [Five public runs on one task](research/real-runs-report.md)

Run this command from the repository root. It uses four **synthetic** records, two models on each task. No model or network access is required.

```sh
python3 tools/cross_task_report.py \
  --results examples/evaluation/multitask-results.jsonl \
  --json-out cross-task.json --markdown-out cross-task.md
```

For your own runs, start from the [desk lamp](../examples/blender-tasks/desk-lamp/) or [camera and lighting](../examples/blender-tasks/camera-lighting/) brief. Record the evidence for each measured check. A minimal partial record looks like this.

```json
{
  "schema_version": 1,
  "record_type": "local_replay_fixture",
  "task": {"id": "desk-lamp-v2"},
  "run": {"model_id": "fixture-alpha", "repeat": 1},
  "cards": {"local_edit": {"checks": {"requested_change": true, "reopen_ok": null}}}
}
```

- Use `local_run` for your own measurements. Keep fixtures and `public_run_metadata` in separate reports. Provide a task ID for each run. A missing ID is shown as `unspecified`.
- `true` and `false` count as measured. Missing or `null` checks are unknown. The example above has one pass and 30 unknowns. Zero measurements produce `n/a`.
- Match the brief, input hash, client, Skill commit, Blender version, budget and measured criteria. The tool checks the supplied IDs and selected settings. It cannot inspect your experiment design.
- When runs measure different checks, the table flags the mismatch. For partial runs the JSON lists each observed result in `measurements`. The JSON rate pools measured checks, so more checks or repeats can give a task greater weight. Compare rates only on matched subsets.

Use `tools/report_runs.py` for a single task or `tools/compare_models.py` for repeated complete checklists. All three accept multiple paths after `--results`.
