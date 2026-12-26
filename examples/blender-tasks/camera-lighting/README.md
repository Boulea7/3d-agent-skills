# Camera and lighting evaluation task

This task catches the common flat-preview failure where an Agent changes geometry but leaves a wide lens and zero-energy lighting. It checks a 50 mm camera, a warm directional key, a cool fill, and a clean GLB readback.

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/baseline.blend --expect fixed
# expected exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend --expect fixed
# expected exit 0
```

The baseline deliberately uses a 24 mm lens and zero-energy lights. The fixed scene uses a 50 mm lens, 900 W warm key, 250 W cool fill, and a separate GLB import check. This measures scene wiring and delivery evidence. It does not judge artistic taste or final render quality.

A useful Agent instruction is

```text
Use the baseline camera-lighting task. Keep the subject and camera target, change the lens to 50 mm, add a warm directional key and a cool fill with measurable energy, reopen the blend in a clean process, import the GLB, and report every measured value plus any unknown visual judgment.
```
