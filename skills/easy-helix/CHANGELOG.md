# Changelog

Versions match `index.json` at the shelf root. Bump the version and
add the entry in the same PR that changes the skill.

## 0.1.5 (unreleased)

- Autonomy modes design note (`references/autonomy-modes.md`):
  plan short / build long, human involvement at the two ends;
  Conservative / Balanced / Aggressive modes set how far Build
  ranges; Gate 2 shrinks with system maturity, Gate 1 and
  irreversible-act approval never do; stop conditions are the
  contract. SKILL.md Gate 2 section points at it.

## 0.1.4 (unreleased)

- Gate 1 message opens with a goal restatement block (core goal,
  real problem, implicit constraints, ambiguity — in the agent's
  own words, corrected before any plan content), so a misunderstood
  goal surfaces before the spec is written.

## 0.1.3 (unreleased)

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
