# Desk lamp evaluation task

This is a small, repeatable Blender task for an Agent run. The same build script creates an intentionally incomplete baseline and a repaired candidate.

The task checks four delivery claims

- a local edit changes the shade angle to 25 degrees while preserving the object
- roughness is driven by a node instead of a constant value
- a directional key light has measurable energy
- the saved scene can be reopened and its GLB can be handed to a clean process

Run it with Blender 5.x

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/baseline.blend --expect fixed
# expected exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend --glb fixed/fixed.glb --expect fixed
# expected exit 0
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend --expect baseline
# expected exit 1 because the baseline invariant is deliberately different
```

The generated `fixed.glb` is the handoff artifact. Reimport it in a separate Blender process with the export-audit checker before claiming delivery. This task measures hard checks only. It does not score visual taste or manufacturing readiness.

A useful Agent instruction is

```text
Build the desk lamp task from the baseline. Change only the shade angle, the material node graph, and the key light. Save a baseline before editing, reopen the repaired blend in a clean process, and report measured angle, node links, light energy, object names, and the GLB readback command.
```
