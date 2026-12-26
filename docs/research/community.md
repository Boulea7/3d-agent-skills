# 英文社区实测与争议

看一张成图时，先分清三件事。谁做了几何？人改了哪里？成品经过哪一步验收？下面九个帖子提供了不同程度的证据。用时和效果均来自发帖人，复核方法是本文建议，未独立重跑。

## 形状做对了吗

**桌子生成器｜把部件写进参数。** commieneko 第一次要一套生成桌子的几何节点，觉得结果平庸。第二次让 Claude 先查家具部件术语，再按这些名称设计参数面板，支持公英制并给出合理默认值。作者稍作调整就用它搭场景草模，后来又试了书架和直背椅。[Hacker News 原帖](https://news.ycombinator.com/item?id=50443618) 复核时把桌面长度翻倍，检查桌腿是否跟着移动，再切换单位看尺寸是否保持一致。

**水晶星｜作者亲手修了轮廓。** Brandon G. 说 Claude 没理解他想要的星形，他直接编辑网格修正。回帖者认可脚本自动化的价值，却对复杂程序建模持保留意见。结合上面的桌子案例，可以分别测试两种能力，给定结构后实现参数联动，以及从模糊描述中决定造型。[Blender Artists 的截图与讨论](https://blenderartists.org/t/trying-blender-5-3-for-the-first-time-and-claude-together/1658498) 复核时保留人工修形前后的同角度线框图，逐项对照尖角数量、夹角和厚度。

**游戏资产｜创意选型与按图还原有不同标准。** simonw 给出的短提示是 “Use the already installed /Applications/Blender to render a scene of a pelican riding a bicycle”。同帖中，一位读者说按参考图生成的结果令他失望。simonw 另举游戏模型为例，分享了先要至少三种视觉方案，再选一种反复调整的做法。他明确说自己无法评估绑定质量。[Hacker News 对话](https://news.ycombinator.com/item?id=50725076) 可对照[原版模型](https://simonw.github.io/battledrones/models.html)和[改编版](https://menufactory43.github.io/panache/models.html)看风格变化。若目标是还原指定实物，应固定机位，叠加参考轮廓比较偏差。

## 成图之外还差什么

**保温杯架｜拿到模型后还要试装。** 原提示是 “Using Blender, create a cup holder to hold a big Yeti Thermos. Search the web to get the dimensions.” 作者说几分钟后就拿到了示意图和模型，中途点过一次继续。主帖没有给出实物试装结果。[Reddit 杯架原帖](https://www.reddit.com/r/ClaudeAI/comments/1kfpuzr/blender_mcp_is_blowing_my_mind/) 提示里连杯子的具体型号都没有。先实测杯身接触处直径，核对切片尺寸，再打印一小圈试配，能及早发现尺寸或间隙错误。

**跑步机上的水豚｜一句图注背后有数小时尝试。** reifish 在评论里说自己花了约两三个小时，试过灯光和毛发，开始时也没定好最终效果，因此没有提供一条能重现成片的提示。[Reddit 成片与作者答疑](https://www.reddit.com/r/ClaudeAI/comments/1xh73xd/tried_claude_blender_for_the_first_time_today/) 想复核步态，先隐藏毛发看侧视循环，逐帧比较脚掌着地时与跑带的相对位移。

**交互桌面｜分清代码与资产的来源。** 作者写明自己设计、用 Claude Code 编程、在 Blender 建模并烘焙灯光，最后由 three.js 加载 Draco 压缩的模型。帖子没有说明谁在 Blender 里制作几何，因此只能确认 AI 参与编程。[three.js 论坛制作说明](https://discourse.threejs.org/t/my-portfolio-as-an-interactive-3d-desk/98785) 复核类似项目时，分别索取建模脚本或操作记录、源模型和网页代码。

## Agent 卡住时怎么查

**Lunar｜先确认 Agent 能读到场景。** 开发者介绍了三个操作入口，分别用于查询可用算子、读取场景图和执行操作。界面和 Agent 共用参数定义及校验逻辑。帖子附源码，属于开发者架构说明，未提供独立成功率测试。[three.js 论坛介绍](https://discourse.threejs.org/t/lunar-browser-based-geometry-processing-ai-controllable-via-mcp/91155) 可以在同一初始场景里分别用界面和 Agent 执行一次布尔差集，比较结果的包围盒、体积和输入对象的保留情况。

**截图丢失｜先查图片怎样传回。** 一位用户让 Windows 里的 Blender 配合 WSL 里的 MCP 服务，双方无法可靠共用 Linux 临时文件路径。报告者称改为由插件直接回传 Base64 图像后在本地验证通过。[GitHub #189 的复现步骤与本地方案](https://github.com/ahujasid/mcp-for-blender/issues/189) 复核时移动一个醒目的物体，连续取两张图，确认画面确实更新，再判断 Agent 有没有看错。

**请求超时｜保留最后一条命令。** OpenCode 用户让 Agent 遇到 `-32001` 就暂停并打印最后执行的代码。三次排查中，连只读扫描 12 个对象包围盒也碰到超时。直接跑 Python 和截图则完成了场景。作者后来关闭了问题，只说可能已被补丁修好，根因仍未确认。[GitHub #392 的完整排查提示、日志和后续](https://github.com/ahujasid/mcp-for-blender/issues/392) 重试前先读回场景，确认上一次操作是否已执行，避免重复创建对象。
