# Unapplied scale failure

The baseline has non-unit object scale. Apply it while preserving dimensions of 4 × 1 × 2 scene units. This check runs in Blender before export.

Run with Blender 5.x

    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/bad.blend
    # expected FAIL unapplied_scale
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out --fixed
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/fixed.blend
    # expected PASS

Repair prompt

    Before export, reopen the scene in a clean process. Apply transforms, measure the object dimensions in scene units, and only then export. Report scale, dimensions, and the exact readback command.
