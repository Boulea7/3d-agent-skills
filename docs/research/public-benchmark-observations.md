# 三个基准，三种读法

[九条原始指标与出处](public-benchmark-observations.json) · [五款模型的使用建议](models.md) · [单次运行记录](real-runs.md)

| 基准与测量对象 | 论文或榜单中的模型 | 结果 | 如何解读 |
| --- | --- | --- | --- |
| [AA-3D v2](https://artificialanalysis.ai/evaluations/aa-3d) · Three.js 交互体验 | GPT-6.3 Astra / Claude Opus 5.6 / 5.5 | Elo 1360 / 1246 / 1115 | 盲选与任务失败共同影响分数。三者为 Max，两个 Opus 使用 Default Fallback。区间见 JSON。 |
| [BlenderArena 表 1](https://arxiv.org/html/2612.19785#S5) · 工程任务 | GPT-6 Astra / Claude Opus 5.5 | 逐题平均 70.7 / 58.0，分组平均 71.2 / 59.0 | 共 202 题，两款各有 200 题计分，含零分。分组平均给 20 个方向相同权重。 |
| [BlenderWorld 表 2](https://arxiv.org/html/2610.23986v1#S4) · 多视图与需求满足度 | GPT-6-Astra | 综合分 79.9，完整满足率 42.2% | 223 个任务，2,651 条判据。高均分仍会掩盖关键要求遗漏。 |

快照日期为 2026-12-27（北京时间）。JSON 保留论文表中的名称拼写，未外推至其他版本。不同任务、客户端和计分规则分别解读，勿将这些汇总值导入单次运行报告。
