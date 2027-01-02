# easy-helix

[English](README.md)

给 coding agent 的 agentic SDLC loop，**Plan 短、Build 长**
（2.0）：从 ticket 到 merge 的 PR 一个循环走完——gather、confirm、
spec、plan、implement、verify、CI、复盘——失败回环，不走死胡同。
只对大型结构性改动启用，小修复不走 Gate。Agent 做作业——读
ticket、仓库和上下文，把结论连同来源写下来；人在两头做决定，
不一路被盘问。**Plan** 短、人机一起：**Gate 1** 先由 agent 用
自己的话复述目标（核心目标、真正的问题、隐含约束、歧义），确认
结论，并定方向、自主模式和停止条件；Plan 本身也是个小 loop，
迭代到 plan 完成。**Gate 2** 是按模式拨的开关——保守模式写
代码前审 plan，平衡模式发通知、做少许修改，激进模式不用
Gate 2、主动改进 application。**Build** 长、agent 独自跑：实现、
带证据验证、发现的问题和改进目标进队列、继续推进；状态持续
汇报，人随时可以传入纠偏。
人到验收时回来（或停止条件触发时），批准 merge，验收、打回，
或重定 goal 进下一轮。减少 Gate 2 是成熟的标志；Gate 1 和
不可逆动作拍板永不缩水。见
[references/autonomy-modes.md](references/autonomy-modes.md)。

状态：持续演进项目，真实 ticket 试跑中。待办见货架
[TODO.md](../../TODO.md)，版本历史见 [CHANGELOG.md](CHANGELOG.md)。

这个 skill 本身的改动必须先过它自己的冻结考卷才保留。第一次全
电池基线（2027-01-01，17 案例 × 3 臂 × N=5，小模型，总成本
$0.0664）：带 skill 中位 **0.9**，不带 skill 中位 **0.0**；同文件
对照测出噪声底 0.1。协议见 [exams](exams/README.md)，基线记录与
caveat 见 [exam runner 指南](docs/exam-runner-guide.md)。

![easy-helix 2.0 loop](diagrams/easy-helix-loop-v2.svg)

2.0 大循环动画：Plan 迭代到 plan 完成，Build 绕发现队列转、状态持续汇报给 on call 的人，停止条件退出，验收 → Done。详细的内层 loop 图也保留——同一循环的两个尺度。（[图说明](diagrams/README.md)）

![easy-helix 详细内环图](diagrams/easy-helix-loop.svg)

详细内环图：gather → Gate 1 → spec → plan → Gate 2 → implement → verify，以及反馈回路。同一个 loop，小一号的尺度。

## 安装

在货架根目录：

```bash
python install.py --skill easy-helix --with-memory
```

`--with-memory` 会一并装 open-memex memory plugin；memory 是这个 loop 的一部分（session-start recall、Retrospective 教训）。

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

## 一次运行长什么样（示例）

虚构工单，格式是真的——下面是消息的形状，压缩过。人只打一行：

> `run easy-helix on PROJ-123`——"给公开 API 加 rate limiting。"

agent 先读工单和 repo，再发 **Gate 1**，一条确认消息：

> **目标复述。** 核心目标：挡住公开 API 的滥用，不误伤付费客户。
> 底下的真问题：一个吵闹的客户端能饿死其他所有人；没人写过限流是
> 按 key、按 IP 还是按账号。歧义："rate limiting" 可以是硬上限、
> 突发额度，或者两者都要。
>
> **A. 我读到的**
> 1. 公开 API 目前没有任何节流。Source: `src/api/middleware.ts:41`
> 2. API key 已经带 plan tier。Source: `src/auth/keys.ts:18`
> 3. 验收：滥用客户端拿到 429，正常流量不受影响。Source: 工单
>    Acceptance 节。
>
> **B. 需要你定的**
> B1. 限流键：A) 按 API key（推荐——tier 现成，一次查找）
> B) 按 IP（简单，但误伤共享 NAT）C) 两者都做。
>
> **C. 你不否决我就用的默认：** token bucket，免费档 100 次/分钟，
> 429 带 `Retry-After`，限额放配置不写死代码。
>
> **D. Mode 与 stop conditions：** 提议 Balanced（一个子系统，
> 配置可回滚）。Stop：权限墙、不可逆动作、前提破裂、预算 2 小时。
>
> 回 `Y` 确认，`B1: B` 选别的选项，`N2: ...` 纠正某行，
> `D: Conservative` 改 mode。

回一个 `Y`，agent 写 spec 和 plan，再把 **Gate 2** 作为 Balanced
通知发出来（不否决就继续）：spec/plan/tasks 路径、带风险的
Decisions、带回滚办法的 Impact、三条 Challenges、未纳入的
Options（一行一条：做什么、为什么、成本——回 `O1` 加入、`L2`
延后、`N3` 永不做），加五项 checklist 自查结果。**Build** 期间
状态以 checkpoint 形式流出；发现的问题（"老客户端重试不带
backoff——已进队列，plan 里加了 jitter 说明"）进队列，活继续干。
到**验收**，人拿到结果加队列：verification report（每条需求：
实现在哪、怎么测的、证据、状态——没跑的写 "not run"）、CI 状态、
发现清单，接受、打回、或变成下一个目标。

小修复永远看不到这些：直接做，没有 gate。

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
- `scripts/` — preflight 检查、session-start 与触发提醒钩子、exam runner
- `exams/` — 冻结考卷集，管 skill 本身的改动（[协议](exams/README.md)）
- `docs/` — 操作指南，先有 [exam runner 指南](docs/exam-runner-guide.md)（目的、用法、触发三档、成本）
- `hooks/` — OpenCode 触发提醒插件
- `diagrams/` — 两个尺度的循环动画图（2.0 大循环 + 详细内层 loop）
- `archived/` — 1.x 到 2.0 改了什么，留作查阅
- `tests/` — 脚本的 stdlib unittest
