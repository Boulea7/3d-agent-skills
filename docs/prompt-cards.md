# Prompt cards

短提示词适合先交一轮可检查的工程。把方括号内容替换成项目事实。每轮只改变一个主要变量。

## 1. Idea to brief

中文

```text
把这个想法整理成 Blender 任务书：[一句想法]。
先写用途、观察者、单位、总尺寸、固定项、可变项、未知项和交付文件。
拆成灰模、材质、灯光、相机、导出五步。
每步给一个可测验收，列出正面、侧面、底部和未参与构图的角度。
不要替我猜测缺失的尺寸，给出假设并标记需要确认的地方。
```

English

```text
Turn this idea into a Blender brief: [one-sentence idea].
State use, observer, units, overall size, protected features, allowed changes, unknowns, and deliverables.
Split the work into blockout, materials, lighting, camera, and export.
Give one measurable check per step and include front, side, underside, and an off-composition view.
Mark assumptions instead of silently inventing missing dimensions.
```

## 2. Build from a brief

中文

```text
按这份任务书建立可编辑 Blender 工程：[粘贴任务书]。
先创建最小灰模和固定相机，保存一次 baseline.blend。
每完成一个阶段就重开文件，报告对象数、单位、尺寸、未通过项和复现命令。
不要在未通过轮廓、接触和净空检查前加入细节、天气或后期。
```

English

```text
Build an editable Blender scene from this brief: [paste brief].
Create the smallest blockout and a locked camera first, then save baseline.blend.
After each stage, reopen the file and report object count, units, dimensions, failed checks, and the replay command.
Do not add detail, weather, or post effects before silhouette, contact, and clearance checks pass.
```

## 3. Review an existing scene

中文

```text
只读复核这个工程：[文件路径]。
保留原机位、裁切、曝光和输出变换。用临时视图检查正面、侧面、底部和另一个角度。
按位置、证据、影响、重测方法报告问题。把影响最大的问题排在第一位。只提修改建议，不写入工程。
```

English

```text
Review this scene without editing it: [file path].
Preserve the original camera and exposure. Use temporary views for the front, side, underside and one unexpected angle.
For each issue, report location, evidence, consequence, and a falsifiable retest. Rank the highest-impact issue first. Leave the file unchanged.
```

## 4. Recover from a failure

中文

```text
失败症状是：[浮空 / 穿插 / 塑料感 / 平光 / 导出错误 / 细节粗糙]。
只修改副本，保留原文件和失败截图。
只检查与症状直接相关的三个变量：[变量 1]、[变量 2]、[变量 3]。
提出一个最小修复，记录前后数值和复现命令。若没有证据，不要声称已修复。
```

English

```text
The failure is: [floating / intersection / plastic material / flat light / export error / crude detail].
Save the current file and failure image without overwriting the baseline.
Inspect only these three variables: [variable 1], [variable 2], [variable 3].
Make one minimal repair, record before and after values and the replay command. Do not claim success without evidence.
```

## 5. Camera and lighting pass

中文

```text
锁定几何和材质，只做相机与灯光实验。
先用 [焦距] mm、[机位]、[目标点] 渲染 baseline，再分别测试一个冷主光、一个暖辅光和一块反光卡。
每次只改一个变量，记录直方图、主体边缘、接触阴影和高光是否被裁切。
保留最能表达体积且不过曝的版本，并写出相机参数和灯光位置。
```

English

```text
Lock geometry and materials. Run only a camera and lighting experiment.
Render a baseline with [focal length], [camera position], and [target point], then test one cool key, one warm fill, and one reflector card separately.
Change one variable at a time and record histogram, silhouette, contact shadow, and clipped highlights.
Keep the version that shows volume without clipping and record camera and light transforms.
```

## 6. Material and export pass

中文

```text
只处理材质和导入 [目标工具] 的问题。
为每种主要表面说明 base color、roughness、metalness、normal、UV 尺度和色彩空间。
让磨损同时出现在颜色、粗糙度和法线能解释的位置，禁止全局噪声覆盖。
导出后重新导入，检查单位、法线、贴图通道、透明度和缺失链接，保存检查日志。
```

English

```text
Check materials and import into [target tool] only.
For each major surface, state base color, roughness, metalness, normal, UV scale, and color space.
Place wear in color, roughness, and normal only where the surface explains it. Do not cover the whole asset with noise.
Reimport the export and check units, normals, texture channels, transparency, and missing links. Save the check log.
```

## 7. Independent review

```text
若允许调用子 Agent，让一名独立复核者只读检查。只给任务书、参考和未标注的输出，先不透露我的判断。
请他指出最影响交付的一个问题，写出对象、机位、证据和复测方法。由主 Agent 复测后再决定是否修改副本。
不能调用子 Agent 时，自行重开文件检查并说明。没有视觉能力时，报告尺寸和射线首命中，留下待人工看的视角。
```

```text
If permitted, ask one independent agent to review the brief, references and unlabeled outputs read-only.
Ask for the most consequential defect, object, view, evidence and a retest. Reproduce it before editing a copy.
Without a helper, reopen the file yourself and say so. Without vision, measure dimensions and ray hits and flag views for review.
```

## One-line self-check

```text
What did you observe, what did you assume, what did you change, what did you measure, and what remains untested?
```
