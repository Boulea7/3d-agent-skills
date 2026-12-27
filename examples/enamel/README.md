# 蓝色搪瓷门牌 07

![从 GLB 回读后渲染的门牌](out/preview.png)

在本目录执行，使用 Blender 5.3 自带的 Python 和 glTF 插件，实测版本 5.3.1。每行独立启动一个后台进程，顺序运行。

```sh
nice -n 18 blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P build.py
nice -n 18 blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P check.py
nice -n 18 blender -b --factory-startup --disable-autoexec -t 1 --python-exit-code 1 -P check.py -- --preview
```

第一行在 `out/` 生成三张 480 × 240 PNG 和自含的 `plate.glb`。第二行仅需 GLB，检查结构和内嵌图像，再清空场景回读。第三行重复验收并用 Cycles 单线程 CPU、8 采样和降噪输出 `preview.png`。重复运行会覆盖同名产物。预览中的灯光、相机与地面只在回读后添加。

## 如何核验

圆角半径 8 mm，边缘倒角 1.4 mm。正反面共用纹理，侧边复用一小段蓝漆。数字和磨损由几何函数和固定种子生成。掉漆深度只影响切线法线，轮廓不变。

下表用左下角为原点，坐标从零开始。检查程序从材质索引找到 GLB 内嵌 PNG，按原始字节抽样。底色按 sRGB 使用，另外两张按线性数据使用。ORM 的 R 固定为 255，没有绑定 AO。G 为粗糙度，B 为金属度。

|位置|底色 RGB|ORM|切线法线 RGB|
|---|---|---|---|
|裸金属 (96,110)|188,181,168|255,102,255|128,128,255|
|蓝漆 (120,120)|10,69,151|255,64,0|128,128,255|
|缺口上沿 (96,120)|188,181,168|255,102,255|128,91,250|
|缺口下沿 (96,100)|188,181,168|255,102,255|128,164,250|

法线采用 +Y 向上。缺口上沿朝下倾，下沿朝上倾，绿色通道分别小于和大于 128。导出器可能提示多个输入共用采样器。这里粗糙度与金属度来自同一张图，使用相同的采样设置。

通过时显示 `PASS (120.0, 60.0, 4.0) mm Enamel` 和三张图的色彩空间。该脚本针对本样板检查内嵌资源、路径、顶点属性、材质连接和指定像素，未覆盖其他引擎的显示效果。改动尺寸、图案或磨损后需相应调整探针。

## 可选的跨工具检查

在本目录执行 `npm ci --ignore-scripts` 和 `npm test`。首次安装需要 npm 包或本地缓存。Khronos glTF Validator 会检查门牌和[把手](../export-audit/)两份 GLB，Three.js 另行读取把手并测量世界包围盒。Three.js 以 Y 为竖轴，读数为 29.6 × 85.6 × 29.6 mm。此测试不渲染门牌。
