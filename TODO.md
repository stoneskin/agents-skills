# TODO

Open work on the shelf skills, mostly easy-helix (the AI SDLC loop). Team and company planning lives elsewhere; this file holds only what is about the skills themselves.

## easy-helix

- [ ] Run 1–2 real-ticket trials of different types (pure code, runnable tests, unseen, finishable in one session) and record the human's minutes. Biggest unverified item: implement and verify on real code. Measure Gate 2 in particular — how much of the checklist / challenges / O-L-N / specs-choice the human actually answers versus a bare `Y` — plus challenge quality (real vs softball) and the high-risk hit rate. On the same ticket, check the todo skill: Gate 1 lists the global TODO items; with only a global file no project `TODO.md` is created.
- [ ] Auto-trigger on mid-work changes: tier 1 built 2026-12-19 — a one-line reminder injected on every user message while `.easy-helix/active` exists (OpenCode `chat.message` plugin; Copilot CLI `userPromptTransformed` script; see `skills/easy-helix/references/host-hooks.md`). Still open: verify the Copilot hook on a real install (Windows), observe in trials whether the reminder changes behaviour, and decide on tier 2 (scope-guard edit blocking via `tool.execute.before` / `preToolUse`) from trial data on how often the model actually misses a scope change.
- [x] Stale-marker recovery for `.easy-helix/active`: the marker is the loop-as-data record (Loop Backlog pattern — the current instruction sits as data between Start and Run so a person can approve it), so the harness owes a consistency rule for a started-but-never-finished loop. Today a marker left behind by a crashed session or an unconfirmed merge keeps injecting the reminder forever. Fix: stamp the marker with ticket id and timestamp; at injection time, if the marker is older than N days or its PR is already merged, prompt to clear it instead of nagging. Source: Mijuraaa, "Loop Backlog – Design Patterns for AI Agents" (2026-12-20), flagged 2026-12-21; Implemented 2026-12-27: marker carries an ISO timestamp (line 2); both hooks inject a clear-it prompt when it is over 7 days old. Copilot real-install verification still open above.
- [ ] Compaction drops standing rules: OpenCode auto-compacts long sessions and the summary is lossy — a rule that lives only in memory got dropped and behaviour reverted. Hard rules now live in global instruction files (re-sent every request, so they survive compaction); still open is the verification test: new session, `/compact`, then confirm the standing rule still holds.
- [ ] Close the loop after Verify, exercised on a real ticket: step 8 "After the PR" exists (CI watch with one fix loop, merge confirmed on the user's word, deploy confirmation, one-time post-deploy check of the Impact alarms) but has not run end-to-end on a real change yet. Keep open until a trial ticket exercises it.
- [x] Build the frozen exam set behind the Retrospective gate: past merged changes and historical tickets with the solution hidden, so a change to the skill or its rules must prove it improves outcomes beyond run-to-run variance before it is kept. Built 2026-12-27: `skills/easy-helix/exams/` — protocol plus 8 seed cases (incident/correction/PR-mined); expand from Retrospective lessons and real-ticket trials.

- [ ] Shadow-mode rollout for new automation (e.g. tier-2 scope-guard edit blocking): manual run first, then shadow mode (evaluate only, no actions; align miss/false-alarm rate against human decisions), then automate; pause if the rollback rate rises; rerun the eval set whenever rules, skills, or the model change. Source: Anthropic, "The path to an AI-native SDLC: where and how to start" (2026-12-17).
- [x] Correction-mined eval cases: scan session records for where the human corrected the agent mid-task; those corrections are ready-made eval cases for the frozen exam set, complementing PR-mined and ticket-mined exams. Same source as above.
- [x] Rule retirement: when a lint/test/hook covers a written rule, delete the corresponding MD line and keep only intent and why (a line in MD is a request; a failing build is a check). Trigger on Retrospective / rule audit, not a separate process. Source: Addy Osmani / dotey "shift left" (2026-12-27).
- [x] Check negative control: every new check (test/lint/hook/gate) ships with evidence it fails when the fix is removed, and it must catch the error class, not just this instance. Applies to delegation acceptance criteria too. Source: Addy Osmani / dotey "shift left" (2026-12-27).

## Done

- [x] Loop diagram redrawn for 2.0 (2026-12-25): plan short / build
  long, Gate 2 switch by autonomy mode, discoveries queue, stop
  conditions exit to acceptance. Detailed inner-loop diagram kept
  alongside — two scales of the same loop.

- [x] easy-helix 0.1.2 (2026-12-19): version bump for the session-start hook fix.

- [x] jira skill rebuilt generic (2026-12-18): bundled scripts, env vars or a credentials file, custom CA bundle for TLS-inspecting proxies; live-verified against a real Jira.
- [x] Eval Loop frozen-exam gate added to easy-helix Step 9 (2026-12-18).
