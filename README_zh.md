# agents-skills

[English version](README.md) · [在线文档](https://stoneskin.github.io/agents-skills/)

给 coding agent 的按需 skill 货架，Wei Sun 维护——15 个 skill，
支持 **GitHub Copilot、Claude Code、OpenCode**，Windows / macOS /
Linux 通用。每个 skill 是一个带 `SKILL.md` 的文件夹；只有名字和
描述常驻 agent 的 context，正文在描述匹配任务时才加载。整架装
或挑需要的装都行，没用到的 skill 几乎不花 context。

旗舰是 **[easy-helix](skills/easy-helix/)**：给 coding agent 的
agentic SDLC loop——从 ticket 到 merge 的 PR 一个循环走完：
gather、confirm、spec、plan、implement、verify、CI、复盘；
Plan 短、Build 长：agent 做作业，人在两头做决定（Gate 1 定
方向与模式、批准 merge、最后验收），Gate 2 权重由自主模式定
——保守审 plan、平衡发通知、激进不用——而不是一路被盘问。只对大型结构性改动启用，小修复完全
不走 Gate。周围是 tracker
adapter（Jira、GitHub Issues）、todo skill，以及改编自社区的
调研、评审、交接、验证纪律 skill。改编的保留上游归属，原创的
在下表标明。

![easy-helix 2.0 loop](skills/easy-helix/diagrams/easy-helix-loop-v2.svg)

easy-helix 2.0 循环：Plan 短、人机一起，Build 长、agent 独自跑并带发现队列；停止条件退出到人验收，验收可重定 goal 进下一轮 Plan。

**有测量，不只是宣称。** easy-helix 本身的改动必须先过冻结考卷
（17 个案例，挖自真实事故和纠正，评分对考生隐藏）才保留。第一次
全电池基线（2027-01-01，17 案例 × 3 臂 × N=5，小模型当考生兼
裁判，总成本 $0.0664）：带 skill 中位分 **0.9**；不带任何 skill
中位 **0.0**；同文件对照臂测出噪声底 0.1，保留门槛正确地把它
拦下了。小模型上的绝对分不是重点，差距和噪声底才是。协议与
caveat：[exams](skills/easy-helix/exams/README.md)、
[基线记录](skills/easy-helix/docs/exam-runner-guide.md)。

## 快速开始

第一次来先装三个，需要再加。installer 在这个仓库里，先下载再跑——
整块复制：

Windows PowerShell：

```powershell
curl.exe -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py --skill easy-helix --skill todo --skill verification-before-completion --with-memory
```

macOS / Linux：

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -o install.py
python3 install.py --skill easy-helix --skill todo --skill verification-before-completion --with-memory
```

`--with-memory` 会一并装 open-memex memory plugin（memory 是 easy-helix loop 的一部分）；已有 memory 工具可去掉。

（已经 clone 了这个仓库？跳过下载，在仓库根目录跑第二行。全部选项、
npx 路线、公司代理注意事项见下面[安装](#安装)节——一台机器只用一种
装法，不要两种都跑。）

然后在 agent 里：

- `run easy-helix on PROJ-123` — 对一个 ticket 启动 SDLC loop
  （读 ticket 需要 `jira` 或 `github-issues` skill，或直接粘贴
  ticket 文本）
- `add this to my todo` — todo skill 记进 `TODO.md`
- `verify before you say done` — verification-before-completion
  要证据，不要口头宣称

需要再加，比如装了之后 `use doc-probe`（动手前追问需求）或
`use handoff`（把当前会话压缩成交接文档）。

## skill 怎么触发

很少需要点名调用。Agent 看得到每个已装 skill 的名字和描述，
任务匹配时自动加载正文——说要交接，`handoff` 就加载；开始
结构性改动，`easy-helix` 会自己站出来。明确点名永远有效，
且视为已确认。

重流程或有副作用的 skill（deep-research、handoff、
improve-codebase-architecture、ponytail-review、ponytail-debt、
requesting-code-review、easy-helix）对 agent 保持可见，但运行前
先与你确认——绝不把 skill 藏起来，模型看不见的 skill 永远
不会被用。`jira` 和 `github-issues` 是同一角色的 tracker
adapter：装你环境用的那个（或都装），`todo` 作本地兜底。
它们的写操作（评论、状态变更、建单）须明确批准、写后读回验证。

## 安装

两条路：`npx`（需 Node）或 Python 版 installer（纯标准库，Python 3.9+）。
两条都支持 Windows、macOS、Linux。

### npx（各 OS 通用，需 Node）

```bash
npx skills add stoneskin/agents-skills
```

按提示挑 skill、挑目标 agent、挑安装范围（项目级或全局）。之后用 `npx skills update` 更新。

跑之前知道三件事：

- **安装范围默认是项目级。** 要全局装加 `-g`：
  `npx skills add stoneskin/agents-skills --skill easy-helix -g`。
  全局装进 `~/.agents/skills`，再 symlink 到各个 agent。
- **安全扫描提示。** skills.sh 会扫每个 skill；带脚本或宿主 hook 的
  （easy-helix 两样都有：preflight 脚本和 session/trigger hook）
  会被 Snyk 标 Medium。那是扫描器看到可执行代码，不是针对这个仓库的
  发现——看一眼链接的报告，确认后选 Yes 继续。
- **两种装法落在同一处。** Python installer 默认用 npx 兼容布局：
  `~/.agents/skills` 留一份，链接进各宿主目录（先测链接权限；
  Windows 没有开发者模式/管理员权限时自动退回逐宿主拷贝并说明）。
  `--copy` 强制旧的逐宿主拷贝。只有拷贝模式下混用两种装法才会留下
  两份拷贝——installer 检测到会警告。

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

在 TLS 检查型公司代理（Zscaler 之类）后面，Python 可能报
`CERTIFICATE_VERIFY_FAILED ... Basic Constraints of CA cert not
marked critical`，而 curl 没事。先让 Python 指向代理根 CA，
（路径按你的机器改），再跑安装器：

```bat
:: cmd
set SSL_CERT_FILE=C:\ZscalerCerts\ZscalerRootCertificate-2048-SHA256.pem
python install.py
```

```powershell
# PowerShell
$env:SSL_CERT_FILE = "C:\ZscalerCerts\ZscalerRootCertificate-2048-SHA256.pem"
python install.py
```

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

### 更新 / 卸载

更新就是重跑 installer：它会显示最新 main commit 和将要改的
内容，你确认后才装（每个目标目录的 lock 文件记录实际装的
commit）。npx 安装用 `npx skills update`。卸载把 skill 文件夹
从目标目录删掉即可——没有注册表或守护进程要清理。

## Skill 清单

| Skill | 做什么 | 来源 |
|---|---|---|
| [easy-helix](skills/easy-helix/) | Agentic SDLC loop，Plan 短 Build 长：ticket 到 merge 的 PR；agent 做作业、长程 Build 带发现队列；人在 Gate 1、merge、验收做决定；自主模式定 Gate 2 权重。只对大型结构性改动启用。持续演进项目，真实 ticket 试跑进行中。运行前先确认。 | 原创 |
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

`index.json` 是机器可读的注册表（name、description、path、version），给不想刮 README 的工具做发现用。

## License

MIT。改编的 skill 在各自 `SKILL.md` 里保留上游归属。
