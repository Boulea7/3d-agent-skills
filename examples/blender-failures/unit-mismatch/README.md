# Unit scale failure

Both scenes use a two-unit cube. The baseline sets 1 m per unit and produces a 2 m cube. The repaired file uses 0.01 m per unit. The checker verifies all three dimensions are 20 mm in Blender. Export scale requires separate readback.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/bad.blend  # exit 1
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --fixed --out fixed
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend fixed/fixed.blend  # exit 0
```
