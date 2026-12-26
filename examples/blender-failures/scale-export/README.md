# Unapplied scale failure

This fixture exposes a common export mistake. The bad Blender file has a non-unit object scale, which makes downstream dimensions depend on the importer.

Run with Blender 5.x

    blender --background --factory-startup --python build.py -- --out out
    blender --background --factory-startup --python check.py -- --blend out/bad.blend
    # expected FAIL unapplied_scale
    blender --background --factory-startup --python build.py -- --out out --fixed
    blender --background --factory-startup --python check.py -- --blend out/fixed.blend
    # expected PASS

Repair prompt

    Before export, reopen the scene in a clean process. Apply transforms, measure the object dimensions in scene units, and only then export. Report scale, dimensions, and the exact readback command.
