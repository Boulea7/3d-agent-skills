# [![3D Agent Skills](media/banner.webp)](media/)

[中文](README.md) · English · [日本語](README.ja.md) · [Docs](docs/README.md) · [Releases](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

Two independent 3D skills for Codex, Claude Code, Antigravity and VS Code Copilot.

**[brief-3d](skills/brief-3d/SKILL.md)**　Write a Blender prompt for a coastal station after rain. What stands out from the bridge, beside the railing and inside the doorway?

**[build-3d](skills/build-3d/SKILL.md)**　Build an editable scene from that brief. Make the roof horn recognizable at a distance and its rolled rim catch skylight up close. Repeat the shot after simplifying.

## Install

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex
python3 install.py codex --check
```

Or [download the lite ZIP](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/3d-agent-skills-lite.zip), extract it and run the last two commands inside. Replace `codex` with `claude`, `antigravity`, `copilot` or `all`. [Project installs and upgrades](docs/install.md)

## How round should the horn be?

| Station · 32 segments | Close-up · 64 segments |
| :---: | :---: |
| ![Roof, aerial and signal horn](examples/signal/far-32.webp) | ![Brass rim, oxidation and red bracket](examples/signal/near-64.webp) |

Both images are Blender renders. Drop the close-up to [32 segments](examples/signal/near-32.webp) and rim error rises from 0.32 to 1.28 pixels. [Download the offline viewer](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/signal-station.html) to compare distance, bump, roughness and light, or [render the shots yourself](examples/signal/).

- **Art direction**　[From storyboard to frame budget](docs/workshop/quality.md) · [Lighting comparison](examples/radio/) · [Prompt cards](docs/prompt-cards.md)
- **Sources**　[Original video notes](docs/video.md) · [Models and papers](docs/research/models.md) · [Community](docs/research/community.md)
- **Evaluation**　[Cross-task reports](docs/cross-task-evaluation.md) · [Five public runs](docs/research/real-runs.md) · [Local checks](CONTRIBUTING.md)

The public runs cover one task. Editable files were not verified. The cross-task example uses synthetic data. Most notes are in Chinese.
