# 3D Agent Skills

中文 · [English](README.en.md) · [日本語](README.ja.md)　|　[安装](docs/install.md) · [文档](docs/README.md) · [版本](https://github.com/Boulea7/3d-agent-skills/releases) · [MIT](LICENSE)

让 Codex、Claude Code 和 Antigravity 把一句想法变成可编辑、可复查的 3D 工程。两个独立的 Markdown Skill，按需安装。

| 均匀环境光 | 冷暖定向布光 |
| :---: | :---: |
| ![白色环境光下的港口收音机](examples/radio/10.png) | ![同一台收音机在定向布光下的反射与阴影](examples/radio/11.png) |

看提手的亮边和湿石上的反光。两张图只改了布光，几何、材质、相机和曝光相同。[复现这组 Blender 实验](examples/radio/) · [查看背面](examples/radio/rear.png)

下载源码后，打开 `examples/radio/index.html` 可离线拖动对比。

## 安装

```sh
git clone https://github.com/Boulea7/3d-agent-skills.git
cd 3d-agent-skills
python3 install.py codex --dry-run
python3 install.py codex
python3 install.py codex --check
```

可将 `codex` 换成 `claude`、`antigravity` 或 `all`。加 `--project 项目路径` 限定工程，加 `--skill build-3d` 只装一个。

安装只用 Python 3 标准库，遇到同名冲突会停止。复现 Blender 示例需要 5.x。[安装与升级](docs/install.md)

## 直接试用

**[brief-3d](skills/brief-3d/SKILL.md) · 只写提示词**

> 把“雨后港口的收音机”写成给 Blender Agent 的任务书。保留橙色提手，标出猜测的尺寸。每一步给一个检查和失败后的修法。只返回提示词。

**[build-3d](skills/build-3d/SKILL.md) · 建模、修改或复核**

> 按任务书建模。先从侧面量提手净空，再用后视图检查接缝。保存可编辑工程，重开后报告实测值、证据和没测的部分。

## 继续探索

| 想做什么 | 从哪开始 |
| --- | --- |
| 排查塑料感、漂浮和背面缺失 | [提示词卡](docs/prompt-cards.md) · [故障诊断](docs/diagnosis.md) · [8 组 Blender 失败样本](examples/blender-failures/) |
| 重跑材质、镜头和交付实验 | [搪瓷门牌](examples/enamel/) · [焦距对照](examples/calibration/) · [GLB 回读](examples/export-audit/) |
| 比较模型 | [评测方法](docs/evaluation.md) · [桌灯](examples/blender-tasks/desk-lamp/) · [相机与灯光](examples/blender-tasks/camera-lighting/) |
| 查原始证据 | [视频核查](docs/video.md) · [模型与论文](docs/research/models.md) · [五条公开运行记录](docs/research/real-runs.md) |

公开记录只覆盖一道题，未验证可编辑工程。跨任务示例使用合成数据。[本地验收与贡献](CONTRIBUTING.md)
