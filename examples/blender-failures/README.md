# Real Blender failure fixtures

These eight fixtures run in Blender 5.x without a UI. Each has a deliberately bad file, a checker with a non-zero failure result, and a fixed build or repair path that should pass the same checker.

- `floating-prop` catches a floating and intersecting prop
- `camera-only` catches a scene that passes the hero view while the rear or bottom fails
- `constant-pbr` catches constant roughness and missing normal links
- `scale-export` catches unapplied object scale and dimension drift
- `normal-direction` catches an inward polygon normal and repairs it in object space
- `camera-occlusion` catches a target beyond the active camera clip range
- `texture-paths` catches a missing or unpacked base-color texture
- `unit-mismatch` catches an unset scene measurement contract

Run each sample from its directory. A failed bad fixture is expected, while a fixed fixture must exit 0. The commands and expected output are in each sample README. These are minimal regression fixtures, not manufacturing certification.
