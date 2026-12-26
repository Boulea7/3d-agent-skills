# 多模型对比评测

`tools/compare_models.py` 只比较同一 `schema_version`、同一任务卡和同一硬检查定义下的结果。它不会调用模型，也不会补全缺失成绩。

## 运行

```sh
python3 tools/compare_models.py \
  --cards eval/cards.json \
  --results examples/evaluation/multimodel-results.jsonl \
  --json-out /tmp/model-report.json
```

输入可以是 JSONL、单个 JSON 对象或 JSON 数组。每条记录必须有 `schema_version`、`run.model_id` 和完整 `cards`。`run` 可以附带 `repeat`、`cost_usd` 和 `duration_seconds`。同一模型建议至少三次，报告会计算硬检查分数、最小值、最大值、费用中位数和耗时中位数。

示例文件里的 `fixture-alpha` 与 `fixture-beta` 是合成格式夹具，不是模型成绩。真实报告必须保留模型精确 ID、客户端、Skill commit、输入哈希、预算和失败证据。不同题集、预算、客户端或 schema 的结果应分开运行，不能合并成总榜。

执行器遇到 schema 不一致、缺卡、未知检查或非布尔值会退出 1。硬检查通过率不能替代视觉、拓扑、制造或目标工具回读验收。

## 真实公开运行导入

公开运行页可以导入为元数据报告，但不能代替本地工程硬检查。

```sh
python3 tools/import_blenderbench.py --csv docs/research/corgi.csv --output docs/research/real-blenderbench-runs.json
python3 tools/report_runs.py --results docs/research/real-blenderbench-runs.json --json-out /tmp/real-runs-report.json --markdown-out /tmp/real-runs-report.md
```

五条 Corgi v2 记录保留费用、时长、工具调用、运行链接和证据等级 `C`。没有可重开的工程，所以 31 项硬检查均为 unknown，报告显示 `n/a`，不会伪造模型得分。详见 [真实公开运行与证据边界](research/real-runs.md)。
