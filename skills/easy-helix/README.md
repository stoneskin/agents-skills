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
conditions; Plan itself loops until the plan is done. **Gate 2**
is a switch set by mode — Conservative reviews the plan before
code, Balanced notifies and allows minor fixes, Aggressive drops
it and improves the application on its own initiative. **Build**
is long and agent-only: implement, verify with evidence, queue
discoveries and improvement goals, keep going; status streams out
and the human may inject a correction at any time. The human returns at acceptance (or on
a stop condition), approves the merge, and accepts, sends back, or
redefines the goal for the next loop. Reducing Gate 2 is a sign of
maturity; Gate 1 and irreversible-act approval never shrink. See
[references/autonomy-modes.md](references/autonomy-modes.md).

Status: continuing project, real-ticket trials in progress. The open
work list is the shelf [TODO.md](../../TODO.md); version history is
in [CHANGELOG.md](CHANGELOG.md).

Changes to this skill must pass its own frozen exam set before they
are kept. First full baseline (2027-01-01, 17 cases × 3 arms × N=5,
small model, $0.0664 total): median **0.9** with the skill vs **0.0**
with no skill; identical-file control put the noise floor at 0.1.
See the [exam protocol](exams/README.md) and the
[baseline record](docs/exam-runner-guide.md) for caveats.

![easy-helix 2.0 loop](diagrams/easy-helix-loop-v2.svg)

The 2.0 macro loop, animated: Plan iterates until the plan is done, Build loops around the discoveries queue while status streams to the human on call, exit on a stop condition, accepted → Done. The detailed inner-loop diagram is kept alongside it — two scales of the same loop. ([Diagram notes](diagrams/README.md))

![easy-helix detailed inner loop](diagrams/easy-helix-loop.svg)

The detailed loop: gather → Gate 1 → spec → plan → Gate 2 switch → implement → verify, with the discoveries queue, status stream, and the Memory / Skills / Human rail. Same 2.0 loop, step by step.

## Install

From the shelf root:

```bash
python install.py --skill easy-helix --with-memory
```

`--with-memory` also installs the open-memex memory plugin; memory is part of this loop (session-start recall, Retrospective lessons).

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

## What a run looks like (illustrative example)

Fictional ticket, real formats — this is the shape of the messages,
condensed. The human types one line:

> `run easy-helix on PROJ-123` — "Add rate limiting to the public API."

The agent reads the ticket and the repo first, then sends **Gate 1**,
one confirm message:

> **Goal restatement.** Core goal: stop abuse of the public API
> without breaking paying customers. Real problem underneath: one
> noisy client can starve everyone else; nobody wrote down whether
> limits are per key, per IP, or per account. Ambiguity: "rate
> limiting" could mean a hard cap, a burst allowance, or both.
>
> **A. What I read**
> 1. Public API has no throttling today. Source: `src/api/middleware.ts:41`
> 2. API keys already carry a plan tier. Source: `src/auth/keys.ts:18`
> 3. Acceptance: abusive client gets 429s, normal traffic unaffected.
>    Source: ticket, Acceptance section.
>
> **B. Need your input**
> B1. Limit key: A) per API key (recommended — tier already exists,
> one lookup) B) per IP (simpler, punishes shared NAT) C) both.
>
> **C. Defaults unless you veto:** token bucket, 100 req/min free
> tier, `Retry-After` header on 429, limits in config not code.
>
> **D. Mode and stop conditions:** Balanced proposed (one subsystem,
> reversible by config). Stops: permission wall, irreversible act,
> broken premise, budget 2 hours.
>
> Reply `Y` to confirm, `B1: B` to pick another option, `N2: ...`
> to correct a row, `D: Conservative` to change the mode.

One reply — `Y` — and the agent writes the spec and plan, then posts
**Gate 2** as a Balanced notification (it proceeds unless vetoed):
spec/plan/tasks paths, Decisions with risks, Impact with a way to
undo, three Challenges, Options not planned (one line each: what,
why, cost — reply `O1` to add, `L2` to defer, `N3` to never do it),
and the five-line checklist self-checked. During **Build**, status
streams as checkpoints; a discovery ("the legacy client retries
without backoff — queued, added a jitter note to the plan") goes in
the queue and work continues. At **acceptance** the human gets the
result plus the queue: a verification report (each requirement:
implemented where, tested how, evidence, status — anything not run
says "not run"), CI state, and the discoveries list to accept, send
back, or turn into the next goal.

Small fixes never see any of this: they are done directly, no gates.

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
- `scripts/` — preflight check, session-start and trigger-reminder hooks, exam runner
- `exams/` — frozen exam set gating changes to the skill itself ([protocol](exams/README.md))
- `docs/` — operator guides, starting with the [exam runner guide](docs/exam-runner-guide.md) (purpose, use, trigger tiers, cost)
- `hooks/` — OpenCode trigger-reminder plugin
- `diagrams/` — animated loop diagrams at two scales (2.0 macro + detailed inner loop)
- `archived/` — what changed from 1.x, kept for reference
- `tests/` — stdlib unittest for the scripts
