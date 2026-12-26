# 3D Agent Skills

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [Install](docs/install.md) · [Evaluation](docs/evaluation.md)

A compact workflow for Codex, Claude Code, Antigravity, and similar Agents to deliver editable 3D work instead of a single attractive render.

## What is included

- `skills/brief-3d` turns an idea into an executable modeling brief
- `skills/build-3d` reviews or edits geometry, materials, lighting, cameras, style, and export
- `docs/` contains evidence, failure diagnosis, workshops, and repeatable evaluation
- `examples/` contains Blender scripts, checkers, textures, GLB files, and offline comparison pages

The main Skill files stay short. Details are loaded from `references/` only when needed.

## Install

```sh
python3 install.py all
python3 install.py all --check
```

The installer writes only to user-level Skill directories. It stops when a different file already exists and preserves the original. Review the difference before using `--upgrade`.

```sh
python3 install.py codex --skill build-3d
python3 install.py claude --skill brief-3d
python3 install.py antigravity
```

## Two minimal prompts

Turn an idea into a brief

```text
Use brief-3d to turn “a rain-soaked harbor radio” into a Blender Agent brief. State the purpose, observer, scale, fixed items, unknowns, staged checks, and measurements for a run without visual tools.
```

Review an existing scene

```text
Use build-3d to review this radio. Start read-only and lock the purpose, scale, deliverables, and invariants. Inspect front, side, bottom, and an off-composition view. Report evidence for floating, intersections, clearance, reflections, and clipping. Fix one highest-impact issue, reopen the file, and verify it.
```

When Blender, the target engine, references, or runtime access are missing, list the unknowns and provide dimensions, rays, clearances, object hierarchy, and a reproduction command.

## Six working rules

1. Lock purpose, observer, scale, orientation, deliverables, and invariants first
2. Check silhouette, negative space, contact, clearance, and a second view first
3. Give details a manufacturing or use reason, and vary normal, roughness, and metalness where the surface changes
4. Make a baseline, change one variable at a time, and separate lighting, reflections, post effects, and weather
5. Verify delivery dimensions, an off-composition view, file reopening, and target-tool import
6. Separate observations, hypotheses, design decisions, and unmeasured items

## Start here

- [Video analysis](docs/video.md)
- [Failure diagnosis](docs/diagnosis.md)
- [Repeatable evaluation](docs/evaluation.md)
- [Failure evidence matrix](docs/research/evidence-matrix.md)
- [Geometry, materials, lighting, and camera workshops](docs/workshop/geometry.md)
- [Model, paper, and community evidence](docs/research/benchpapers.md)
- [Bilingual prompt cards](docs/prompt-cards.md)
- [Multi-model comparison](docs/multimodel-evaluation.md)
- [Real public runs and evidence boundary](docs/research/real-runs.md)
- [Cross-task, cross-model report](docs/cross-task-evaluation.md)
- [Install paths](docs/install.md)

## Reproducible examples

- [`examples/radio`](examples/radio) original rain-soaked harbor radio with geometry and camera signatures
- [`examples/enamel`](examples/enamel) chipped blue enamel plate with color, ORM, tangent-normal, and GLB checks
- [`examples/calibration`](examples/calibration) three renders checking focal length, camera offset, and sRGB encoding
- [`examples/failures`](examples/failures) three deterministic failures without Blender
- [`examples/export-audit`](examples/export-audit) clean-process GLB readback checks
- [`examples/evaluation`](examples/evaluation) one failure record for the six evaluation cards
- [`examples/blender-failures`](examples/blender-failures) eight real Blender failure and repair paths
- [`examples/blender-tasks/desk-lamp`](examples/blender-tasks/desk-lamp) repeatable edit, PBR, lighting, and GLB readback task
- [`examples/blender-tasks/camera-lighting`](examples/blender-tasks/camera-lighting) multi-camera, warm/cool light, and GLB readback task

These are verification exercises, not manufacturing or safety certification. The enamel GLB passes Khronos glTF Validator with zero errors, and public PNG metadata has been scrubbed.

## Evidence boundary

Official material, papers, public run logs, community posts, and author claims are recorded separately. Public evaluations use different models, clients, tasks, budgets, and criteria, so they are not a single leaderboard. Recheck the source page before citing a version or link.

## License and contribution

Original code, Skills, docs, and examples use MIT. The repository excludes the Bilibili source video, a full line-by-line transcript, personal logs, credentials, and external assets. Submit reproducible tasks, input limits, versions, verification commands, failure cases, and evidence links in [CONTRIBUTING.md](CONTRIBUTING.md).

Current public version `v0.5.0`.
