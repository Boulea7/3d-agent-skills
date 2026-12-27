# 同一道题，怎样比较多个模型

先选 [桌灯局部修改](../examples/blender-tasks/desk-lamp/) 或 [相机与灯光](../examples/blender-tasks/camera-lighting/)。这两道题的基线已经更新，任务 ID 分别为 `desk-lamp-v2` 和 `camera-lighting-v2`。旧基线与新结果分开统计。

1. 按任务页生成一次 `baseline.blend` 和同名 GLB。保留哈希，使用 `--expect baseline` 核对初始工程。每个模型只拿到相同的输入副本和任务书，不提供 `--fixed` 参考实现。
2. 固定[评测条件](evaluation.md)，建议每个模型至少独立运行三次。失败和超时也保存。保留工程、GLB、截图及检查日志，标出人工操作。
3. 用任务页的检查器打开实际提交物。按证据填写 `cards`。只验证了顶点位置时，纹理和拓扑等未测项保留 `null`。用 [跨任务工具](cross-task-evaluation.md) 汇总局部检查。

## 比较完整的重复记录

```sh
python3 tools/compare_models.py --results examples/evaluation/multimodel-results.jsonl
```

完整记录要求同一套卡片和全部布尔值。工具输出每次通过率、最小值、中位数、最大值，以及费用和耗时中位数。示例的 `fixture-alpha` 和 `fixture-beta` 只演示格式。输入可以是 JSON、数组或 JSONL，添加 `--json-out report.json` 保存结果。

[五条公开运行](research/real-runs.md)只有过程数据，不能用完整检查工具计分。
