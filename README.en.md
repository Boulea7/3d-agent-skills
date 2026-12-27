# 3D Agent Skills

[中文](README.md) · English · [日本語](README.ja.md)　|　[Install](docs/install.md) · [Docs](docs/README.md) · [Releases](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

Two Markdown skills for Codex, Claude Code and Antigravity. Turn an idea into a brief, build an editable 3D scene and verify what survived export. Install either skill on its own.

| Uniform environment | Warm and cool directional lighting |
| :---: | :---: |
| ![Harbor radio under a white environment](examples/radio/10.png) | ![The same radio with highlights on the handle and wet stone](examples/radio/11.png) |

Look at the rim of the handle and the reflections on the stone. Only the lighting changes. Geometry, materials, camera and exposure stay fixed. [Rebuild in Blender](examples/radio/) · [Rear view](examples/radio/rear.png)

Open `examples/radio/index.html` locally to compare the renders with a slider.

## Install

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex --dry-run
python3 install.py codex
python3 install.py codex --check
```

Replace `codex` with `claude`, `antigravity` or `all`. Use `--project /path/to/project` for a project or `--skill build-3d` for one skill.

The installer uses the Python 3 standard library and stops on conflicts. Blender examples require Blender 5.x. [Upgrade guide](docs/install.md)

## Try it

**[brief-3d](skills/brief-3d/SKILL.md) · Write a prompt**

> Turn “a harbor radio after rain” into a Blender brief. Keep the orange handle. Label assumed dimensions. Pair each step with a check and a repair. Return only the prompt.

**[build-3d](skills/build-3d/SKILL.md) · Build, edit or review**

> Build the radio from the brief. Measure handle clearance from the side and check rear seams. Reopen the editable scene and report the evidence, measurements and anything left untested.

## Explore

| Goal | Start here |
| --- | --- |
| Diagnose a bad render | [Prompt cards](docs/prompt-cards.md) · [Diagnosis](skills/build-3d/references/diagnosis.md) · [8 Blender failure cases](examples/blender-failures/) |
| Test materials and delivery | [Enamel plate](examples/enamel/) · [Camera calibration](examples/calibration/) · [GLB handoff](examples/export-audit/) |
| Compare models | [Cross-task reports](docs/cross-task-evaluation.md) · [Desk lamp](examples/blender-tasks/desk-lamp/) · [Camera and lighting](examples/blender-tasks/camera-lighting/) |
| Check sources | [Video notes](docs/video.md) · [Benchmarks](docs/research/models.md) · [Five public runs](docs/research/real-runs-report.md) |

The five public runs cover one task. Editable files were not verified. The multi-task example uses synthetic data. Most research notes are in Chinese. [Local tests and contributions](CONTRIBUTING.md)
