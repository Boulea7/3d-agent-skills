# 本地打包

1. 在干净副本运行[本地验收](../CONTRIBUTING.md)，包括 `--renders` 和两个 GLB 的跨工具检查。
2. 在仓库根目录运行 `python3 release/pack.py`。默认只读取已提交的 `HEAD`，结果写入 `dist/<提交号前 12 位>/`。同名文件内容不同时会停止。脚本不联网，不创建标签。
3. 进入输出目录，运行 `shasum -a 256 -c SHA256SUMS` 或 `sha256sum -c SHA256SUMS`。解压精简包，在临时项目试装并运行 `--check`。

| 文件 | 内容 |
| --- | --- |
| `3d-agent-skills-lite.zip` | 两个 Skill、安装器、[安装说明](../docs/install.md)和许可证 |
| `3d-agent-skills-source.zip` | 完整源码、文档、评测和样例 |
| `signal-station.html` | 八张远近景与四张黄铜特写，支持中英日三语 |
| `harbor-radio.html` | 内嵌五张原图的离线对照页，可单独打开 |
| `blender-scenes.zip` | 可选，信号站远景、喇叭近景、收音机三份可编辑工程和许可证 |

## 可选的工程附件

从干净的同一提交生成，两个输出目录均须为新目录。请把路径换成自己的工作目录。

```sh
python3 tools/verify_blender.py --renders --keep ../replay
blender -b --factory-startup --disable-autoexec --python-exit-code 2 \
  -P release/scenes.py -- --replay ../replay --out ../framed
python3 release/pack.py --scenes ../framed
```

这套包在 `dist/<提交号前 12 位>/with-scenes/` 下，校验和包含工程包。打包器从本地读取指定的三个工程，其余文件取自提交。发布前逐个重开，复查外部路径、相机和 F12 画面。Blender 重存时二进制内容可能变化。

公开前对照[运行记录](../docs/research/real-runs.md)复核数字。两道 Blender 任务使用 v2 基线，旧记录另列。[X 中文文案](X_POST.zh.md)可配[信号站远景](../examples/signal/far-32.webp)和[喇叭近景](../examples/signal/near-64.webp)。
