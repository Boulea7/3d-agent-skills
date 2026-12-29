# 把「再真实一点」写成能看出差别的一次修改

> 跟拍越野车驶过水坑。锁住车速、路线和曝光，只改溅水时机。前后轮分别触水时才开始喷溅，各自离水后停发，空中的水滴继续下落。对照入水前、涉水中和驶离后的同一组帧。

这条提示词只用了一个效果。假如问题是车开走后泥点还悬在原地，就先查泥点该跟着谁走。**路上的车辙留在路面，附着的泥点跟着车身，甩出去的泥滴独立飞行，水里的倒影随视角变化。** 先分清这几种运动，再挑工具。

## 从现象选一项

[料到Ai 的拉力赛演示](https://www.bilibili.com/video/BV1UM2czUEsv/)在 [00:50](https://www.bilibili.com/video/BV1UM2czUEsv/?t=50) 列出 12 个词。下表左列按画面字幕定位，右两列是将它们用于 3D 工程的建议。实测时锁住无关参数，每轮只动一项。

| 回看 | 想解决什么 | 改动与复测 |
| --- | --- | --- |
| [00:09](https://www.bilibili.com/video/BV1UM2czUEsv/?t=9) 程序化噪声 | 泥地像整块色纸 | 按土块大小调噪声尺度，限制在裸土。移动镜头，看纹理是否贴住地面。 |
| [00:13](https://www.bilibili.com/video/BV1UM2czUEsv/?t=13) 法线贴图 | 浅胎纹看不清 | 让光斜扫表面，检查凹凸方向。影响轮廓和接地的深车辙用[几何或真实位移](https://docs.blender.org/manual/en/5.0/render/materials/components/displacement.html)，另核对碰撞面。 |
| [00:16](https://www.bilibili.com/video/BV1UM2czUEsv/?t=16) 粗糙度贴图 | 干土和水膜一样亮 | 只改湿区的[粗糙度](https://docs.blender.org/manual/en/5.0/render/shader_nodes/shader/principled.html)，比较同一光源的高光宽度，干区留作对照。 |
| [00:19](https://www.bilibili.com/video/BV1UM2czUEsv/?t=19) 环境光遮蔽 | 车底发飘 | 先看轮胎接地和投影。单独切换 [AO](https://docs.blender.org/manual/en/5.0/render/shader_nodes/input/ao.html)，检查轮拱和底盘附近，避免把间隙涂黑。 |
| [00:23](https://www.bilibili.com/video/BV1UM2czUEsv/?t=23) 环境光照 | 车顶和侧面难分 | 转动有方向的天空环境，观察车漆里亮带的位置，保持曝光不变。 |
| [00:27](https://www.bilibili.com/video/BV1UM2czUEsv/?t=27) 柔和阴影 | 树影像贴纸 | 改变光源在物体处的张角，比较贴地处与离地枝叶投影的边缘。 |
| [00:31](https://www.bilibili.com/video/BV1UM2czUEsv/?t=31) 平面反射 | 水坑里的车影粘在地上 | 平静水面可试[平面反射](https://dev.epicgames.com/documentation/unreal-engine/planar-reflections-in-unreal-engine?application_version=5.9)。横移机位，检查倒影相对岸边的位移，再测帧时间。 |
| [00:34](https://www.bilibili.com/video/BV1UM2czUEsv/?t=34) 泥浆遮罩 | 整辆车一样脏 | 沿轮胎甩泥的方向限制覆盖范围。车身转弯，干掉的泥点仍应贴在原来的漆面上。 |
| [00:36](https://www.bilibili.com/video/BV1UM2czUEsv/?t=36) 粒子系统 | 车辆驶离，水坑还在喷 | 用每个轮胎与水面的接触驱动发射。按开头的三个时刻复测。 |
| [00:39](https://www.bilibili.com/video/BV1UM2czUEsv/?t=39) 体积光 | 林间光束没有来处 | 在薄雾中遮住一处透光缝，看对应的光束是否随之消失。 |
| [00:44](https://www.bilibili.com/video/BV1UM2czUEsv/?t=44) 运动模糊 | 跟拍缺少速度感 | 固定车速和相机轨迹，改变[快门时长](https://docs.blender.org/manual/en/5.0/render/cycles/render_settings/motion_blur.html)。近处路面出现拖影，跟住的车标仍清楚。 |
| [00:47](https://www.bilibili.com/video/BV1UM2czUEsv/?t=47) 电影调色 | 主体和背景挤在同一灰度 | 最后单独切换调色。缩小看车身能否读清，放大看轮拱暗部还有没有层次。 |

从 [00:08](https://www.bilibili.com/video/BV1UM2czUEsv/?t=8) 看到 00:10，泥地和路旁的树形都变了。仅靠这次切换，无法单独判断噪声的贡献。本文核对了公开画面与字幕，未取得作者工程。需要可复查的对照时，试试[同一颗螺母，只改凹凸、粗糙度或灯光](../../examples/signal/#一颗黄铜螺母三种改法)。

[提示词卡](../prompt-cards.md) · [从分镜到性能](quality.md)
