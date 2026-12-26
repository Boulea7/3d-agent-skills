# Camera clipping failure

The bad scene places the target beyond the active camera's far clip plane. This catches a render that looks empty or loses an important object even though the object exists in the file.

```sh
blender --background --factory-startup --python build.py -- --out out
blender --background --factory-startup --python check.py -- --blend out/bad.blend  # exit 1
blender --background --factory-startup --python build.py -- --fixed --out fixed
blender --background --factory-startup --python check.py -- --blend fixed/fixed.blend  # exit 0
```
