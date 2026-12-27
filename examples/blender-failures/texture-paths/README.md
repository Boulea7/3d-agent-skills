# Texture path failure

The baseline lacks a base-color texture. The repair embeds a 2 × 2 image. After reopening, the checker follows the asset's active material from its Surface output through Principled BSDF to the image, then reads packed pixels.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/bad.blend  # exit 1
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --fixed --out fixed
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend fixed/fixed.blend  # exit 0
```
