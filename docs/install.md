# 安装与验收

在解压或克隆后的目录运行。安装器只复制所选 Skill 的 Markdown 文件夹，使用 Python 3 标准库，不联网、不启动服务。运行 Blender 样例需要另装 Blender。

```sh
python3 install.py all --dry-run
python3 install.py all
python3 install.py all --check
```

| 目标 | 用户目录 | 项目目录 |
| --- | --- | --- |
| [Codex](https://developers.openai.com/codex/skills/) · `codex` | `~/.agents/skills/` | `.agents/skills/` |
| [Claude Code](https://code.claude.com/docs/en/skills) · `claude` | `~/.claude/skills/` | `.claude/skills/` |
| [Antigravity](https://antigravity.google/docs/skills/) · `antigravity` | `~/.gemini/config/skills/` | `.agents/skills/` |
| [VS Code Copilot](https://code.visualstudio.com/docs/agents/reference/agent-skills-reference#skill-locations) · `copilot` | `~/.copilot/skills/` | `.github/skills/` |

`all` 安装到表中所有位置，项目内的共用目录只写一次。只需要部分客户端时可列出多个，例如 `python3 install.py codex claude`。已读取 `~/.agents/skills/` 的客户端可以复用 `codex` 的安装。

要给已有项目装一个 Skill，用 `python3 install.py all --project /path/to/project --skill build-3d`，把路径换成实际项目根目录。手动安装时复制完整目录，保留 `references/`。

## 验证实际入口

`--check` 逐文件比对已安装内容。另开客户端会话，在目标项目内查看技能列表，分别试两条指令。

- **brief-3d**　“把海边灯塔写成建模任务书，只返回提示词。” 应写明假设和验收方法，不启动建模。
- **build-3d**　“只读复核这个工程，指出一个有依据的问题。” 应报告位置和复测方法，保持文件不变。

## 升级与回退

`DIFFERENT` 表示内容冲突。预检遇到冲突时不写任何目标。确认要替换后运行 `python3 install.py all --upgrade --dry-run`，核对路径再去掉 `--dry-run`。每个旧目录会单独备份，位置打印在终端。

写入按 Skill 分别完成。若中途出错，保留目标、项目和 Skill 参数，将 `--upgrade` 换成 `--check` 查看哪些已完成。需要回退时先移开新版，再将对应备份放回原位置。此时与新版比对出现 `DIFFERENT` 属于预期。
