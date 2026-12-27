# Constant PBR failure

The baseline lacks roughness and normal links on the panel. The repaired scene connects a noise ramp and bump node. This fixture checks wiring only.

Run with Blender 5.x

    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/bad.blend
    # expected FAIL roughness_is_constant, normal_link_missing
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P build.py -- --out out --fixed
    blender -b --factory-startup --disable-autoexec --python-exit-code 2 -P check.py -- --blend out/fixed.blend
    # expected PASS

Repair prompt

    Keep the geometry fixed. Replace constant roughness with a driven texture and connect a bounded bump or normal signal. Reopen the saved Blender file and report the two node links on the active shader.
