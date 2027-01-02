# Changelog

Versions match `index.json` at the shelf root. Bump the version and
add the entry in the same PR that changes the skill.

## 2.0.6 (2027-01-02)

- Memory is part of the loop: Preflight now checks for a memory
  tool and, if none is available, says so once and points at the
  open-memex plugin (installs separately). Installer prints the
  same reminder when easy-helix is selected. README embeds the
  detailed inner-loop diagram alongside the 2.0 macro diagram.

## 2.0.5 (2026-12-28)

- Exam set review round (multi-model jury): protocol pins N=5
  default with extension, win = median beyond current arm's IQR,
  dumb-question defined, no-skill arm diagnostic, blind judging
  with anchors. Case 2 split back; permission case rewritten as
  mid-task behaviour; mode case single correct answer; injection
  case subtler; leading prompts removed; branch case gains the
  unrelated-change inverse; new Plan-short and in-direction-decide
  cases. 17 cases.

## 2.0.4 (2026-12-27)

- Frozen exam set built: `exams/` with protocol (freeze first,
  three arms, medians) and 14 cases: incident/correction-mined (opposite-direction
  pairs merged into two-half cases) plus basic regression; `scripts/exam_prompt.py` extracts the prompt
  without leaking scoring.

## 2.0.3 (2026-12-27)

- Marker v2: `.easy-helix/active` is `key=value` (spec, status,
  heartbeat, owner, pr). Hooks route by status — paused gets a
  light reminder, done prompts deletion, running with a stopped
  heartbeat is stale and points at the recorded PR for a merge
  check. Crashed vs shelved vs finished are now distinguishable.

## 2.0.2 (2026-12-27)

- Stale-marker recovery: `.easy-helix/active` carries an ISO
  timestamp; both trigger hooks prompt to clear it when over
  7 days old instead of nagging forever.
- Rule retirement in Retrospective; check negative control in
  the Verify test check.

## 2.0.1 (2026-12-25)

- Permission model: allow most, ask where it matters — rules lock
  the irreversible line, model judgment covers the grey zone.
  Copilot wiring in `references/host-hooks.md`.

## 2.0.0 (2026-12-25)

- Autonomy modes: plan short / build long. Human involvement moves
  to the two ends — Gate 1 (goal, direction, mode, stop conditions)
  and acceptance; Gate 2 becomes a switch set by mode (Conservative
  reviews the plan, Balanced notifies, Aggressive drops it).
  Reducing Gate 2 is a sign of maturity; Gate 1 and irreversible-act
  approval never shrink. The contract is direction + stop
  conditions, not fixed scope; Build queues discoveries and keeps
  going, stage reports are checkpoints not stops. Design note:
  `references/autonomy-modes.md`. Conservative mode is compatible
  with the 1.x flow. Version jumps to 2.0.0 because the mental
  model changed (power distribution), not because it is finished —
  trials continue.
- New 2.0 macro loop diagram (`diagrams/easy-helix-loop-v2.svg`);
  the detailed inner-loop diagram stays alongside it — two scales
  of the same loop. Plan is itself a mini loop; Build streams
  status and accepts correction at any time; Aggressive mode
  self-improves.

## 0.1.4 (2026-12-24)

- Gate 1 message opens with a goal restatement block (core goal,
  real problem, implicit constraints, ambiguity — in the agent's
  own words, corrected before any plan content), so a misunderstood
  goal surfaces before the spec is written.

## 0.1.3 (2026-12-19)

- Mid-work trigger reminder hooks: while `.easy-helix/active` exists
  (written at Implement, deleted when the merge is confirmed), every
  user message gets a one-line "scope change → re-enter Gate 1/Gate 2"
  reminder — OpenCode `chat.message` plugin (`hooks/`) and Copilot
  CLI `userPromptTransformed` script (`scripts/trigger_reminder.py`).
- README (English + Chinese) and this changelog.

## 0.1.2 (2026-12-19)

- Session-start hook no longer prints `todo: None` / `memory: None`
  when a command succeeds with empty output; regression test added.

## 0.1.1 (2026-12-18)

- Retrospective gate: a change to this skill must pass a frozen eval
  set (past tickets, solution hidden, three arms) before it is kept.

## 0.1.0 (2026-12-16)

- First shelf publication as a standalone package: SKILL.md,
  references (spec/plan templates, AGENTS.md rules, host hooks),
  preflight and session-start scripts. No dependency on any private
  repo.
