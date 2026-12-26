# Floating prop

真实 Blender 失败样本。默认场景让把手与底座之间留下可测间隙，`--fixed` 生成接触版本。

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/scene.blend
# expected exit 1, then repair
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/scene.blend
# expected exit 0
```

检查器报告把手与底座的世界空间间隙。它检验几何接触，不能替代制造公差分析。
