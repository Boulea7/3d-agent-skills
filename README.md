# [![3D Agent Skills](media/banner.webp)](media/)

中文 · [English](README.en.md) · [日本語](README.ja.md) · [文档](docs/README.md) · [版本](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

两个独立的 3D Skill，适用于 Codex、Claude Code、Antigravity 和 VS Code Copilot。

**[brief-3d](skills/brief-3d/SKILL.md)**　把“雨后的海岸信号站”写成 Blender 提示词。告诉我从桥头、扶手旁和门内各看什么。

**[build-3d](skills/build-3d/SKILL.md)**　按提示词做可编辑工程。远看认得出屋顶喇叭，近看卷边映着天光。简化后重拍同一镜头。

## 安装

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex
python3 install.py codex --check
```

也可[下载精简包](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/3d-agent-skills-lite.zip)，解压后运行最后两行。把 `codex` 换成 `claude`、`antigravity`、`copilot` 或 `all` 选择客户端。[项目安装与升级](docs/install.md)

## 喇叭口需要多少段？

| 远景 · 32 段 | 近景 · 64 段 |
| :---: | :---: |
| ![信号站的屋顶、天线和喇叭](examples/signal/far-32.webp) | ![黄铜卷边、氧化痕迹和红色支架](examples/signal/near-64.webp) |

两张都是 Blender 实渲。把近景喇叭口也降到 [32 段](examples/signal/near-32.webp)，卷边偏差会从 0.32 增至 1.28 像素。[下载离线对照页](https://github.com/Boulea7/3d-agent-skills/releases/latest/download/signal-station.html)，切换距离、法线、粗糙度和灯光，或[自己渲染](examples/signal/)。

- **提高画面质量**　[从分镜到性能](docs/workshop/quality.md) · [布光对照](examples/radio/) · [短提示词](docs/prompt-cards.md)
- **核对来源**　[原视频](docs/video.md) · [模型与论文](docs/research/models.md) · [社区讨论](docs/research/community.md)
- **比较模型**　[多任务评测](docs/cross-task-evaluation.md) · [五条公开记录](docs/research/real-runs.md) · [本地验证](CONTRIBUTING.md)

公开记录仅覆盖一题，未核验可编辑工程。跨任务示例使用合成数据。
