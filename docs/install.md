# 安装与发现

仓库提供两个独立的 Markdown Skill。它们不安装模型、不启动服务、不联网，也不修改 Agent 的全局规则。

## 安装器

`install.py` 使用当前用户的家目录。它会先遍历全部目标，遇到不同内容就停止，不会留下半套安装。`--upgrade` 会把已有的同名 Skill 放进同一父目录下的临时备份目录，再替换为仓库版本。

```sh
python3 install.py all --dry-run
python3 install.py all
python3 install.py all --check
```

常用目标如下

| 参数 | 默认用户目录 |
| --- | --- |
| `codex` | `~/.agents/skills/` |
| `claude` | `~/.claude/skills/` |
| `antigravity` | `~/.gemini/config/skills/` |

项目级安装会把 Codex 和 Claude 放到项目的 `.agents/skills/` 与 `.claude/skills/`。Antigravity 的项目级目录使用 `.agents/skills/`。仓库本身已经带有可直接提交的 `skills/` 目录，复制到项目时也可以手动保持这两个目录名。

## 发现位置

不同版本和界面可能略有差异。安装完成后，在每一个实际入口分别检查

```text
build-3d
brief-3d
```

Codex 从工作目录逐级寻找 `.agents/skills/`，用户级目录是 `~/.agents/skills/`。Claude Code 使用项目或用户的 `.claude/skills/`。Antigravity CLI 与 IDE 使用项目 `.agents/skills/`，用户级优先位置是 `~/.gemini/config/skills/`。不要因为一个客户端显示了 Skill 就推断另外两个也读到了它。

## 安装后的最小验收

1. 在每个客户端读取 Skill 列表，确认两个名称
2. 让 `brief-3d` 只输出提示词，不调用 Blender
3. 让 `build-3d` 先只读一个已有样例，要求它报告观察和未知项
4. 让它读取 `examples/radio/README.md`，确认能说出四张对照图的自变量
5. 如果使用项目级安装，换到项目目录再重复一次

发现名称只能证明目录被读到。能否正确遵守步骤，仍需一次无破坏的自然语言测试。当前仓库没有为了测试自动调用模型，也没有保存外部会话。

## 冲突和回滚

看到 `DIFFERENT` 时先比较目标目录内容。不要直接覆盖一个不属于本仓库的 Skill。需要更新时运行 `--upgrade`，安装器会打印备份路径。若新版本不合适，把备份目录中的 Skill 移回原目标，再运行 `--check`。
