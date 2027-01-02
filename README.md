# agents-skills

[Chinese version](README_zh.md) · [Rendered docs](https://stoneskin.github.io/agents-skills/)

On-demand skills for coding agents, by Wei Sun — a public shelf of 15
skills for **GitHub Copilot, Claude Code, and OpenCode**, on Windows,
macOS, and Linux. Each skill is a folder with a `SKILL.md`; only its
name and description sit in the agent's context, and the body loads
when the description matches the task. Install the whole shelf or
pick the ones you need — unused skills cost almost nothing.

The flagship is **[easy-helix](skills/easy-helix/)**, an agentic
SDLC loop for coding agents: ticket to merged PR in one loop —
gather, confirm, spec, plan, implement, verify, CI, retrospective —
plan short, build long: the agent does the homework, the human
decides at the two ends (Gate 1 direction and mode, merge approval,
acceptance), and Gate 2 weight is set by autonomy mode —
Conservative reviews the plan, Balanced notifies, Aggressive drops
it — instead of interrogation along the way. It engages for large
structural changes; small fixes skip the gates entirely. Around it sit tracker adapters (Jira, GitHub Issues), a TODO
skill, and adapted community skills for research, review, handoff,
and verification discipline. Adapted skills keep their upstream
attribution; originals are marked in the table below.

![easy-helix 2.0 loop](skills/easy-helix/diagrams/easy-helix-loop-v2.svg)

The easy-helix 2.0 loop: Plan is short and shared, Build is long and agent-only with a discoveries queue; stop conditions exit to human acceptance, which can redefine the goal for the next Plan.

**Measured, not just claimed.** Changes to easy-helix itself must
pass a frozen exam set (17 cases mined from real incidents and
corrections, scoring hidden from the examinee) before they are kept.
First full baseline (2027-01-01, 17 cases × 3 arms × N=5, small
model as examinee and judge, total cost $0.0664): with the skill,
median score **0.9**; without any skill, median **0.0**; an
identical-file control arm measured the noise floor at 0.1, and the
keep bar correctly blocked it. Absolute scores on a small model are
not the point — the gap and the noise floor are. Protocol and
caveats: [exams](skills/easy-helix/exams/README.md),
[baseline record](skills/easy-helix/docs/exam-runner-guide.md).

## Quick start

New here? Start with three, add the rest as needed. The installer
lives in this repo, so download it first, then run it — one block,
copy whole:

Windows PowerShell:

```powershell
curl.exe -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py --skill easy-helix --skill todo --skill verification-before-completion --with-memory
```

macOS / Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -o install.py
python3 install.py --skill easy-helix --skill todo --skill verification-before-completion --with-memory
```

`--with-memory` also installs the open-memex memory plugin (memory is part of the easy-helix loop); drop it if you already have a memory tool.

(Already cloned this repo? Skip the download and run the second line
from the repo root. Full options, the npx route, and corporate-proxy
notes are in [Install](#install) below — pick one installer per
machine, do not run both.)

Then, in your agent:

- `run easy-helix on PROJ-123` — start the SDLC loop on a ticket
  (needs the `jira` or `github-issues` skill for ticket access, or
  paste the ticket text)
- `add this to my todo` — the todo skill tracks it in `TODO.md`
- `verify before you say done` — verification-before-completion
  demands evidence, not claims

Add more as needed, for example `use doc-probe` (probe requirements
before work) or `use handoff` (compact this session for a fresh
agent) after installing those skills.

## How skills trigger

You rarely invoke a skill by name. The agent sees every installed
skill's name and description and loads the body when the task
matches — ask for a handoff and `handoff` loads; start a structural
change and `easy-helix` offers itself. Naming a skill explicitly
always works and counts as confirmation.

Heavy or side-effecting skills (deep-research, handoff,
improve-codebase-architecture, ponytail-review, ponytail-debt,
requesting-code-review, easy-helix) stay visible to the agent but
confirm with you before running — they are never hidden from the
agent, because a skill the model cannot see is a skill it will never
use. `jira` and `github-issues` are tracker adapters for the same
role: install the one your context uses (or both), with `todo` as
the local fallback. Their writes (comment, state change, create) need
explicit approval and are verified by reading back.

## Install

Two ways in: `npx` (needs Node) or the Python installer (stdlib only, Python 3.9+).
Both work on Windows, macOS, and Linux.

### npx (any OS, needs Node)

```bash
npx skills add stoneskin/agents-skills
```

Pick skills, target agent, and scope (project or global) when prompted. Update later with `npx skills update`.

Three things to know before you run it:

- **Scope defaults to project.** For a user-wide install, add `-g`:
  `npx skills add stoneskin/agents-skills --skill easy-helix -g`.
  Global installs land in `~/.agents/skills` and symlink into each agent.
- **Security scan prompt.** skills.sh scans every skill; ones that ship
  scripts or host hooks (easy-helix has both: a preflight script and
  session/trigger hooks) get flagged Medium by Snyk. That is the
  scanner seeing executable code, not a finding against this repo —
  review the linked report, then answer Yes to proceed.
- **Both installers land in the same place.** The Python installer
  uses the npx-compatible layout by default: one copy under
  `~/.agents/skills`, linked into each host directory (it probes
  link permission first; on Windows without Developer Mode/admin it
  falls back to per-host copies and says so). `--copy` forces the
  old per-host copies. Only in copy mode can mixing installers leave
  two copies — the installer warns when it sees one.

### Python installer — Windows PowerShell

```powershell
curl.exe -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py
```

Note the `.exe`: in PowerShell, plain `curl` is an alias for `Invoke-WebRequest`, which
does not accept `-O` and will prompt you for a `Uri` instead. The PowerShell-native
equivalent also works:

```powershell
Invoke-WebRequest -Uri https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -OutFile install.py
python install.py
```

### Python installer — Windows cmd

```bat
curl -O https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py
python install.py
```

If `python` is not on PATH but the Python launcher is, use `py install.py` instead.

Behind a TLS-inspecting corporate proxy (Zscaler and similar), Python
may fail with `CERTIFICATE_VERIFY_FAILED ... Basic Constraints of CA
cert not marked critical` while curl works. Point Python at the proxy
root CA bundle first (adjust the path to your machine), then run the
installer again:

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

### Python installer — macOS / Linux

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py -o install.py
python3 install.py
```

Or in one line, without keeping the file:

```bash
curl -fsSL https://raw.githubusercontent.com/stoneskin/agents-skills/main/install.py | python3 -
```

### Installer options (all OSes)

```bash
python install.py                   # all hosts: copilot + claude + opencode (default)
python install.py --host opencode   # one host; repeat --host to pick several
python install.py --skill easy-helix  # one skill; repeat --skill to pick several
python install.py --yes             # skip the confirmation prompt
```

It shows the latest main commit, the skill list, and every destination first and installs
only after you confirm. `--pin SHA` installs a specific commit, `--dry-run` only shows
the plan, `--dest PATH` installs into a single custom directory. Destinations: Copilot
`~/.copilot/skills`, Claude Code `~/.claude/skills`, OpenCode `~/.config/opencode/skills`.
The lock file in each destination records the commit actually installed.

### Update / uninstall

Update by re-running the installer: it shows the latest main commit
and what will change, and installs only after you confirm (the lock
file in each destination records the commit you actually have).
`npx skills update` does the same for npx installs. To uninstall,
delete the skill folders from the destination directory — there is
no registry or daemon to clean up.

## Skills

| Skill | What it does | Origin |
|---|---|---|
| [easy-helix](skills/easy-helix/) | Agentic SDLC loop, plan short / build long: ticket to merged PR; the agent does the homework and builds long with a discoveries queue; the human decides at Gate 1, merge, and acceptance; autonomy mode sets Gate 2 weight. Large structural changes only. Continuing project; real-ticket trial in progress. Confirm before running. | Original |
| [skill-discovery-first](skills/skill-discovery-first/SKILL.md) | When no installed skill fits, search the catalog and the ecosystem and adapt before building from scratch; audit source files before publishing a skill to a public repo. | Original |
| [doc-probe](skills/doc-probe/SKILL.md) | Probe understanding or requirements in frontier rounds of questions, each with the agent's recommended answer — for learning acceptance and pre-work requirement clarification. | Adapted from mattpocock/skills (MIT) |
| [handoff](skills/handoff/SKILL.md) | Compact the current session into a handoff document a fresh agent can pick up: state with evidence, decisions, open questions, next step, skills to load next. | Adapted from mattpocock/skills (MIT) |
| [verification-before-completion](skills/verification-before-completion/SKILL.md) | No completion claims without fresh verification evidence: identify the proving command, run it, read the full output, then claim. | Adapted from obra/superpowers (MIT) |
| [deep-research](skills/deep-research/SKILL.md) | Multi-source web research with a source ledger: every claim cites a source that was actually opened, with tier, date, and supporting passage. Confirm before running. | Adapted from robertnowell/deep-research (MIT) |
| [improve-codebase-architecture](skills/improve-codebase-architecture/SKILL.md) | Survey a codebase for deepening opportunities and present them as a visual HTML report, then work through the one the user picks. Report only. | Adapted from mattpocock/skills (MIT) |
| [ponytail](skills/ponytail/SKILL.md) | Lazy senior dev mode: the smallest change that fully solves the task, in a reply a busy human understands in one read. | Adapted from DietrichGebert/ponytail (MIT) |
| [ponytail-review](skills/ponytail-review/SKILL.md) | Quality review of a change: logic, safety, load, tests, speed, and whether every line is needed. Report only. | Adapted from DietrichGebert/ponytail (MIT) |
| [ponytail-debt](skills/ponytail-debt/SKILL.md) | List every `shortcut:` comment as a debt ledger with ceiling and upgrade trigger. One-shot report. | Adapted from DietrichGebert/ponytail (MIT) |
| [requesting-code-review](skills/requesting-code-review/SKILL.md) | Dispatch a fresh-context reviewer subagent before merging; the verdict is advice, never an approval. | Adapted from obra/superpowers (MIT) |
| [test-driven-development](skills/test-driven-development/SKILL.md) | Test first, watch it fail, then write the code — with a softened iron law: set early code aside instead of deleting it. | Adapted from obra/superpowers (MIT) |
| [todo](skills/todo/SKILL.md) | Two-layer TODO.md files (global and per-repo) as the single source of what is next, with a small script to read, add, and tick off. | Original |
| [jira](skills/jira/SKILL.md) | Tracker adapter: read, comment on, transition, and create Jira issues via the public REST API, through bundled scripts so the token stays out of the agent context. Credentials from environment variables or a per-user file; writes need explicit approval and are verified by reading back. | Original |
| [github-issues](skills/github-issues/SKILL.md) | Tracker adapter: read, comment on, close or reopen, and create GitHub issues via the `gh` CLI or REST API, with the same write discipline. | Original |

`index.json` is the machine-readable registry (name, description, path, version) for tools that want to discover skills without scraping the README.

## License

MIT. Adapted skills keep their upstream attribution in each `SKILL.md`.
