# 五条真实运行，能说明什么

[BlenderBench 柯基任务](https://blenderbench.realityreprojector.com/tasks/corgi-beach-ball) · [采集表](corgi.csv) · [标准化记录](real-blenderbench-runs.json) · [可点击的运行报告](real-runs-report.md) · [JSON](real-runs-report.json)

每个模型取一个 Direct API、Full、xhigh、r1 的公开运行页。费用、秒数、工具调用和回合数来自站点。截图列只计算页面可见的截图工具调用，详见[逐条核对方法](models.md)。运行日期和预算有差异。

证据等级为 C。我们没有对这五份工程做本地回读，故每条的 `hard_checks` 为 `null`，31 项均未知。站点运行完成、调用截图工具或花费更多时间，都无法单独证明模型修好了几何或材质。

## 离线复现

```sh
python3 tools/import_blenderbench.py --csv docs/research/corgi.csv --output runs.json
python3 tools/report_runs.py --results runs.json --json-out report.json --markdown-out report.md
```

每份 CSV 限一个任务版本。`task_id` 使用网址中的任务名加版本，如 `corgi-beach-ball-v2`。`model_url` 指模型页，`run_url` 指具体运行。兼容旧表头 `mode_url`。导入器只校验本地记录，不查询网站状态。

[跨任务示例](../cross-task-evaluation.md)使用合成记录。[三项公开基准](public-benchmark-observations.md)是汇总指标。两者与单次公开运行分开统计。
