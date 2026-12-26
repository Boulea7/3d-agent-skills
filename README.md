# 3D Agent Skills

[中文](README.md) · [English](README.en.md) · [日本語](README.ja.md) · [安装说明](docs/install.md) · [评测协议](docs/evaluation.md)

让 Codex、Claude Code、Antigravity 和相近的 Agent 少交一张漂亮的假图，多交一个能继续工作的 3D 工程。

## 这是什么

- `skills/brief-3d` 把一句想法整理成可执行的建模任务书
- `skills/build-3d` 复核或修改几何、材质、灯光、相机、风格和导出
- `docs/` 收录研究证据、失败诊断、工作坊和可重复评测
- `examples/` 提供 Blender 脚本、检查器、贴图、GLB 和离线对比页

Skill 主文件保持短小，细节只在需要时读取 `references/`。

## 安装

```sh
python3 install.py all
python3 install.py all --check
```

安装器只写当前用户目录，遇到不同文件会停止并保留原文件。确认差异后再使用 `--upgrade`。只安装一份 Skill

```sh
python3 install.py codex --skill build-3d
python3 install.py claude --skill brief-3d
python3 install.py antigravity
```

## 两个最短提示

先把想法变成任务书

```text
请用 brief-3d 把“雨后的港口收音机”整理成 Blender Agent 任务书。写清用途、观察者、尺度、固定项、未知项、分步验收和没有视觉能力时的测量办法。
```

再复核现有工程

```text
请用 build-3d 复核这台收音机。先只读，锁定用途、尺度、交付物和不变项。检查正面、侧面、底部和未参与构图的角度。报告漂浮、穿插、净空、反光和过曝证据，只修一个最高影响的问题，再重开文件验收。
```

没有 Blender、目标引擎、参考资料或运行权限时，Agent 应明确列出未知项，并给出尺寸、射线、间隙、对象层级和复现命令。

## 六条工作原则

1. 先锁定用途、观察者、尺度、朝向、交付物和不变项
2. 先看剪影、负形、接触、净空和第二个视角
3. 让细节有制造或使用原因，按表面变化使用法线、粗糙度和金属度
4. 先做底片，一次只改一项，分开判断灯光、反射、后期和天气
5. 用交付尺寸、未参与构图的角度、重开文件和目标工具导入验收
6. 分开记录观察、推测、设计决定和没有测过的部分

## 从这里开始

- [视频逐段核查](docs/video.md)
- [故障诊断](docs/diagnosis.md)
- [重复评测模板](docs/evaluation.md)
- [失败样本与证据矩阵](docs/research/evidence-matrix.md)
- [几何、材质、灯光和相机工作坊](docs/workshop/geometry.md)
- [模型、论文和社区证据](docs/research/benchpapers.md)
- [中英文提示词卡](docs/prompt-cards.md)
- [多模型对比评测](docs/multimodel-evaluation.md)
- [真实公开运行与证据边界](docs/research/real-runs.md)
- [跨任务跨模型报告](docs/cross-task-evaluation.md)
- [安装和 Harness 路径](docs/install.md)

## 可复现样例

- [`examples/radio`](examples/radio) 原创雨后港口收音机，比较几何签名、相机签名和定向布光
- [`examples/enamel`](examples/enamel) 带掉漆的蓝色搪瓷门牌，检查颜色、ORM、切线法线和 GLB 回读
- [`examples/calibration`](examples/calibration) 用三张图检查焦距、机位后移和 sRGB 编码
- [`examples/failures`](examples/failures) 三个不依赖 Blender 的确定性失败样本
- [`examples/export-audit`](examples/export-audit) 干净进程回读 GLB 的交付检查
- [`examples/evaluation`](examples/evaluation) 六张评测卡的一份失败记录
- [`examples/blender-failures`](examples/blender-failures) 八个真实 Blender 失败与修复路径
- [`examples/blender-tasks/desk-lamp`](examples/blender-tasks/desk-lamp) 可重复的局部编辑、PBR、灯光和 GLB 回读任务
- [`examples/blender-tasks/camera-lighting`](examples/blender-tasks/camera-lighting) 多相机、冷暖光和 GLB 回读任务

样例是验证练习，不是制造或安全认证。搪瓷样例的 GLB 已通过 Khronos glTF Validator 零错误检查，公开 PNG 已清理元数据。

## 研究边界

官方材料、论文、公开运行日志、社区帖子和作者自述分开记录。公开评测使用不同模型、客户端、题集、预算和判据，不能拼成统一总榜。版本和链接可能变化，引用前请回到原页面。

## 许可证与贡献

原创代码、Skill、文档和样例使用 MIT。仓库不包含 B 站源视频、逐句完整转写、个人日志、凭据或外部素材。欢迎提交可复现任务、输入限制、版本、验收命令、失败样本和证据链接，详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

当前公开版本是 `v0.5.0`。
