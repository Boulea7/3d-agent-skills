# Texture path failure

The bad scene uses a material without a base-color texture. The fixed scene creates a tiny generated image, links it to Principled BSDF, and packs it into the blend so a clean process has no missing external path.

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/bad.blend  # exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend  # exit 0
```
