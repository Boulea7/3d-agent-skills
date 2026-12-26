# 真实公开运行记录

仓库已把公开的 BlenderBench Corgi v2 记录导入为机器可读 JSON。

最新生成的 [Markdown 报告](real-runs-report.md) 和 [JSON 报告](real-runs-report.json) 保留相同的五条记录。

```sh
python3 tools/import_blenderbench.py \
  --csv docs/research/corgi.csv \
  --output docs/research/real-blenderbench-runs.json
```

导入包含五条真实公开运行记录。每条保留模型名、日期、费用、时长、工具调用、回合数、截图条目、模式页和运行页链接。`provenance.evidence_level` 为 `C`，表示公开网页观测和作者或站点记录。`hard_checks` 固定为 `null`，因为这些运行记录没有提供可重开的工程或独立几何检查。

这份数据可以用于比较运行过程和复核来源。它不能产生 Blender 几何、拓扑、材质通道或导出通过率。若要进入硬检查报告，必须另存目标模型的工程、统一 Blender 版本、运行本仓库的检查器，并把机器可读结果作为新的输入提交。

同一仓库还收录了 [AA-3D、BlenderArena 和 BlenderWorld 的公开基准观察](public-benchmark-observations.md)。这些是论文或基准页报告值，不是 BlenderBench 运行，也不并入硬检查分数。

## 与硬检查报告分开

`tools/compare_models.py` 适用于 `eval/cards.json` 的布尔检查结果。`real-blenderbench-runs.json` 适用于真实公开运行元数据。两者不能直接拼成一个分数。推荐保留以下字段

- `source_url` 和 `run_url`
- 精确模型 ID、客户端、Skill commit 和输入哈希
- 预算、时长、工具调用和重复编号
- `hard_checks` 的实际结果，或明确的 `null`
- 未测项目和证据等级

## 生成审计报告

`tools/report_runs.py` 可以把真实公开运行和本地硬检查放进同一个报告结构，同时保留未知项。真实公开记录没有可重开的工程时，硬检查会显示为 unknown，测量通过率为 `n/a`。

```sh
python3 tools/report_runs.py \
  --cards eval/cards.json \
  --results docs/research/real-blenderbench-runs.json \
  --json-out /tmp/real-runs.json \
  --markdown-out /tmp/real-runs.md
```

同一个执行器也接受 `cards.checks` 为布尔值的本地结果。`true` 与 `false` 只代表已经提供的机器可读检查，缺失或 `null` 不会被当成通过。
