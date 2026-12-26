# Export audit

This tiny asset tests the handoff failures that a beauty render hides.

- object names survive GLB export
- transforms are applied and scale stays `(1, 1, 1)`
- each mesh keeps one material
- the three parts have no loose vertices or degenerate faces
- the overall dimensions stay within a known range

Run it with Blender 5.x from this directory.

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/asset.glb
```

Expected result

```text
PASS {'objects': 3, 'dimensions_cm': (11.06, 2.96, 8.0), 'mesh_sanity': True}
```

The asset is an audit fixture, not a production product model. A useful Agent instruction is

```text
After export, reopen the GLB in a clean Blender process. Check object names, dimensions, transforms, material slots, loose vertices and degenerate faces. Report the command and measured values before you claim delivery.
```
