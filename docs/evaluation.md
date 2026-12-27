# 怎样复核一次 3D 交付

先选任务、固定输入，再决定哪些检查有意义。六张[检查卡](../eval/cards.json)共 31 项。一个静态道具通常只涉及其中几项。

| 卡片 | 看什么 | 最小证据 |
| --- | --- | --- |
| 从零制作 · 5 | 剪影、负形、独特构造、背面、可编辑部件 | 灰模近景和意料之外的机位 |
| 局部修改 · 4 | 指定改动、不变量、原机位、重开 | 修改前后尺寸和对象名 |
| 材质与光照 · 6 | 底色、粗糙度、法线、金属度、主光、反射 | 与任务相关的节点连接及单变量对照 |
| 导出 · 6 | 单位、轴、网格、通道、贴图、重开 | 目标工具的导入日志和实测尺寸 |
| 制造 · 5 | 剖面、最薄处、封闭性、孔距、试装 | 标注尺寸和实际试装记录 |
| 动画 · 5 | 起点、中点、终点、遮挡帧、新机位 | 对应帧和运动范围 |

## 从一份空白记录开始

```sh
python3 tools/eval_runner.py --template result.json
python3 tools/eval_runner.py --result examples/evaluation/failure-sample.json
```

模板使用新文件名，避免覆盖已有记录。第二条读取合成失败记录，输出 `hard_checks 8/31`。退出 0 只说明记录格式有效。

- 多次运行时，在 `run` 里加 `task_id`（如 `desk-lamp-v2`），用 `repeat` 标记轮次。同一任务和模型下的轮次不能重复，未记录时保留 `null`。
- `true` 表示有证据通过，`false` 表示已检查且失败。未测或不适用保留 `null`，在卡片 `notes` 里写明理由和证据路径。
- **只测一部分**时填好 `run.model_id`，运行 `python3 tools/report_runs.py --results result.json`。通过率为通过项除以实测项，零实测显示 `n/a`。同一任务的实测项目不一致时，报告会提示差异。
- **完整检查**才用 `python3 tools/eval_runner.py --result result.json`。缺项、未知检查、空值或错误类型会拒绝计分。

## 比较前固定条件

保存模型 ID、客户端、Skill 提交、工具版本、提示词与参考授权、输入哈希、设备、时间及调用预算、随机种子和人工介入。固定相机和输出尺寸，给每次运行独立目录。视觉偏好、工程检查、费用和耗时分别记录。

[同题多模型](multimodel-evaluation.md) · [跨任务报告](cross-task-evaluation.md) · [公开运行的数据边界](research/real-runs.md)
