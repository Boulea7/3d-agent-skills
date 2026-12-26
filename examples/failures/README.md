# 失败样本

这些小样本故意保留 Agent 常见的错误。它们不依赖 Blender，可以在 CI 或提示词迭代时快速重跑。

```bash
python3 check.py
# exit 1 is expected because every fixture contains a failure
```

每个样本包含一个最小 JSON 工程状态、一个可重复的检查器和一条修复提示词。Agent 应先运行检查，再只修最高影响的问题，最后重新运行检查。

| 样本 | 暴露的问题 | 修复提示词 |
| --- | --- | --- |
| `floating-intersecting` | 物体悬空、旋钮 AABB 穿入外壳 | `请先按毫米检查 shell、speaker、knob 的 AABB。让扬声器与外壳有真实接触面，让旋钮轴线穿过壳体但旋钮实体不与外壳 AABB 互相穿插。只改几何，重跑 check.py。` |
| `constant-pbr` | 粗糙度和金属度为常数，缺少法线 | `请把掉漆、边缘磨损和釉面起伏拆成可解释的 base color、roughness、metallic、normal 输入。贴图缺失时先报告，不要用一组常数假装完成。重新导出并检查色彩空间。` |
| `hero-camera-only` | 只验证主视图，背面漏线缆，底部无净空 | `请固定 front 以外的 rear、bottom 和一个未参与构图的角度。检查线缆、底部净空和穿插，记录每个视角的证据后再修改。` |

## 运行单个样本

```bash
python3 check.py constant-pbr
# 对一份修复后的副本运行
python3 check.py --dir /tmp/fixed-failures constant-pbr
```

退出码为 `1` 表示检查器捕获到了预置缺陷，属于预期结果。修复 JSON 后再次运行，退出码为 `0` 才算通过。真实 Blender 工程应把同一套断言映射到对象层级、包围盒、材质节点和多视角渲染。

## 失败模式和视频主题的关系

这些样本对应视频里反复出现的“看起来像成图，却不能继续工作”的问题。几何接触、材质变化和未参与构图的视角都被写成可测量的验收条件，避免 Agent 只返回一句“已优化”。
