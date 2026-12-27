# Blender failure fixtures

Run `python3 tools/verify_blender.py` from the repository root with Blender 5.x on PATH. Each negative must exit 1 **and** report its expected defect. Repairs must exit 0 and print `PASS`. Unhandled Python errors exit 2.

| Case | What the checker looks for |
| --- | --- |
| [`floating-prop`](floating-prop/) | Gap, overlap or missing support under the handle |
| [`camera-only`](camera-only/) | Missing rear view or a blocked ray from that camera to the cable |
| [`constant-pbr`](constant-pbr/) | Missing roughness and normal links on the enamel panel |
| [`scale-export`](scale-export/) | Unapplied scale and dimension drift |
| [`normal-direction`](normal-direction/) | An inward face on a cube, repaired without rebuilding it |
| [`camera-occlusion`](camera-occlusion/) | Two negatives, one clipped target and one blocked sightline |
| [`texture-paths`](texture-paths/) | Missing, unpacked or unreadable base-color image |
| [`unit-mismatch`](unit-mismatch/) | A 2 m cube where the brief calls for 20 mm |

Open a case for its commands and limits. These checks cover the stated geometry and materials only. A clear center ray cannot prove that every detail is visible.
