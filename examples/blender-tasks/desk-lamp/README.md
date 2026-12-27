# Desk lamp · local edit and GLB handoff

> Edit a copy of the miniature lamp. Tilt Shade +25° around world Y (±2°). Connect the default 3D Noise Texture factor directly to the active Principled shader’s Roughness. Aim an enabled area light named KeyLight at Shade with at least 100 W. Preserve the four meshes, scale and camera. Save the blend and export a same-stem GLB.

Run from this directory with Blender 5.x. Give the agent only the baseline and the brief. Use `--fixed` for the reference repair.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/baseline.blend
# Expected exit 1 for angle, roughness and key light

blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --fixed --out fixed
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend fixed/fixed.blend
# Expected exit 0
```

The checker measures transforms, dimensions, box corners and bulb radius. It checks perspective, framing, lens shift and light direction. It resets Blender, imports the GLB and compares mesh names, world vertex positions rounded to 0.01 mm and triangle counts. Use `--glb PATH` for a different filename or `--expect baseline` to check the starting scene. Procedural shading is checked only in Blender. Appearance, baked textures and topology equivalence remain unverified.
