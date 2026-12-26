# Hero camera only

真实 Blender 失败样本。默认场景只有主视图逻辑，缺少后视角和可见线缆。`--fixed` 生成带后视角和线缆的版本。

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/scene.blend
# expected exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/scene.blend
# expected exit 0
```

检查器验证相机对象和线缆的渲染可见性，避免只凭主视图声称交付完成。
