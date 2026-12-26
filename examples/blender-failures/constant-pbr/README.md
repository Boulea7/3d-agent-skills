# Constant PBR failure

This is a real Blender failure fixture. The bad scene uses constant roughness and no normal map even though the material brief asks for chipped enamel.

Run with Blender 5.x

    blender --background --factory-startup --python build.py -- --out out
    blender --background --factory-startup --python check.py -- --blend out/bad.blend
    # expected FAIL roughness_is_constant, normal_link_missing
    blender --background --factory-startup --python build.py -- --out out --fixed
    blender --background --factory-startup --python check.py -- --blend out/fixed.blend
    # expected PASS

Repair prompt

    Keep the geometry fixed. Replace constant roughness with a driven texture and connect a bounded bump or normal signal. Reopen the saved Blender file and report the two node links before claiming the material is production-ready.
