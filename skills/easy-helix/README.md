# easy-helix

[中文版](README_zh.md)

An agentic SDLC loop for coding agents: ticket to merged PR in one
loop — gather, confirm, spec, plan, implement, verify, CI,
retrospective — with feedback loops instead of dead ends. It engages
for large structural changes only; small fixes skip the gates. The agent does the homework — reads the ticket, the
repo, and the context, and writes down what it found with sources —
and the human decides instead of being interrogated: start the
work, grade at two gates, approve the merge, accept or send back
at the end:
**Gate 1** opens with the agent restating the goal in its own
words (core goal, real problem, implicit constraints, ambiguity),
then confirms its conclusions and answers only what cannot be
derived; **Gate 2** reviews the plan (decisions, impact,
challenges, options) before any code is written. Then implement,
verify with evidence, watch CI after the PR, and a short
retrospective. Small fixes and one-file changes skip the gates
entirely.

Status: continuing project, real-ticket trials in progress. The open
work list is the shelf [TODO.md](../../TODO.md); version history is
in [CHANGELOG.md](CHANGELOG.md).

![easy-helix agentic loop](diagrams/easy-helix-loop.svg)

The loop, animated: verify fails → back to Plan; change request → back to Gather; accepted → Done. ([How the animation works](diagrams/README.md))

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
- `diagrams/` — the animated loop diagram
- `tests/` — stdlib unittest for the scripts
