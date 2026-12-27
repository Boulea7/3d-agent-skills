#!/usr/bin/env python3
"""Replay the Blender examples in isolated, disposable directories."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
FAILURES = {
    "floating-prop": ("floating_handle gap=0.500m",),
    "camera-only": ("missing_rear_camera", "cable_not_rendered"),
    "constant-pbr": ("roughness_is_constant", "normal_link_missing"),
    "scale-export": ("unapplied_scale=",),
    "normal-direction": ("inward_normals=[0]",),
    "camera-occlusion": ("target_clipped",),
    "texture-paths": ("base_color_texture_missing",),
    "unit-mismatch": (
        "scale_length=1,expected=0.01",
        "dimensions_mm=(2000.0",
    ),
}
TASKS = {
    "desk-lamp": (
        "shade_angle=0.00",
        "roughness_not_linked",
        "directional_key_missing",
    ),
    "camera-lighting": (
        "camera_lens=24.0",
        "warm_key_energy=0.0",
        "cool_fill_energy=0.0",
    ),
}


def run(folder, script, *args, fails=(), expect=()):
    cmd = [
        "blender",
        "-b",
        "--factory-startup",
        "--disable-autoexec",
        "-t",
        "2",
        "--python-exit-code",
        "2",
        "-P",
        script + ".py",
        "--",
        *args,
    ]
    proc = subprocess.run(
        cmd,
        cwd=folder,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=3600,
    )
    markers = ("FAIL", *fails) if fails else expect
    if (
        proc.returncode != int(bool(fails))
        or "Traceback (" in proc.stdout
        or any(m not in proc.stdout for m in markers)
    ):
        raise SystemExit(
            f"{folder.name} {script} {args} exited {proc.returncode}, expected {markers}\n{proc.stdout}"
        )
    for line in proc.stdout.splitlines():
        if line.startswith(("PASS", "FAIL")):
            print(f"  {'expected ' if fails else ''}{line}", flush=True)


def replay(folder):
    task = folder.name in TASKS
    scene = folder.name in ("camera-only", "floating-prop")
    bad = "out/baseline.blend" if task else "out/bad.blend"
    if scene:
        bad = "out/scene.blend"
    fixed = "fixed/scene.blend" if scene else "fixed/fixed.blend"
    run(folder, "build", "--out", "out")
    signals = (TASKS if task else FAILURES)[folder.name]
    run(folder, "check", "--blend", bad, fails=signals)
    if folder.name == "camera-occlusion":
        run(folder, "build", "--occluded")
        run(
            folder, "check", "--blend", "out/occluded.blend", fails=("target_occluded",)
        )
    if folder.name == "normal-direction":
        run(folder, "repair", "--blend", bad, "--out", fixed)
    else:
        run(folder, "build", "--out", "fixed", "--fixed")
    if task:
        evidence = ("PASS", "'glb_checked': True")
        run(folder, "check", "--blend", bad, "--expect", "baseline", expect=evidence)
        run(
            folder,
            "check",
            "--blend",
            fixed,
            "--glb",
            "missing.glb",
            fails=("missing_glb",),
        )
        if folder.name == "desk-lamp":
            # Same parts and dimensions but the old GLB still has a level shade.
            run(
                folder,
                "check",
                "--blend",
                fixed,
                "--glb",
                "out/baseline.glb",
                fails=("glb_geometry_mismatch",),
            )
    else:
        evidence = ("PASS",)
    run(folder, "check", "--blend", fixed, expect=evidence)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--renders",
        action="store_true",
        help="also render the full radio, enamel preview and gray cards",
    )
    args = parser.parse_args()
    if not shutil.which("blender"):
        parser.error("Blender 5.x must be on PATH")
    with tempfile.TemporaryDirectory(prefix="3d-replay-") as tmp:

        def copy(folder):
            print(folder.name, flush=True)
            dest = Path(tmp) / folder.name
            dest.mkdir()
            for script in folder.glob("*.py"):
                shutil.copyfile(script, dest / script.name)
            return dest

        for name in (*FAILURES, *TASKS):
            group = "blender-tasks" if name in TASKS else "blender-failures"
            replay(copy(EXAMPLES / group / name))
        # An unrelated but valid GLB must fail even when the editable scene passes.
        for name, other, defect in (
            ("desk-lamp", "camera-lighting", "glb_geometry_mismatch"),
            ("camera-lighting", "desk-lamp", "glb_subject_changed"),
        ):
            run(
                Path(tmp) / name,
                "check",
                "--blend",
                "fixed/fixed.blend",
                "--glb",
                Path(tmp) / other / "fixed/fixed.glb",
                fails=(defect,),
            )
        for name, asset in [("enamel", "plate.glb"), ("export-audit", "asset.glb")]:
            folder = copy(EXAMPLES / name)
            (folder / "out").mkdir()
            shutil.copyfile(EXAMPLES / name / "out" / asset, folder / "out" / asset)
            run(folder, "check", expect=("PASS",))
            # Build in an empty output directory to rule out stale successes.
            (folder / "out").rename(folder / "published")
            run(folder, "build")
            preview = ["--preview"] if args.renders and name == "enamel" else []
            run(folder, "check", *preview, expect=("PASS",))
        if args.renders:
            run(copy(EXAMPLES / "calibration"), "cards", expect=("lens70-z2.png",))
            run(
                copy(EXAMPLES / "radio"),
                "scene",
                "--threads",
                "2",
                "--blend",
                expect=tuple(
                    f"HARBOR {view} " for view in ("00", "01", "10", "11", "rear")
                ),
            )
    print("PASS Blender replay")


if __name__ == "__main__":
    main()
