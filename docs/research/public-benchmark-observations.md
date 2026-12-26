# 已发布的跨基准观察

这份表把仓库已经记录的 AA-3D、BlenderArena 和 BlenderWorld 数值整理成机器可读数据。它们来自不同任务、客户端和评分规则，因此不能并入 BlenderBench Corgi v2 的硬检查榜单。

数据文件见 [`public-benchmark-observations.json`](public-benchmark-observations.json)。原始来源仍以论文或基准页面为准。

| 模型 | 基准 | 指标 | 数值 | 样本 | 证据 |
| --- | --- | --- | ---: | ---: | --- |
| GPT-6.3 Astra | AA-3D v2 | Max preference | 1360 | — | B |
| Claude Opus 5.6 | AA-3D v2 | Max preference | 1246 | — | B |
| Claude Opus 5.5 | AA-3D v2 | Max preference | 1115 | — | B |
| first-generation Astra | BlenderArena | Per-task average | 70.7 | 200 | B |
| first-generation Astra | BlenderArena | Category average | 71.2 | 200 | B |
| Claude Opus 5.5 | BlenderArena | Per-task average | 58.0 | 200 | B |
| Claude Opus 5.5 | BlenderArena | Category average | 59.0 | 200 | B |
| first-generation Astra | BlenderWorld | Composite score | 79.9 | 223 tasks / 2651 criteria | B |
| first-generation Astra | BlenderWorld | Fully satisfied task rate | 42.2% | 223 tasks | B |

## 解释边界

- AA-3D v2 测的是 Three.js 交互偏好，不是 Blender 工程验收。
- BlenderArena 表格使用首代 Astra 和 Opus 5.5，首代 Astra 不能改写成 GPT-6 Astra。
- BlenderWorld 的综合分和完整满足率不能替代本仓库的几何、材质、导出和重开检查。
- 所有记录保留了原始链接和限制条件。它们可用于设计跨模型实验的先验，不能作为同题等预算排行榜。
