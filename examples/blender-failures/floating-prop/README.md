# Floating prop

真实 Blender 失败样本。默认场景让把手与底座之间留下可测间隙，`--fixed` 生成接触版本。

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/scene.blend
# expected exit 1, then repair
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --fixed --out fixed
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend fixed/scene.blend
# expected exit 0
```

对本例两个轴对齐长方体，检查器要求 X、Y 方向都有重叠，底座顶面与把手底面的间隙或穿入量不超过 0.01 m。初始间隙为 0.5 m。
