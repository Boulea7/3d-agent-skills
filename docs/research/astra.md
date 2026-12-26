# Astra 做 3D 的公开证据

截至 2026-12-27（北京时间），按 [OpenAI 发布记录](https://help.openai.com/en/articles/6825453-chatgpt-release-notes)与 API 型号页核名。以下核对了网页、仓库说明和评测方法，未在本地重跑。社区模型归属取自作者或转载者说明。

| 公布日 | 官方型号和 API 标识 | 有证据支持的工作 |
|---|---|---|
| 2026-12-11 | [GPT‑6.3 Astra](https://developers.openai.com/api/docs/models/gpt-6.3-astra) · `gpt-6.3-astra` | [官方工程演示](https://openai.com/index/introducing-gpt-6-3-astra/)从三维模型生成二维技术图纸。该案例没有给出工程公差验收结果。 |
| 2026-11-17 | [GPT‑6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra) · `gpt-6.2-astra` | [官方底盘案例](https://openai.com/index/introducing-gpt-6-2-astra-sol/)先建立车体，再用 Python 求解轮胎与悬架动力学，最后用 Blender 制作动画。 |
| 2026-09-03 | [GPT‑6 Astra](https://developers.openai.com/api/docs/models/gpt-6-astra) · `gpt-6-astra` | [官方发布页](https://openai.com/index/gpt-6-astra/)展示 Blender 模型与 Unreal 漫游，并报告 BenchCAD 成绩。不能与其他版本 CAD 题集直接比较。 |

## 从公开项目提取工作方法

- **大型场景分区构建。** [Gensokyo‑3D](https://github.com/Chaotic-Pendulum/Gensokyo-3D) 作者称使用 6.3 Astra，公开了生成代码、35 份 Blender 工程和 33 个区域的实时漫游版。[作者复盘](https://www.reddit.com/r/aigamedev/comments/1ym92x3/we_had_gpt63_astra_code_a_33region_3d_touhou/)说明用了 Blender 5.2.1。可先用最小分区验证比例、材质和相机，分别保留离线渲染工程与减面后的实时资产。代码许可和原作、素材权利需分别核查。
- **先复跑单资产，再改参数。** [赛车项目](https://github.com/satyam-fp/race-car-from-code)提供 `car.py`，作者在 Blender 5.1 测过。审阅脚本后使用全新空场景，脚本会清空当前场景。后台命令 `blender -b -t 4 --python car.py -- --out out` 输出静帧、BLEND 和 GLB。[作者说明](https://www.reddit.com/r/TopologyAI/comments/1yamljo/no_imageto3d_no_hand_modeling_ai_coded_this_le/)称由 6.2 Astra 写代码，Claude 指导并审图，是多模型协作。
- **历史重建先给参考和运镜约束。** [Sutro Baths 提示词转载](https://agentplugins.pro/ai-videos/gpt-6-3-astra/sutro-baths-san-francisco/)标注 6.3 Astra 和 Blender，使用旧照片与建筑图纸，目标为 60 秒 4K 漫游。提示词由截图转录并引用作者其他会话，无法仅凭文字复现。[X 原帖](https://x.com/sharifshameem/status/2131470229683548483)提到历史图纸和照片，没给完整的测绘证据。更多作品可查[带来源的社区索引](https://github.com/JackChen-me/awesome-gpt-6.3-astra-blender)。
- **浏览器实例。** [Jelly‑Baby 源码](https://github.com/scottstts/Jelly-Baby)可供研究 Three.js 和 WebGPU 交互。[社区索引](https://github.com/magiccreator-ai/awesome-gpt-6-astra)归于首代 Astra，[X 原帖](https://x.com/scottstts/status/2096364764054131119)确认作者使用了 Astra，未写精确的模型 ID。

## 研究项目如何拆任务

[OpenAI 的住宅项目](https://developers.openai.com/blog/architectural-visualization-with-astra)从起居亭逐步扩为住宅。初稿私翼只有外部体块，扩建才补平面图。提示词经过编辑。用这个思路复验时，单独检查院落围合、卧室通行、厨房操作面和实景身高视点。把室外壳、可进入房间和可交互家具分开计数。

[OpenAI 游戏制作记录](https://developers.openai.com/blog/how-to-build-games-with-astra)也包含编辑过的多轮问题。把移植到实时引擎当成独立工作，分别测试冷启动、相机、输入、碰撞、旧设备帧时间。还可以对照 [Ogive 手表的三轮工作](xvoices.md)和[五款模型的证据表](models.md)。
