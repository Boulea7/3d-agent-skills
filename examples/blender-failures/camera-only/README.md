# Hero camera only

真实 Blender 失败样本。默认场景只有主视图逻辑，缺少后视角和可见线缆。`--fixed` 生成带后视角和线缆的版本。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/scene.blend
# expected exit 1
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --fixed --out fixed
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend fixed/scene.blend
# expected exit 0
```

后视相机必须位于线缆后方。检查器验证线缆开启渲染、中心落在取景框和裁剪范围内，且从镜头到中心的第一处命中为线缆。单条射线只验证中心点。
