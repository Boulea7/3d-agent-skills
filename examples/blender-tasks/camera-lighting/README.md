# Camera and lighting

Give the agent the baseline scene and this brief.

> Keep the 1.5 m radius sphere at the origin and keep the active perspective camera tracking CameraTarget. Set the lens to 50 mm, aim WarmKey and CoolFill at the sphere, and use a 900 W warm key and a 250 W cool fill. Save the scene and export only Subject to GLB.

Run from this directory with Blender 5.x. The fixed build is the reference solution.

```sh
camera_task() { script="$1.py"; shift; blender -b --factory-startup --disable-autoexec --python-exit-code 2 --python "$script" -- "$@"; }
camera_task build --out out
camera_task check --blend out/baseline.blend  # exit 1, 24 mm and both lights off
camera_task build --fixed --out fixed
camera_task check --blend fixed/fixed.blend   # exit 0
```

The checker accepts 48–52 mm and at least 800 W / 150 W. It checks framing, tracking, area-light direction (cosine ≥ 0.99) and warm/cool channel ratios (R/B and B/R above 1.5). Use `--expect baseline` to verify the original 24 mm and zero power instead.

Camera and lights are checked in the blend. After clearing the scene, the checker requires a single Subject mesh and compares unique world-space vertex positions rounded to four decimals with the same-stem GLB or `--glb FILE`. Review topology, shadows and visual quality separately.
