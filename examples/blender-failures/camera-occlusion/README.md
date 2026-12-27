# Camera clipping and occlusion

Keep the camera and target fixed. The first scene has a 5-unit far plane. The second has adequate depth but a cube blocking the center. The repair extends the far plane to 50 and leaves the sightline open.

Run from this directory with Blender 5.x.

```sh
camera_fixture() { script="$1.py"; shift; blender -b --factory-startup --disable-autoexec --python-exit-code 2 --python "$script" -- "$@"; }
camera_fixture build
camera_fixture check --blend out/bad.blend       # exit 1, target_clipped
camera_fixture build --occluded
camera_fixture check --blend out/occluded.blend  # exit 1, target_occluded
camera_fixture build --fixed
camera_fixture check --blend out/fixed.blend     # exit 0, center_hit Target
```

The checker projects all eight bounds corners into the active perspective camera and tests camera-space depth and frame edges. One ray tests the target center in the opaque scene. Partial coverage and transparency need a render review.
