# Blender failure · inward normal

This is a real Blender 5.x fixture. One cube face is flipped, so a beauty render can still look plausible while backface culling, baking, and export behave incorrectly.

Run it in clean background processes

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/bad.blend
# exit 1 is expected
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P repair.py -- --blend out/bad.blend --out out/fixed.blend
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/fixed.blend
# exit 0
```

This test uses face normals relative to the center of a convex cube. Do not apply its centroid rule to concave meshes.

Useful Agent prompt

```text
Open the saved Blender file in a clean process. Check every mesh polygon normal against its face center and the object centroid. Report inward faces by object and polygon index. Repair only the offending faces, save a new file, reopen it, and rerun the check. Do not claim success from a beauty render.
```
