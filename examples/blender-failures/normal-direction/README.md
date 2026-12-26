# Blender failure · inward normal

This is a real Blender 5.x fixture. One cube face is flipped, so a beauty render can still look plausible while backface culling, baking, and export behave incorrectly.

Run it in clean background processes

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/bad.blend
# exit 1 is expected
blender --background --factory-startup --python repair.py -- --blend out/bad.blend --out out/fixed.blend
blender --background --factory-startup --python check.py -- --blend out/fixed.blend
# exit 0
```

The check uses polygon normals and face centers in object space. It does not trust a render or a material preview as evidence. The repair flips only faces whose normals point toward the mesh centroid.

Useful Agent prompt

```text
Open the saved Blender file in a clean process. Check every mesh polygon normal against its face center and the object centroid. Report inward faces by object and polygon index. Repair only the offending faces, save a new file, reopen it, and rerun the check. Do not claim success from a beauty render.
```
