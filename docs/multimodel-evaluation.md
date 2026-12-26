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
