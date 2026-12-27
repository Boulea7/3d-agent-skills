# 贡献与本地验收

欢迎提交有对照的造型、布光或性能实验，以及更短的 Skill 指令。说明使用场景、预期、实际结果和未测部分。附上最小输入、模型 ID、客户端、工具版本、预算、提示词和命令。请只提交有权公开的资料，排除凭据、个人会话和未授权素材。

## 本地检查

在仓库根目录运行。前三条只需 Python 3.11–3.13 标准库。测试使用临时安装目录，会重新生成并比对报告。

```sh
python3 -m unittest discover -s tests -v
python3 -m compileall -q install.py tests examples tools release
python3 install.py all --dry-run
git diff --check
```

- **Skill**　入口保持短小，细节放在本 Skill 的 `references/`。分别试一次只写提示词与只读复核。
- **Blender**　将 Blender 5.x 放在 PATH，执行 `python3 tools/verify_blender.py`。在临时目录回放，默认只计算[信号站](examples/signal/)几何与投影偏差。加 `--renders` 可重渲染信号站、黄铜特写、收音机、搪瓷门牌和灰卡。想逐张看图，加 `--keep 新目录` 留下本次工程。
- **GLB**　按[跨工具检查](examples/enamel/)运行 Khronos Validator 和 Three.js。
- **评测**　遵循[记录规范](docs/evaluation.md)，区分可复现结果、公开日志和格式示例。修改采集表或生成器后，按下方命令同步报告。[离线打包](release/)只读取已提交的文件。

```sh
R=docs/research
python3 tools/import_blenderbench.py --csv "$R/corgi.csv" --output "$R/real-blenderbench-runs.json"
python3 tools/report_runs.py --results "$R/real-blenderbench-runs.json" \
  --json-out "$R/real-runs-report.json" --markdown-out "$R/real-runs-report.md"
python3 tools/cross_task_report.py --results examples/evaluation/multitask-results.jsonl \
  --json-out "$R/cross-task-report.json" --markdown-out "$R/cross-task-report.md"
```
