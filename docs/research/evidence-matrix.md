# 证据矩阵

这张表把常见的 3D Agent 失败拆成四层。评测分数只回答其中一层，交付前需要组合证据。

| 失败层 | 可观察症状 | 适合的公开证据 | 本仓库的最小复测 |
|---|---|---|---|
| 运行 | Blender 报错、脚本中断、文件没保存 | [3DCodeBench](https://arxiv.org/html/2606.01057) 的执行失败统计，[BlenderLLM](https://arxiv.org/html/2412.14203) 的语法错误率 | 用干净 Blender 进程重开脚本，记录退出码、日志和输出文件 |
| 几何 | 悬空、穿插、比例错、底部没建 | [BlenderGym](https://arxiv.org/html/2504.01786) 的局部修改案例，[BlenderWorld](https://arxiv.org/html/2610.23986v1) 的逐条判据 | 从正面、侧面、底面和未参与构图的角度测量间隙、接触和尺寸 |
| 表面 | 粗糙度常数、法线反了、金属感靠颜色伪造 | [BlenderAlchemy](https://arxiv.org/html/2404.17672) 的材质迭代案例，[glTF 2.0 规范](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) 与 [Validator](https://github.com/KhronosGroup/glTF-Validator) | 检查 Base Color、Normal、ORM 的节点连接、色彩空间和导出后回读 |
| 交付 | 只能渲染，无法继续修改或导出失败 | [BlenderArena](https://arxiv.org/html/2612.19785) 的工程任务，[BlenderBench AI](https://blenderbench.realityreprojector.com/methodology) 的公开运行日志 | 新进程导入 GLB，列对象、测包围盒、重渲染，并保存机器可读结果 |

## 读分数的规则

- 语法执行成功不代表几何正确
- 单视角相似不代表所有视角成立
- CLIP 或盲选偏好不代表文件可编辑
- 工具调用次数不代表审查次数
- 作者自报、网站偏好和论文结果保留原标签，不拼成总榜

## 一个最小失败卡

```yaml
id: chair-back-height
intent: 只把靠背加高 100 mm
fixed: [座面、椅腿、材质、相机]
checks:
  - reopen_from_clean_process
  - measure_seat_and_back_height
  - compare_fixed_object_hashes
  - inspect_front_back_bottom
pass: 靠背高度变化在 100 +/- 2 mm，固定项无变化，无穿插
failure: 保存了新图但没有可重开的工程，或固定项也发生变化
recovery_prompt: >-
  停止继续美化。请从上一次保存的工程重开，输出改前改后的尺寸和对象哈希。
  只修复靠背高度，重新导出并用正面、背面、底面三视角复核。
```

## 证据等级

- **A** 可重跑脚本、输入、版本和机器可读结果都在
- **B** 论文、基准或带工程的案例公开了方法与结果，本仓库未独立复现
- **C** 帖子、成图、作者描述或单次公开运行日志，缺少工程验收记录

仓库的样例尽量达到 A。外部论文、社区帖子和模型自报按原始来源保留为 B 或 C，不把它们升级成独立复现。
