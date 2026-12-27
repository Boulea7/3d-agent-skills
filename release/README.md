# 本地打包

1. 在干净副本运行[本地验收](../CONTRIBUTING.md)，包括 `--renders` 和两个 GLB 的跨工具检查。
2. 在仓库根目录运行 `python3 release/pack.py`。只读取已提交的 `HEAD`，结果写入 `dist/<提交号前 12 位>/`。同名文件内容不同时会停止。脚本不联网，不创建标签。
3. 进入输出目录，运行 `shasum -a 256 -c SHA256SUMS` 或 `sha256sum -c SHA256SUMS`。解压精简包，在临时项目试装并运行 `--check`。

| 文件 | 内容 |
| --- | --- |
| `3d-agent-skills-lite.zip` | 两个 Skill、安装器、[安装说明](../docs/install.md)和许可证 |
| `3d-agent-skills-source.zip` | 完整源码、文档、评测和样例 |
| `harbor-radio.html` | 内嵌五张原图的离线对照页，可单独打开 |

公开前对照[运行记录](../docs/research/real-runs.md)复核数字。两道 Blender 任务使用 v2 基线，旧记录另列。[X 中文文案](X_POST.zh.md)可配[均匀光](../examples/radio/10.png)和[定向光](../examples/radio/11.png)。
