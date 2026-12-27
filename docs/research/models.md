# 五款模型在什么条件下可以比较

如果要做一个带实时交互的展厅，先看网页整体验收。如果要交付给下一位建模师，先看文件修改题。要判断某个 Agent 能否独立收尾，就把已知故障埋进自己的测试工程，检查它有没有真的重开、测量和修复。

下文按官方名称使用 GPT‑6 Astra、GPT‑6.2 Astra、GPT‑6.3 Astra、Claude Opus 5.5、Claude Opus 5.6。模型发布、论文结果、用户自报和本仓库实测分开记录。网页快照取自北京时间 2026-12-27。模型名链接对应运行日志，时间链接可检查运行方式。

## 同一只柯基，五份真实的 Blender 运行记录

[BlenderBench AI 的 Corgi vs. beach ball v2](https://blenderbench.realityreprojector.com/tasks/corgi-beach-ball)要求一张动作静帧。短腿、大耳、飞起的沙粒、爪子和球之间尚未接触的间隙，全都要在一瞬间读出来。页面给了完整指令。

选取五条 Direct API、Full、xhigh、r1 记录。每个型号各取一次，按运行页 URL 固定样本。逐页核对了 Blender 5.3.0、MCP 1.0.0、系统提示版本 v9、运行框架 raw-v4。页面对五次运行均标记 ok。费用为站点记录的美元金额，时长取详细页秒数。[取数表 CSV](corgi.csv)

| 运行记录 | 日期与模式 | 美元 | 秒 | 工具调用 | 回合 | 可见截图条目 |
|---|---|---:|---:|---:|---:|---:|
| [GPT‑6 Astra](https://blenderbench.realityreprojector.com/runs/corgi-beach-ball__gpt-6-astra-think-xhigh__r1__20261215-165032) | [12-15](https://blenderbench.realityreprojector.com/models/gpt-6-astra) | 4.09 | 1460 | 27 | 28 | 8 |
| [GPT‑6.2 Astra](https://blenderbench.realityreprojector.com/runs/corgi-beach-ball__gpt-6.2-astra-think-xhigh__r1__20261130-114652) | [11-30](https://blenderbench.realityreprojector.com/models/gpt-6.2-astra) | 2.82 | 1410 | 35 | 36 | 7 |
| [GPT‑6.3 Astra](https://blenderbench.realityreprojector.com/runs/corgi-beach-ball__gpt-6.3-astra-think-xhigh__r1__20261212-210558) | [12-12](https://blenderbench.realityreprojector.com/models/gpt-6.3-astra) | 4.56 | 1430 | 89 | 90 | 27 |
| [Claude Opus 5.5](https://blenderbench.realityreprojector.com/runs/corgi-beach-ball__claude-opus-5.5-think-xhigh__r1__20261218-222647) | [12-18](https://blenderbench.realityreprojector.com/models/opus-5.5) | 6.12 | 1746 | 72 | 55 | 18 |
| [Claude Opus 5.6](https://blenderbench.realityreprojector.com/runs/corgi-beach-ball__claude-opus-5.6-think-xhigh__r1__20261222-005430) | [12-22](https://blenderbench.realityreprojector.com/models/opus-5.6) | 4.21 | 1862 | 89 | 40 | 36 |

**能读到什么。** 五个模型都有取图记录。两版模型都报告 89 次工具调用，回合数分别为 90 和 40。不能把一次工具调用算作一轮审图，更不能仅从截图次数推出模型看出了哪些错误。把审图改成一项可复核的工作，例如指出前爪与球之间的像素间隙，并展示换机位后它们的真实距离。

**怎样复核最后一列。** 在各运行页面公开的 HTML 内只数一次渲染出的 `span.tb-name`，匹配工具名 `get_screenshot_of_area_as_image` 和 `get_screenshot_of_window_as_image`，排除脚本文本、JSON 状态和重复的页面数据。五行对应页面可见的全部工具标签数依次为 27、35、86、72、81。与表头不一致的页面是 6.3 和 5.6，因此表中仅报告可见截图条目，工具总数一律取站点表头。

**不能推断什么。** 运行日期不同，[评测方法](https://blenderbench.realityreprojector.com/methodology)记录了 11 月 30 日和 12 月 22 日的预算调整。保留场景但耗尽预算也可能记为完成。6.3 另有 1.12 美元的 One-shot，未混入。5.5 当时在这题零票。整站[偏好榜](https://blenderbench.realityreprojector.com/leaderboard)的各模型题目覆盖不同。本次核对页面及公开日志，没有下载这五份工程检验拓扑，也没有花费这些金额重新调用模型。

## 三种常被混在一起的分数

[核对原始指标、设置和置信区间](public-benchmark-observations.md)

| 测的是什么 | 在同一实验中可读出的数据 | 还缺哪项证据 |
|---|---|---|
| [AA‑3D v2](https://artificialanalysis.ai/evaluations/aa-3d) 的 Three.js 交互偏好 | 6.3 Astra Max 为 1360，95% 区间 1317–1403。Opus 5.6 和 5.5 的 Max、Default Fallback 分别为 1246（1216–1275）和 1115（1078–1152）。 | [方法](https://artificialanalysis.ai/methodology/aa-3d)包含执行环境、GPU、启动和盲选。可用 Blender，验收目标仍是网页。榜中 1281 是 **6.2 Sol**。[6.2 Astra 发布时的 1318](https://openai.com/index/introducing-gpt-6-2-astra-sol/)不能跨版本相减。 |
| [BlenderArena 表 1](https://arxiv.org/html/2612.19785#S5) 的工程任务 | 统一 Codex CLI，202 题。GPT-6 Astra 与 Opus 5.5 各有 200 题计分，逐题平均为 70.7 和 58.0，20 类等权平均为 71.2 和 59.0。 | 200 指有效计分母数，其中包含零分。不要写成 200 题成功。未测这里的其余三款。 |
| [BlenderWorld 表 2](https://arxiv.org/html/2610.23986v1#S4) 的多视图、逐项要求和整体评价 | 223 题、2,651 条判据。GPT-6-Astra 综合分 79.9，完全满足判据的任务只有 42.2%。 | 对照里是 Opus 5，客户端也有差别，不能改名成 5.5 或 5.6。综合分无法替你保证一条关键约束。 |

截至核对日，没有找到把上述五款放进同一套等预算、多次重复、可编辑工程验收的公开论文。更多研究见[七篇评测论文与任务分解](benchpapers.md)。

## 把各自的成功经验变成可试的指令

| 适用案例 | 可以直接追加的要求 | 防止哪种误判 |
|---|---|---|
| [首代 Astra 做住宅](astra.md) | 先画房间关系图，走一遍从入口把菜送到灶台的路线。把还没做内部的体块标出来。 | 只有漂亮外观，动线断裂。 |
| [6.2 Astra 做机芯](xvoices.md) | 锁住机轴和齿数，记录每个部件的旋转中心。先验证两个齿轮，再做爆炸图。 | 装饰转动看起来像工程仿真。 |
| [6.3 Astra 做街区](cnvideo.md) | 同一个店面从屋里和路对面各拍一张，给三扇窗编号，检查是否通向同一个房间。 | 用密集立面藏住假内景。 |
| [Opus 5.5 做道具](opus.md) | 把参考、MCP 操作、外部纹理和人工修订分开记录。换一次标签，核对尺度与接缝。 | 把整条制作链的结果都算给单个模型。 |
| [Opus 5.6 改灰模](opus.md) | 写清可增添的陈设、不能换的结构、禁止引入的剧情。先给原构图与局部变化图。 | 自行增加故事元素，把细节数量当成完成度。 |

这些方法都可跨模型使用。用自己的工程选模型时，先做[可重复的小测](../evaluation.md)，再决定预算。
