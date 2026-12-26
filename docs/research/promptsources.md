# 13 条可回查的 3D 任务提示

引号内是原文检索片段，点击任务名看上下文。结果取自作者记录，未独立运行工程或核验视频。最后一列是编者建议，非原提示。模型名称沿用各自来源。多轮案例按步骤列出，不能当成独立评测。

| 任务、作者与原文 | 结果与证据边界 | 可迁移写法 |
|---|---|---|
| 01 [建探测车 · Curtis Pyke 视频教程](https://kingy.ai/blog/drawing-to-editable-3d-astra-blender-video-walkthrough/#:~:text=Exact%20reproduction%20prompts) “editable low-poly interpretation” | GPT-6 Astra + Blender。作者给三视图、尺寸和复现提示，基础车有 28 个网格对象。视频是验证回放，非盲测。 | 明确哪些部件必须能单独选中，交付源文件和交换格式。 |
| 02 [修改同一辆车 · Pyke](https://kingy.ai/blog/drawing-to-editable-3d-astra-blender-video-walkthrough/#:~:text=raise%20the%20sensor%20mast) “raise the sensor mast by exactly 0.30 m” | 重开基础工程后桅杆从 0.36 m 增至 0.66 m，对象数未变。关联附件也要随动。 | 写出变化量、依赖部件、不变量和另存路径。 |
| 03 [复验探测车 · Pyke](https://kingy.ai/blog/drawing-to-editable-3d-astra-blender-video-walkthrough/#:~:text=Inspect%20both%20Blender%20files) “Inspect both Blender files” | 作者重开两份源文件并在空场景回读 GLB。对象数不能证明拓扑适合生产。 | 比对尺寸、独立车轮数量和固定机位渲染。 |
| 04 [住宅扩建 · Thomas Ricouard / OpenAI](https://developers.openai.com/blog/architectural-visualization-with-astra#:~:text=Draw%20me%20a%20floor%20plan%20first) “Draw me a floor plan first.” | Astra 从起居亭扩为围绕庭院的 U 形住宅。文章明确提示经过缩编，效果来自多轮。 | 先画动线，检查卧室是否被当过道，再批准立体搭建。 |
| 05 [物理馆 · Katia Gil Guzman / OpenAI](https://developers.openai.com/showcase/physics-museum) “Each installation should have a different silhouette” | GPT-6 Astra，页面提供 Blender 几何预览和五件展品的互动演示入口，未见独立帧率报告。 | 用轮廓、落地方式、近看视角区分展品，再按实测性能设粒子数。 |
| 06 [Linea GT · Pietro Schirano / OpenAI](https://developers.openai.com/showcase/linea-gt) “use blender for all the assets” | GPT-6.3 Astra，展示页列出 8 辆车和 8 条赛道。初始提示没有细列这些数量。 | 拆分驾驶舱、车外和赛道资产，分别检查驾驶位与追尾视角。 |
| 07 [生物灰模 · Emily Peng / Kapwing](https://www.kapwing.com/resources/how-to-turn-gpt-6-astra-into-your-own-film-studio-blender-seedance-2-5/#:~:text=The%20grey%20blockout) “Grey clay material, no textures” | GPT-6 Astra 连 Blender，教程展示灰模图，依赖龙和鞍具两张设定图。最终影片另有视频生成步骤。 | 标明每张图控制的部件、躯干基准长度和需活动的关节。 |
| 08 [实景灰模 · Peng，原始提示包第 2 步](https://www.kapwing.com/resources/content/files/2026/10/every-prompt.txt) “as a grey blockout at real scale” | 三张地点照片指导搭建水库、岩丘与岛屿，上条教程有远景图。山高约数来自输入。 | 用一个已知地标定标，写明主体位置、朝向和全景验收机位。 |
| 09 [中世纪村落 · victorsodre](https://github.com/victorsodre/threejs-bench/blob/main/PROMPT.md) “um vilarejo medieval no fim de tarde” | 用葡语原文单轮生成 Three.js 单文件。[作者记录](https://github.com/victorsodre/threejs-bench#bench-01--medieval-village-at-golden-hour)中 Grok 4.6 风车叶片穿塔，水面像贴纸。 | 固定素材来源和最低建筑数，动态部件转一整圈查碰撞。 |
| 10 [灰厅改造 · u/Sufficient-Network62](https://www.reddit.com/r/ClaudeAI/comments/1ytxjfz/the_jump_from_opus_55_to_56_in_blender_is_insane/) “Make it better.” | 作者称同一灰模限时 45 分钟，Opus 5.5 主要改材质灯光，5.6 另加挂毯和未经要求的尸体。偏好由作者判断。 | 把允许自由发挥的装饰与禁止新增的人物、叙事情节分开。 |
| 11 [跨工具对照 · u/Endonium](https://www.reddit.com/r/ClaudeCode/comments/1yti6cj/astra_63_high_is_substantially_worse_than_opus_56/) “use Blender for the 3D graphics and models” | 帖中有完整提示和[并排视频入口](https://www.youtube.com/watch?v=yNHrk_9UMCA)。作者偏好 Opus 5.6，Astra 6.3 与它使用不同客户端，整款游戏任务也无法隔离建模能力。 | 单独比较一个原创街区，固定机位、资产预算和迭代轮数。 |
| 12 [抽象 CAD · Dimitrios Mallis 等，00001490](https://huggingface.co/datasets/dimitrismallis/CADTestBench#abstract-prompt) “larger in diameter than it is in height” | 研究集公开 14 项测试中的直径与高度比较。此处给出判据，未给模型成绩。 | 未指定绝对值时检验大小关系及中心通孔，允许多种解。 |
| 13 [定尺寸 CAD · Mallis 等，同件详述](https://huggingface.co/datasets/dimitrismallis/CADTestBench#detailed-prompt) “a height of 0.48649 units” | 另配 14 项测试，展示高度与体积占包围盒比例检查。单位未声明为毫米。 | 增加半径、孔径和贯穿方向，用体积比辅助发现漏切孔。 |
