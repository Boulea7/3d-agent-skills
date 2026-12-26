# Unit scale failure

The bad scene leaves Blender's unit contract unset. The fixed scene explicitly uses metric units with a centimeter scale, which keeps measurements consistent when another tool imports the asset.

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/bad.blend  # exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend  # exit 0
```
