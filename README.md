# 3D Agent Skills

让 Codex、Claude Code、Antigravity 和相近的 Agent 少做一张漂亮的假图，多交一个能继续工作的 3D 工程。

这个仓库有两层内容

- `skills/build-3d` 用于建模、改场景、材质、灯光、风格化和交付前复核
- `skills/brief-3d` 把一句想法整理成可以交给另一个 Agent 的建模任务书

两份 Skill 都很短。细节放在各自的 `references/` 里，只有需要时才读取。

## 安装

在仓库目录运行

```sh
python3 install.py all
```

安装器只写当前用户的 Skill 目录。它会先检查所有目标，再一次性安装。已有不同文件时会停止，不会覆盖。确认过差异后才使用 `--upgrade`。只装其中一份可以运行

```sh
python3 install.py codex --skill build-3d
python3 install.py claude --skill brief-3d
python3 install.py antigravity
```

不确定路径时先运行

```sh
python3 install.py all --dry-run
python3 install.py all --check
```

不同 Harness 的发现位置和项目级安装方式见 [`docs/install.md`](docs/install.md)。

## 最短用法

只有一个想法时，先调用 `brief-3d`

```text
我想做一台雨后的港口收音机。请保留左扬声器、右旋钮和可提起的提手，把想法整理成一份可以交给 Blender Agent 的任务书。要求写清用途、尺度、固定项、未知项、分步验收和没有视觉能力时的测量办法。
```

已经有工程时，调用 `build-3d`

```text
请按 build-3d 复核这台收音机。先只读，锁定用途、尺度、交付物和不变项。看正面、侧面、底部和一个没有参与构图的角度。先报告漂浮、穿插、反光和过曝的证据，再只修一个最高影响的问题并重开文件复验。
```

这两条指令都不是魔法。Agent 仍然要有 Blender 或目标引擎、可读的参考和运行权限。没有视觉工具时，Skill 要求它给出尺寸、射线、间隙、对象层级和复现命令，并把无法判断的项目单列。

## 核心原则

1. 先锁定用途、观察者、尺度、朝向、交付物和不变项
2. 先看剪影、负形、接触、净空和第二个视角
3. 细节要有制造或使用原因。法线、粗糙度和金属度只在表面真的改变的位置改变
4. 先做底片，再一次只改一项。灯光、反射、后期和天气不能被一张漂亮图混成一个结论
5. 用交付尺寸、未参与构图的角度、重开文件和目标工具导入来验收
6. 把观察、推测、设计决定和没有测过的部分分开

## 目录

- [视频逐段核查](docs/video.md)
- [建模工作坊](docs/workshop/geometry.md)
- [材质与导出](docs/workshop/materials.md)
- [灯光、天气和相机](docs/workshop/lighting.md)
- [角色与风格化](docs/workshop/characters.md)
- [七篇评测论文和公开评测](docs/research/benchpapers.md)
- [五款模型的可比证据](docs/research/models.md)
- [13 条可回查任务提示](docs/research/promptsources.md)
- [重复评测模板](docs/evaluation.md)
- [故障诊断表](docs/diagnosis.md)
- [安装说明](docs/install.md)

## 可复现样例

- [`examples/radio`](examples/radio) 是一台原创 HAVEN MR-7 雨后港口收音机。四张正面图只切换材质细节和定向布光，脚本会比较几何和相机签名
- [`examples/enamel`](examples/enamel) 生成一块带掉漆的蓝色搪瓷门牌，导出自含 GLB，再在空场景导入。它逐像素检查颜色、ORM 和切线法线，并用 Blender 5.3.1 实际回读
- [`examples/calibration`](examples/calibration) 用三张渲染图验证焦距、机位后移和 sRGB 编码。预期像素宽度和码值写在 README 中

样例是验证练习，不是制造或安全认证。门牌样例的 PNG 与 GLB 已通过 [Khronos glTF Validator](https://github.com/KhronosGroup/glTF-Validator) 的零错误校验，非二次幂图像只产生提示。

## 研究边界

仓库把官方材料、论文、公开运行日志、社区帖子和作者自述分开。作者自报不等于独立复现。AA-3D 测网页偏好，BlenderArena 和 BlenderWorld 的模型、客户端、题集和判据也不同。不要把这些分数拼成一个总榜。模型名称按来源写，发现时间和版本可能变化。

## 许可证与第三方内容

原创代码、Skill、文档和样例按 MIT 发布。外部链接、论文、论坛帖子、B 站视频和模型名称仍归各自权利人。仓库没有提交用户本地视频、逐句完整转写、个人日志、凭据或外部素材。引用第三方材料时请回到原页面检查许可和版本。

## 贡献

请提交可复现的任务、输入限制、实际版本、验收命令、失败样本和证据链接。不要只提交一张成图或一个没有原始工程的分数。详见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

## 发布记录

当前工作以 `v0.1.0` 作为第一份公开整理。研究快照日期、可疑来源和没有重跑的项目都在正文中标出。
