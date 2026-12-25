# easy-helix

[中文版](README_zh.md)

An agentic SDLC loop for coding agents, **plan short, build long**
(2.0): ticket to merged PR in one loop — gather, confirm, spec,
plan, implement, verify, CI, retrospective — with feedback loops
instead of dead ends. It engages for large structural changes only;
small fixes skip the gates. The agent does the homework — reads the
ticket, the repo, and the context, and writes down what it found
with sources — and the human decides at the two ends instead of
being interrogated along the way. **Plan** is short and shared:
**Gate 1** opens with the agent restating the goal in its own words
(core goal, real problem, implicit constraints, ambiguity), confirms
its conclusions, and agrees direction, autonomy mode and stop
conditions. **Gate 2** is a switch set by mode — Conservative
reviews the plan before code, Balanced posts it as a notification,
Aggressive drops it. **Build** is long and agent-only: implement,
verify with evidence, queue discoveries, keep going; stage reports
are checkpoints, not stops. The human returns at acceptance (or on
a stop condition), approves the merge, and accepts, sends back, or
redefines the goal for the next loop. Reducing Gate 2 is a sign of
maturity; Gate 1 and irreversible-act approval never shrink. See
[references/autonomy-modes.md](references/autonomy-modes.md).

Status: continuing project, real-ticket trials in progress. The open
work list is the shelf [TODO.md](../../TODO.md); version history is
in [CHANGELOG.md](CHANGELOG.md).

![easy-helix 2.0 loop](diagrams/easy-helix-loop-v2.svg)

The 2.0 loop, animated: Plan once, Build twice around the discoveries queue, exit on a stop condition, accepted → Done. ([Diagram notes](diagrams/README.md); the 1.x diagram is in [archived/v1/](archived/v1/diagrams/))

## Install

From the shelf root:

```bash
python install.py --skill easy-helix
```

or all skills to all hosts with `python install.py`. With Node,
`npx skills add stoneskin/agents-skills --skill easy-helix -g` also
works (`-g` for global — the default scope is the current project;
expect a Medium security-scan prompt because this skill ships
scripts and hooks, review and proceed). Use one installer per
machine: mixing both leaves two copies of the skill and hosts may
load the stale one. Details in the shelf README's Install section. Companions it
uses when present (none are hard dependencies): `jira` or
`github-issues` for tickets, `todo` for deferred options,
`requesting-code-review` for the high-risk second review.

Two external tools plug in the same optional way (not on this shelf):
[open-memex](https://github.com/stoneskin/open-memex), a local-first
memory plugin, feeds the session-start memory list and receives
Retrospective lessons worth keeping; [graphify](https://github.com/Graphify-Labs/graphify)
builds a queryable code graph the Gather step can consult (CLI only,
built on request, never committed). The flow runs without either.

## Optional host hooks

Two deterministic wirings, both optional — the flow works by
instruction alone. See [references/host-hooks.md](references/host-hooks.md):

- **Session start**: inject open TODO items (and optionally a memory
  list) at session start (`scripts/session_start.py`).
- **Mid-work trigger reminder**: while an approved plan is being
  implemented (`.easy-helix/active` marker present), append a
  one-line "scope change → re-enter Gate 1/Gate 2" reminder to every
  user message (OpenCode plugin in `hooks/`, Copilot CLI script in
  `scripts/trigger_reminder.py`).

## Layout

- `SKILL.md` — the flow itself (the only required file)
- `references/` — spec/plan templates, AGENTS.md rules, host hooks
- `scripts/` — preflight check, session-start and trigger-reminder hooks
- `hooks/` — OpenCode trigger-reminder plugin
- `diagrams/` — the animated 2.0 loop diagram
- `archived/` — superseded 1.x diagram and notes, kept for reference
- `tests/` — stdlib unittest for the scripts
