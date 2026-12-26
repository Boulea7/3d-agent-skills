# X 上的九个 3D 案例，哪些能拿来复验？

最值得先看的是 **Ogive 手表**，作者公开了三轮需求、脚本和场景文件。想做游戏则先看 **Fork Dev 的螃蟹**，同一个案例里，“角色出现在海滩上”和“完成最终构建”相差约一小时。

通过 X 的公开嵌入接口核对了下列 14 条帖文中的 13 条。Fork Dev 原帖返回 404，一些长帖只显示开头。日期按 UTC 计。文中另标明哪些细节来自工程、存档或转述。未观看 X 内嵌视频或复跑这些工程。

## 有作者公开资料可查

**1. Codex 做机械表，Claude Code 参与审片。** [Samnang Aing，2026-11-19](https://x.com/SammmAing/status/2123240863853695234) 在[回复](https://x.com/SammmAing/status/2123240865422315542)里给出[Ogive 工程](https://github.com/Sam1983Aing/ogive-watch-film)。据作者说明，第一轮要求研究机芯并完成产品片，第二轮改灯光、材质、镜头、声音和渲染器，第三轮改表壳和机芯。后两轮需求经过 Claude Code 协助起草。作者报告有 465 个部件，也明确说明擒纵机构没有做完整物理求解，脚本未从头到尾连续重跑。复验可先用 Blender 5.2 打开 `watch-v26.blend`，隐藏表壳、换机位重渲，再独立检查齿轮啮合。能重渲、能从空目录重建、机构能运转是三个不同结论。

**2. 两栋楼的对比，争议集中在网格。** [Emmanuel de Maistre，2025-03-17，补充截图](https://x.com/emmanuel_2m/status/1901509956731601261)。在[作者的 LinkedIn 发文及评论](https://www.linkedin.com/posts/edemaistre_blender-mcp-vs-generative-3d-the-showdown-activity-7308000546571894785-Fjgb)里，作者把 Claude 3.7 通过 Blender MCP 搭的楼与图生 3D 结果并列。有读者认为两边顶点都过多，也有人更看好 Claude 负责场景组装。帖子没有给出统一的网格评测。可让两边改同一扇窗的宽度，记录影响了多少相邻构件、用了多久，再比较同等轮廓误差下的三角面数。

## 能读到提示词或制作过程

**3. 低多边形守宝龙。** [Sid Ahuja，2025-03-11](https://x.com/sidahuj/status/1899460492999184534)。[同期报道](https://note.com/omusubi__chan/n/n4239f17e9564?hl=en)描述了 Claude 经 MCP 驱动 Blender 的演示。[作者维护的社区插件](https://github.com/ahujasid/mcp-for-blender)可查，但今天的功能不能用来倒推当时调用过什么。可从空场景开始，保留每次工具调用，再要求单独折起左翼，核对龙、翅膀和宝藏各自的几何来源与可编辑性。

**4. 一张图变成 Three.js 菜单背景。** [Majid Manzarpour，2026-09-22](https://x.com/majidmanzarpour/status/2102544196808667471)。[作者回复](https://x.com/majidmanzarpour/status/2102544198335373576)给出短指令 “recreate this perfectly, fully procedural, animated, main menu background in three.js 3D single HTML file”，需配一张自己有权使用的参考图。检查时横移相机，看近远物体的遮挡变化，再检查脚本和网络请求。单个 HTML 文件也能引用远程模型。

**5. 53 分钟的螃蟹，后来又改了什么？** [开发者 Fork Dev，2026-10-15](https://x.com/ForkedPush/status/2110753183777640506)和[传播帖，次日](https://x.com/ClaudeCode_love/status/2111230206614946253)可分别追溯。[日文作者对项目记录的整理](https://note.com/akueri_ziu/n/na7259840f186?hl=en)称，Claude Code 通过 MCP 操作 Blender 和 Unity，53 分钟时海滩上已有螃蟹，最终构建接近两小时。开发者还反馈过数量过多、追赶时像被拖回洞里等问题。复验时应分别计时到模型导入、动画播放和玩家追赶测试通过。

**6. 中文提示词里的素材文件夹。** [Nenly，2026-11-02](https://x.com/Nenlyonis/status/2117253593371922601)。[存档中的中文原始需求](https://jasonzhu.ai/en/prompts/claude-opus-5-5/2117253593371922601)指定已有素材目录，倾向轻战斗与冒险，建议用 HTML 和 Three.js 在 MacBook 演示。整理者称模型来自 Tripo，前后用了七八个会话。复验可先清点目录，再对照成品，分别列出复用的模型、生成的场景与新写的玩法。

**7. 中文动画提示词里的道口长镜头。** [Sac 的展示，2026-12-22](https://x.com/Saccc_c/status/2135322696422724024)与[次日公开的流程](https://x.com/Saccc_c/status/2135658480812126402)需合读。[中文串帖存档](https://zetaknow.com/post/x-2135658480812126402)写明参考图由 Midjourney 制作，Blender 搭街景，Meshy MCP 负责角色。提示词还规定了等车、过轨、接近角色的顺序，要求并排比较静帧，连声音一起回看动态片段。复验可在道口两侧各设一个偏离原路径的机位，检查近景建筑、栏杆和角色是否依然成立。

## 作品规模由作者自报，评论有待核实

下面两例都能核对 X 帖文，讨论线索来自[同一份公开整理](https://gist.github.com/philip-bankiers-helper/0532024854bd3c9b0189e8a0e96b089a)，相关评论仍属二手材料。

**8. 35 个模型究竟怎么算？** [@kimmonismus，2026-12-11](https://x.com/kimmonismus/status/2131522912675156443)。作者说自己发出首条需求并追加一次反馈，用 Blender Python 生成 35 个模型，在 Three.js 中运行。可索取生成脚本和资源清单，按独立网格、实例和材质变体分别计数，再从空目录构建一次。

**9. Unreal 预告片引发的两种质疑。** [@xikhar，2026-12-12](https://x.com/xikhar/status/2131710174582960467)展示了约 12 小时的成果。整理者记录，有人质疑是否已有玩法，也有人称投入相近时间后模型效果差距很大。[作者关于角色的回复](https://x.com/xikhar/status/2131718026819252350)明确说明角色由 Tripo 生成，其余部分使用 Blender。验证前者可让玩家现场任选路线并触发任务，验证后者需要核对角色源文件和生成记录。两项证据不能互相替代。
