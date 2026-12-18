# agents-skills

[English](README.md)

Wei Sun 的 Agent Skills 货架：给 coding agent 用的按需加载 skill。每个 skill 是一个文件夹加一份 `SKILL.md`；常驻上下文的只有 name 和 description，正文在 description 命中任务时才加载。挑需要的装，不用整库搬。

## 安装

两条路：`npx`（需 Node）或 Python 版 installer（纯标准库，Python 3.9+）。
两条都支持 Windows、macOS、Linux。

### npx（各 OS 通用，需 Node）

```bash
npx skills add stoneskin/agents-skills
```

按提示挑 skill、挑目标 agent、挑安装范围（项目级或全局）。之后用 `npx skills update` 更新。

### Python 版 — Windows PowerShell

```powershell
curl.exe -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py
```

注意 `.exe`：PowerShell 里裸 `curl` 是 `Invoke-WebRequest` 的别名，不认 `-O`，
会反过来问你要 `Uri`。纯 PowerShell 写法也可以：

```powershell
Invoke-WebRequest -Uri https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -OutFile install.py
python install.py
```

### Python 版 — Windows cmd

```bat
curl -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py
```

`python` 不在 PATH、但装了 Python launcher 的，用 `py install.py`。

### Python 版 — macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -o install.py
python3 install.py
```

或者一条龙、不留文件：

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py | python3 -
```

### installer 选项（各 OS 通用）

```bash
python install.py                   # 全部宿主：copilot + claude + opencode（默认）
python install.py --host opencode   # 单个宿主；--host 可重复选多个
python install.py --skill easy-helix  # 单个 skill；--skill 可重复选多个
python install.py --yes             # 跳过确认提示
```

它先显示 main 最新 commit、skill 清单和全部目标目录，你确认后才装。`--pin SHA`
装指定 commit，`--dry-run` 只看计划，`--dest PATH` 装到单个自定义目录。目标目录：
Copilot `~/.copilot/skills`、Claude Code `~/.claude/skills`、
OpenCode `~/.config/opencode/skills`。每个目标目录的 lock 文件记录实际装的 commit。

## Skill 清单

| Skill | 做什么 | 来源 |
|---|---|---|
| [skill-discovery-first](skills/skill-discovery-first/SKILL.md) | 没有现成 skill 适配新任务时，先查已装目录和生态、改编现成的，再考虑从零写；skill 发布到公仓前先审计源文件。 | 原创 |
| [doc-probe](skills/doc-probe/SKILL.md) | 追问到底：沿理解前沿一轮轮发问、每题附推荐理解，用于学习验收和动手前的需求澄清。 | 改编自 mattpocock/skills（MIT） |
| [handoff](skills/handoff/SKILL.md) | 交接：把当前会话压缩成交接文档——带证据的现状、决定、未决问题、下一步、下一个会话该加载的 skill。 | 改编自 mattpocock/skills（MIT） |
| [verification-before-completion](skills/verification-before-completion/SKILL.md) | 没有新鲜验证证据不许宣称完成：先定证明命令、真跑、读完整输出，再下结论。 | 改编自 obra/superpowers（MIT） |
| [deep-research](skills/deep-research/SKILL.md) | 多源网络调研，带来源台账：每条结论引真正打开过的来源，标等级、日期和支撑原句。运行前先与用户确认。 | 改编自 robertnowell/deep-research（MIT） |
| [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | 扫代码库找可深化的浅模块，出可视化 HTML 报告，再陪用户过他挑中的那个。只报告不动代码。 | 改编自 mattpocock/skills（MIT） |
| [ponytail](skills/ponytail/SKILL.md) | 懒人资深开发模式：用最小的改动完整解决问题，回复让人一眼看懂。 | 改编自 DietrichGebert/ponytail（MIT） |
| [ponytail-review](skills/ponytail-review/SKILL.md) | 变更质量评审：逻辑、安全、负载、测试、速度、每一行是否必要。只报告。 | 改编自 DietrichGebert/ponytail（MIT） |
| [ponytail-debt](skills/ponytail-debt/SKILL.md) | 把所有 `shortcut:` 注释列成债务台账，标上限和升级触发条件。一次性报告。 | 改编自 DietrichGebert/ponytail（MIT） |
| [requesting-code-review](skills/requesting-code-review/SKILL.md) | 合并前派一个全新上下文的评审子 agent；结论只是建议，永不等于批准。 | 改编自 obra/superpowers（MIT） |
| [test-driven-development](skills/test-driven-development/SKILL.md) | 先写测试、亲眼看它失败、再写代码；铁律缓和版：先写的代码放一边，不必删掉重来。 | 改编自 obra/superpowers（MIT） |
| [todo](skills/todo/SKILL.md) | 两层 TODO.md（全局 + 每仓）作“下一步做什么”的单一事实源，附小脚本读、加、勾销。 | 原创 |
| [jira](skills/jira/SKILL.md) | tracker adapter：经公开 REST API 读 Jira issue、加评论、流转状态、建单，调用自带 scripts，token 不进 agent context。凭证走环境变量或 per-user 文件；写操作须明确批准、写后读回验证。 | 原创 |
| [github-issues](skills/github-issues/SKILL.md) | tracker adapter：经 `gh` CLI 或 REST API 读 GitHub issue、加评论、关单/重开、建单，写操作纪律同上。 | 原创 |
| [easy-helix](skills/easy-helix/SKILL.md) | 大型结构性改动的 ticket-to-plan 流程：agent 先读 ticket 和仓库，人只在 Gate 1 确认结论、Gate 2 审计划，然后实现与验证。持续演进项目，真实 ticket 试跑进行中。运行前先确认。 | 原创 |

重流程或有副作用的 skill（deep-research、handoff、improve-codebase-architecture、
ponytail-review、ponytail-debt、requesting-code-review、easy-helix）对 agent 可见，但运行前先与用户
确认；用户点名要求运行即视为已确认。`jira` 与 `github-issues` 是同一 tracker 角色的
两个 adapter——按你的场景装一个（或都装，流程按上下文选），`todo` 是本地兜底。

`index.json` 是机器可读的注册表（name、description、path、version），给不想刮 README 的工具做发现用。

## License

MIT。改编的 skill 在各自 `SKILL.md` 里保留上游归属。
