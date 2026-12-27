# GLB handoff check

The grip is 80 mm long. Two 2.8 mm caps meet it at Z = ±40 mm. The full handle measures **29.6 × 29.6 × 85.6 mm** after import.

Run from this directory with Blender 5.x. Check the bundled [GLB](out/asset.glb), then build a fresh copy and run the same check.

```sh
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out replay
blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --glb replay/asset.glb
```

Ask the agent to measure **world-space** bounds after import. A unit label in Blender alone cannot establish the delivered size. The check also covers object and material names, unit scale, unused vertices and degenerate faces. Contact here means matching axial extents for these coaxial parts.
