# TODO

Open work on the shelf skills, mostly easy-helix (the AI SDLC loop). Team and company planning lives elsewhere; this file holds only what is about the skills themselves.

## easy-helix

- [ ] Run 1–2 real-ticket trials of different types (pure code, runnable tests, unseen, finishable in one session) and record the human's minutes. Biggest unverified item: implement and verify on real code. Measure Gate 2 in particular — how much of the checklist / challenges / O-L-N / specs-choice the human actually answers versus a bare `Y` — plus challenge quality (real vs softball) and the high-risk hit rate. On the same ticket, check the todo skill: Gate 1 lists the global TODO items; with only a global file no project `TODO.md` is created.
- [ ] Auto-trigger on mid-work changes: when the user states a new requirement, changes an earlier decision, or adds an idea during a large structural implementation, run the easy-helix flow (Gate 1 confirm, Gate 2 plan) without waiting to be told. Inside the approved Scope the agent still decides; outside Scope, overturning a decision, or non-trivial work triggers it. A change amends the current spec/plan/tasks, no new feature dir. First step is the trigger rule in global instructions + skill description (done); next, check whether an OpenCode hook/plugin can inject the flow deterministically instead of relying on the model noticing.
- [ ] Compaction drops standing rules: OpenCode auto-compacts long sessions and the summary is lossy — a rule that lives only in memory got dropped and behaviour reverted. Hard rules now live in global instruction files (re-sent every request, so they survive compaction); still open is the verification test: new session, `/compact`, then confirm the standing rule still holds.
- [ ] Close the loop after Verify, exercised on a real ticket: step 8 "After the PR" exists (CI watch with one fix loop, merge confirmed on the user's word, deploy confirmation, one-time post-deploy check of the Impact alarms) but has not run end-to-end on a real change yet. Keep open until a trial ticket exercises it.
- [ ] Build the frozen exam set behind the Retrospective gate: past merged changes and historical tickets with the solution hidden, so a change to the skill or its rules must prove it improves outcomes beyond run-to-run variance before it is kept. The gate text is in the skill; the exam set itself is not built yet.
- [ ] Version bookkeeping: bump the easy-helix version in `index.json` for the session-start hook fix once it merges (deferred as non-urgent).

- [ ] Redraw the loop diagram (`skills/easy-helix/diagrams/easy-helix-loop.svg`, moved from private notes 2026-12-19) once trial runs settle the flow: the current version predates Challenges, the After-the-PR step, and the Retrospective.

## Done

- [x] jira skill rebuilt generic (2026-12-18): bundled scripts, env vars or a credentials file, custom CA bundle for TLS-inspecting proxies; live-verified against a real Jira.
- [x] Eval Loop frozen-exam gate added to easy-helix Step 9 (2026-12-18).
