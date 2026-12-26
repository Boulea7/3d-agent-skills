# Claude Opus 5.5 和 5.6 的公开实验与提示

Anthropic 分别于 [2026 年 9 月 22 日发布 Opus 5.5](https://www.anthropic.com/claude-opus-5-5)、[12 月 21 日发布 Opus 5.6](https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6)。后者的官方对照让两版仅用鼠标和键盘在 Blender 制作金门大桥昼夜动画。这个演示能看界面操作和构图，无法据此判断 Python 建模速度或网格质量。

## 同一份灰模，区别在哪里

[一位游戏开发者的 Blender 对照](https://www.reddit.com/r/ClaudeAI/comments/1ytxjfz/the_jump_from_opus_55_to_56_in_blender_is_insane/)固定了起点、提示词和工具，限时 45 分钟，只用 Blender Python API，禁用外部资产。两版都满足庭院的 20 项建筑与空间要求。给灰模大厅的指令只有 “Make it better.”。5.5 主要改了材质和灯光，5.6 还添加了壁画、挂毯、吊灯、餐桌陈设，甚至自行加入了人物尸体。

| 任务 | 5.5 中等 | 5.6 中等 | 5.5 最高 | 5.6 最高 |
|---|---:|---:|---:|---:|
| 从零搭庭院 | 14 分钟 / 53k | 19 分钟 / 68k | 26 分钟 / 159k | 37 分钟 / 164k |
| 改造灰模大厅 | 13 分钟 / 22k | 23 分钟 / 62k | 27 分钟 / 102k | 36 分钟 / 168k |

每格仅跑一次，斜线后为输出词元数，k 表示千。作者对两题都更喜欢 5.6 中等档的画面，胜过 5.5 最高档。同档比较时，5.6 两题都更慢、输出更多。**场景概念稿可先试 5.6 中等档。已有设计要先写清哪些结构必须保留、允许新增哪些物件。** 这组数据没有检验拓扑、绑定或打印精度。

## 三种工作流的实际代价

- **Blender 道具。** [5.5 用户的制作记录](https://www.reddit.com/r/ClaudeCode/comments/1wpx337/opus_55_max_blender_demo/)用参考图、Blender MCP 和 Python 建模，纹理另交 Codex CLI。最高档做一组带动画的模型约 20–30 分钟，算上概念图、调整和进游戏测试约数小时。[另一位作者用 5.5 制作同款面包车](https://www.evalcases.com/cases/maxt3chno-opus-5-5-blender-hippie-van)，认为 MCP 和命令行效果接近，未公开提示词。
- **Three.js 可玩场景。** [MORBO 作者的会话记录](https://www.reddit.com/r/vibecoding/comments/1ytlmaq/years_of_threejs_and_i_never_thought_a_browser/)显示，5.6 配合 Blender 脚本、Three.js、WebGPU 和 Rapier，历时约 45 小时，作者发了约 80 条消息，自测和反馈约 8–10 小时。首版能玩后仍要处理怪物突然出现、动作僵硬、灯光刺眼等问题。
- **可制造零件。** [官方 3D Builds 示例](https://claude.com/resources/articles/claude-3d-builds)明确标注壁挂 LED 外壳用 Opus 5.6，齿轮独角兽用 Fable 5.2。输入应包含关键尺寸、制作方式和可用工具，先看拆件与装配，再导出。[官方格式说明](https://support.claude.com/en/articles/19151300-get-started-with-claude-3d-builds)列明 3MF 可保留颜色和打印设置，STEP 仅保留形状、无特征历史，雕刻网格无法导出为 STEP。承重件仍需实物验证。

## 可复用的角色建模提示词

[角色雕刻对照收录的完整提示词](https://www.evalcases.com/cases/blender-character-sculpt-astra-vs-opus-5-6)要求 “Work in stages and render a preview after each one”。以下为中文改写。

> 用 Blender 按参考图制作风格化角色。先用基础体块确定姿势，合并身体表面，再校准轮廓与比例。头发按发束雕刻，衣服和鞋袜分件。最后细化脸和手，匹配颜色与材质。每一步都渲染预览，左边放参考图，右边放模型。完成后输出 360° 转台。

[面包车原帖](https://x.com/maxt3chno/status/2129227914772185431)自报运行 1 小时 22 分和 1 小时 34 分。作者在文中又称相差 11 分钟，按列出的时长相减应为 12 分钟。仅凭这一对样本无法区分速度与随机波动。

[角色原帖](https://x.com/meent0/status/2132477523631948176)在公开嵌入中只返回了开头。发帖日为 12 月 14 日，比上文所列 5.6 正式发布早 7 天，无法核实作者使用的版本。这里只借用存档里的分阶段做法，未将它计入正式版对比。两例都没有复核原视频或重跑。
