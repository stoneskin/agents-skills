# easy-helix

[English](README.md)

给 coding agent 的 agentic SDLC loop，**Plan 短、Build 长**
（2.0）：从 ticket 到 merge 的 PR 一个循环走完——gather、confirm、
spec、plan、implement、verify、CI、复盘——失败回环，不走死胡同。
只对大型结构性改动启用，小修复不走 Gate。Agent 做作业——读
ticket、仓库和上下文，把结论连同来源写下来；人在两头做决定，
不一路被盘问。**Plan** 短、人机一起：**Gate 1** 先由 agent 用
自己的话复述目标（核心目标、真正的问题、隐含约束、歧义），确认
结论，并定方向、自主模式和停止条件。**Gate 2** 是按模式拨的
开关——保守模式写代码前审 plan，平衡模式发通知后继续，激进
模式不用 Gate 2。**Build** 长、agent 独自跑：实现、带证据验证、
发现的问题进队列、继续推进；阶段汇报是检查点，不是停工点。
人到验收时回来（或停止条件触发时），批准 merge，验收、打回，
或重定 goal 进下一轮。减少 Gate 2 是成熟的标志；Gate 1 和
不可逆动作拍板永不缩水。见
[references/autonomy-modes.md](references/autonomy-modes.md)。

状态：持续演进项目，真实 ticket 试跑中。待办见货架
[TODO.md](../../TODO.md)，版本历史见 [CHANGELOG.md](CHANGELOG.md)。

![easy-helix 2.0 loop](diagrams/easy-helix-loop-v2.svg)

2.0 循环动画：Plan 一次，Build 绕发现队列两圈，停止条件退出，验收 → Done。（[图说明](diagrams/README.md)；1.x 图在 [archived/v1/](archived/v1/diagrams/)）

## 安装

在货架根目录：

```bash
python install.py --skill easy-helix
```

或 `python install.py` 装全部 skill 到全部宿主。有 Node 也可以
`npx skills add stoneskin/agents-skills --skill easy-helix -g`
（`-g` 是全局，默认范围是当前项目；这个 skill 带脚本和 hook，
会弹 Medium 安全扫描提示，看一眼报告后继续）。一台机器只用一种
装法：两种混用会留下两份拷贝，宿主可能加载旧的那份。细节见货架
README 的安装节。会用到的伙伴
skill（都不是硬依赖）：`jira` 或 `github-issues` 读 ticket，
`todo` 放延后的选项，`requesting-code-review` 做高风险二审。

两个外部工具以同样方式可选接入（不在本货架上）：
[open-memex](https://github.com/stoneskin/open-memex) 本地优先的
记忆插件，给 session-start 供记忆列表、收 Retrospective 里值得
留的教训；[graphify](https://github.com/Graphify-Labs/graphify) 建
可查询的代码图谱供 Gather 步参考（只用 CLI、按需建、永不提交）。
两个都没有流程照样跑。

## 可选宿主钩子

两处确定性接线，都可选——不接流程靠指令也能跑。见
[references/host-hooks.md](references/host-hooks.md)：

- **Session start**：会话开始注入未完成的 TODO（可选加记忆列表）
  （`scripts/session_start.py`）。
- **中途触发提醒**：已批准 plan 实施期间（`.easy-helix/active`
  标记存在时），给每条用户消息追加一行"scope 变化 → 重进
  Gate 1/Gate 2"提醒（OpenCode 插件在 `hooks/`，Copilot CLI
  脚本是 `scripts/trigger_reminder.py`）。

## 目录

- `SKILL.md` — 流程本体（唯一必需文件）
- `references/` — spec/plan 模板、AGENTS.md 规则、宿主钩子
- `scripts/` — preflight 检查、session-start 与触发提醒钩子
- `hooks/` — OpenCode 触发提醒插件
- `diagrams/` — 2.0 循环动画图
- `archived/` — 已 supersede 的 1.x 图与说明，留作查阅
- `tests/` — 脚本的 stdlib unittest
