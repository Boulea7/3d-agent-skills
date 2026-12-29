# 从桥头到门口，细节该花在哪儿？

> 从桥头一眼认出信号站。靠近时，能看出人常握扶手的哪一段。跨过门槛转身，从檐下干木板和桥面积水看出雨刚停。

![红色信号站的来路、磨亮的扶手、从檐下回望的湿木桥](../../media/walk.webp)

这是给美术的[三张概念图](../../media/)。看左图与右图，桥的弯曲程度和接头间距未必一致。搭建时先定一条共享的桥面中线和一套栏杆尺寸。分镜可以换，脚下这座桥要接得上。

## 远看先读形

把图缩到手机宽度，暂时去色。黄雨衣、亮门洞、屋顶喇叭，谁先被看见？若要让人往前走，试着只压低门边窗户的亮度。用旗面和斜雨交代风向，沿水流安排漂浮的泡沫。

- **构图**　[Cheishiru 的绘画示范](https://tips.clip-studio.com/zh-tw/articles/7716)把颜色反转后，塔仍抢眼。试改主体**旁边**的明度。[Blender Studio 的道具设计](https://studio.blender.org/blog/modeling-stylised-assets-on-pet-projects/)让小件顺着驾驶舱的弧线排列。把这个想法用在屋脊、斜撑和天线上，留一处变化打破重复。
- **空间**　[《DOGWALK》](https://studio.blender.org/blog/dogwalk-assembling-the-world/)手摆主要树石，用小路提示方向。先让人沿桥走到门口，再铺草与碎石。总览定布局，剖面定局部净空。把相机放到眼高，从拐角、门槛和回程分别看路标。碰撞测试检验通行，画面要告诉人往哪走。

## 走近再读材料

固定机位、曝光和显示变换。让一块长亮板的倒影扫过扶手，观察线条在哪里断、变宽、起伏。每次只试一种改法。

| 想看到什么 | 优先改什么 | 怎么验 |
| --- | --- | --- |
| 扣件压住钢管，手指能绕过去 | 外轮廓、厚度、接缝和倒角用几何 | 斜看剪影，侧量净空 |
| 漆皮有细小起伏 | 高度驱动凹凸，或按真实尺度铺切线空间法线 | 掠射光下开关一次，回读后对准同一 UV 和切线方向 |
| 常握处的反光更窄 | 先试局部降低粗糙度。完好漆层和氧化物按非金属处理，露出金属的部分单独标 | 看高光宽度、颜色和脱漆边界是否各有理由 |
| 下沿挂水，上沿映出窗光 | 挂出轮廓的水珠建模。将水膜限制在受雨处，窗外留一片冷天 | 横移镜头，水痕留在表面，倒影随视角移动 |

试试[同一颗螺母的四张实渲](../../examples/signal/#一颗黄铜螺母三种改法)。只关条形灯，旁边的钢垫圈也变暗了。若只改黄铜，先看垫圈是否基本保持原样。图像能指出变化在哪里。要分辨是网格、凹凸还是法线贴图造成的，还要回到[工程](../../examples/signal/surface.py)检查。

均匀的涂层可以用常量。需要空间变化时再选程序纹理、手绘遮罩或烘焙贴图。参考 [The CG Essentials 的法线与置换演示简介](https://www.youtube.com/watch?v=4OXiRRGP4gU)、[Blender 法线节点](https://docs.blender.org/manual/en/5.2/render/shader_nodes/displacement/normal_map.html)和[搪瓷门牌实测](../../examples/enamel/)。

## 进门再回头

先确定主光把阴影投到哪儿，再用天空、地面反弹和窗内灯光找回暗部层次。比较开关补光时檐下和露天的差别。沿坡度找积水和滴落点，近栏保留对比，远崖收窄明暗范围。最后才试景深、辉光与调色，回放门框穿过画面的几帧。

- [原视频 03:38](https://www.bilibili.com/video/BV1HSSszSEeg/?t=218)把遮蔽和湿地倒影放在一起演示。试着把两项拆开。再对照 [Polyfjord 的 04:04 章节](https://www.youtube.com/watch?v=si7UAgvBd4Y&t=244s)，从阴影位置倒推灯位。[考拉 OK 的访谈](https://www.bilibili.com/opus/842904275489128465)也提到，场景里只有少数灯决定主要明暗。
- [葦沢かもめ的水没都市](https://note.com/ashizawakamome/n/n4fb8a64ec15d)给 12 个机位中的 7 个加了镜头专用光。固定镜头可以这样做。允许游走时，多插一个过渡机位，检查亮度跳变。另看[固定机位手绘全景](https://note.com/ibuta/n/nca8b784a3887)，横移时近景需要视差。
- [Linco 的绘画示范](https://tips.clip-studio.com/zh-tw/articles/3051)把近景从雾里分离。[Polycount 的庭院讨论](https://forums.polycount.com/t/critique-my-game-environment-please/181472)里，作者试了关闭草影，仍对结果有疑问。先固定光照检查草根与地色，再单独开关投影，保留体积和接地感更好的版本。

## 哪些成本可以省？

**先保住一个画面特征。** [信号喇叭实验](../../examples/signal/)把卷边偏差量成像素。远景可以减少圆周分段，近景仍保留真实卷边。走动时另看高光跳动，[镜面抗锯齿研究](https://research.nvidia.com/publication/2016-06_filtering-distributions-normals-shading-antialiasing)解释了曲面高光的不稳定性。[UE 的复合纹理](https://dev.epicgames.com/documentation/unreal-engine/composite-texture?application_version=4.27)给出一种按法线变化调整粗糙度的处理方法。

**再找实测瓶颈。** 用同一设备、分辨率和路线录下最慢一段，逐项比较。只有在画面保住且目标指标改善时才保留改动。

| 观察 | 先试一次 | 一起回看的地方 |
| --- | --- | --- |
| CPU 提交绘制耗时长 | 按桥段实例化重复的栏杆 | 转角处能否剔除看不见的整段 |
| GPU 在雨雾中耗时长 | 缩小透明层重叠面积，或降低远处体积采样 | 逆光轮廓、雾边跳动 |
| 贴图占用大 | 按最近可见尺度分配分辨率，合并采样条件相同的遮罩 | 近看标牌，远看法线闪烁 |
| 离线渲染慢 | 试自适应采样，保留一帧高采样对照 | 降噪后漆皮、细线和暗面是否还在 |

[Unity 目标机采样](https://docs.unity3d.com/cn/6000.0/Manual/profiling-target-device.html) · [Unreal 的 stat unit](https://dev.epicgames.com/documentation/unreal-engine/stat-commands-in-unreal-engine?application_version=5.9) · [Cycles 采样](https://docs.blender.org/manual/en/5.0/render/cycles/render_settings/sampling.html) · [交付与性能记录](delivery.md)

## Agent 下一次应该看哪里？

同一场雨，湿痕贴住木板，倒影随视角移动，飞溅的水滴离开表面后继续下落。先问哪一种运动出了问题，再查[拉力赛的 12 项对照](rally.md)。

给复核者一个问题，比如「从桥下看，卷边还有厚度吗？」只给任务、参考和未标版本的图片。让它指出哪一处值得改、怎么复测。主 Agent 确认后改副本，重拍原机位和一个新角度，检查已认可的部分有没有退步。[短提示词](../prompt-cards.md)

- [X 案例索引](../research/xvoices.md)里的 Ogive 手表，以[作者公开的工程](https://github.com/Sam1983Aing/ogive-watch-film)为准。作者分轮改外观与结构，第二轮同时改了多项，无法单独归因给某种灯或某个模型。
- [AHa-3D 表 5](https://arxiv.org/html/2612.15487#S5.SS3)在 22 个复杂家具修复案例中，同给两帧，按物体画面占比选帧的平均几何距离为 6.79 cm，按论文候选排序取前二为 5.62 cm。这针对有视频参考的修复任务。
- [BlenderArena 表 6](https://arxiv.org/html/2612.19785#S5.SS2)在 154 道任务上开放中途看图，两组平均增益的 95% 区间均跨过零，耗时中位数分别增加 41.7% 和 63.7%。每次多出一张图，先说清它能改变哪个决定。

以上创作案例依据作者图文、访谈、论坛原帖及视频说明与章节。[原视频](../video.md)与[拉力赛](rally.md)另附画面核查。未复跑第三方工程和论文。文中的信号站练习由本项目设计。
