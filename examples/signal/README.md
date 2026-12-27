# 屋顶信号喇叭 · Signal station · 信号所

[中文](../../README.md) · [English](../../README.en.md) · [日本語](../../README.ja.md)　|　[分镜与用光](../../docs/workshop/quality.md) · [生成脚本](scene.py) · [测量记录](capture.json) · [下载 .blend](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/blender-scenes.zip)

**换到远景，哪些面可以省下来？** [下载离线对照页](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/signal-station.html)，或直接打开本目录的 `index.html`。切换近景与远景，比较卷边最上面的一小段高光。两条放大图下方那条固定为 192 段。

Open `index.html` locally. Compare the top edge at both distances. The lower strip always shows the 192-segment reference. Below the rim study, switch off the brass bump, soften the finish or turn off the strip light. Compare each change with the original.

`index.html` を手元で開き、右上で日本語を選択してください。上段は選択した分割数、下段は 192 分割の同じ箇所です。ページ下部では、真鍮の凹凸、粗さ、照明を一つずつ変えて比較できます。

| 16 段 · 近景 | 64 段 · 近景 |
| :---: | :---: |
| ![卷边顶部、左侧和底部能看出折角](near-16.webp) | ![同一盏灯下的平滑卷边](near-64.webp) |

## 两个机位，各自只改圆周分段

[横幅](../../media/)给出设计方向。实渲只搭了屋顶、喇叭和局部值班室。外壳由一条截面绕轴生成，内壁和黄铜卷边有真实厚度。漆面用程序高度扰动法线，另一层控制粗糙度。氧化色集中在接缝附近。沿屋檐往下看，玻璃后有灯、桌子和接收机。

| 分段 | 喇叭壳三角面 | 全场景三角面 | 近景偏差 px | 远景偏差 px |
| ---: | ---: | ---: | ---: | ---: |
| 16 | 1,984 | 58,592 | [5.077](near-16.webp) | [0.928](far-16.webp) |
| 32 | 3,968 | 60,576 | [1.278](near-32.webp) | [0.232](far-32.webp) |
| 64 | 7,936 | 64,544 | [0.320](near-64.webp) | [0.058](far-64.webp) |
| 192 | 23,808 | 80,416 | [0.036](near-192.webp) | [0.006](far-192.webp) |

**怎么读**　以这次的 1024 × 768 输出和自选的 0.5 px 为限，表中最省面的选择是近景 64 段、远景 32 段。只精简这一个零件，整场景减少 3,968 个三角面，约 6.1%。保持构图，把输出宽高翻倍到 2048 × 1536。重测近景，64、80、96 段分别为 **0.639、0.409、0.284 px**。这三个候选里 80 段已够。

**偏差怎么算**　把卷边最外圈的每条弦和对应理想圆弧的中点投影到相机。取这些中点到各自弦所在直线的像素距离的最大值。它度量几何采样，和网页缩放、去噪无关。它没有测光泽、遮挡或移动时的闪烁。192 段也有误差。

**成本怎么算**　统计求值后的几何，含倒角、字和线缆，按实例计数。计入镜头外的零件。原始秒数覆盖单次 Cycles 调用、去噪与 PNG 写盘，来自繁忙机器上的顺序运行，没有控温、预热和重复抽样。帧率和显存要另做[目标设备测试](../../docs/workshop/delivery.md)。

## 一颗黄铜螺母，三种改法

| 原图 · 条形灯照出右边的细纹 | 断开黄铜凹凸 · 六条边没变，倒影变平 |
| :---: | :---: |
| ![螺母上的条状反光](lit.webp) | ![去掉黄铜凹凸后的高光](smooth.webp) |
| **粗糙度固定为 0.58 · 高光摊开** | **关条形灯 · 留下原场景的反射** |
| ![粗糙黄铜的反射变宽](matte.webp) | ![螺母和钢垫圈都变暗](no-strip.webp) |

每格都和左上角比。[脚本](surface.py)锁定几何、镜头和曝光。右上只断开黄铜的凹凸，左下保留凹凸、将原有 0.14–0.45 的粗糙度分布换成常数。这一格同时改变了平均粗糙度和空间变化，无法单独证明贴图优于常数。右下恢复原材质，只关掉额外的条形灯。钢垫圈也跟着变暗，能帮助区分材质与光源的影响。

## 复现

直接打开工程包里的 `far-32.blend` 或 `near-64.blend`。实色视图用来检查形状，按 F12 看完整光照与材质。

在本目录用 Blender 5.x 后台运行，脚本会重建场景。使用新输出目录，已有同名文件会被覆盖。只依赖内置字体和节点。

```sh
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 2 -P scene.py -- \
  --out render/full --blend
blender -b --factory-startup --disable-autoexec -t 2 --python-exit-code 2 -P surface.py -- \
  --blend render/full/near-64.blend --out render/surface
```

实测 Blender 5.3.1、Cycles CPU、24 采样、种子 7、AgX。第一条输出八张 PNG、八份可编辑工程和 `measurements.json`。第二条重开近景工程，另拍四张 576 × 396 的特写。发布的 [capture.json](capture.json) 另附各张无损 WebP 的 SHA-256。

重测双倍分辨率，无需出图。

```sh
blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 2 -P scene.py -- \
  --out render/double --geometry-only --width 2048 --views near --segments 64 80 96
```

在互动项目中试着沿桥走近再后退，让两个档位互相切换。看一遍轮廓，再看高光。若轮廓已稳而高光仍跳，先查法线过滤和粗糙度。这个脚本只采集两个静态视角，动态切换留给实际引擎验证。
