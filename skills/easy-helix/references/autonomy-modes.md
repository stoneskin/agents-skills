# Autonomy modes: plan short, build long

Status: design note, 2026-12-25. Origin: an overnight run where the
agent finished exactly the scope it had defined for itself, reported
success, and stopped — even though the human had said "do as much as
you can" and the results themselves pointed at the next experiment.
The goal was met; the goal was also too narrow. This note records
how easy-helix should handle that.

## The problem

A goal stated at the start is often not yet the real goal. Good
projects are polished over many rounds: build something, learn from
the result, redefine the goal, build again. A workflow that defines
acceptance once and stops when it is met cannot do that polishing —
it optimizes for not straying, at the cost of not growing.

The open question is how much autonomy the agent gets, and how that
amount is defined so both sides know where the boundary is.

## Two phases, different lengths

Split the loop into two kinds of work with different human
involvement:

- **Plan** is a short task — and itself a loop. A plan is rarely
  right in one pass: Plan is a miniature easy-helix loop (gather,
  confirm, draft, challenge, revise) whose goal is a finished plan.
  Human and agent together define what is to be done: goal,
  constraints, what counts as evidence, and — critically — the
  stop conditions (below). This is Gate 1, and it is where human
  attention is spent. The plan loop needs its own done criteria
  (direction agreed, mode and stop conditions written, challenges
  answered) or it polishes forever.
- **Build** is a long task. The agent runs it alone: implement,
  verify, and when results reveal new problems or next experiments,
  queue them and keep going. Stage acceptance is reported, not
  treated as a stopping point. The agent reports status
  continuously; the human may inject a correction at any time, not
  only at the end. If the human is absent, correction simply
  defers to acceptance — the possibility of intervening is always
  open, never required.
- **Acceptance** returns to the human. Reviewing the result is also
  where the next goal gets defined or the current one revised —
  which starts the next Plan.

Human involvement concentrates at the two ends. In the middle, the
human intervenes only when a stop condition fires. This is still
the easy-helix loop; it is the same loop with the gates re-weighted:
Gate 1 (direction) and acceptance (judgment) stay human, Gate 2
(plan review) shrinks as the system matures.

**Reducing or dropping Gate 2 is a sign of maturity, not of
skipping process.** Gate 2 exists because a new system has not yet
earned trust in its plans. After repeated iterations — bugs found
become regression tests, decisions recorded, verification habits
proven — reviewing every plan costs human attention without buying
safety. What never shrinks: Gate 1 direction-setting and human
approval of irreversible acts (merge, deploy, send, spend).

## Three autonomy modes

The mode is chosen at Plan time, per task, and recorded. It sets
how far Build may range before a stop condition fires.

- **Conservative.** Short tasks, new systems, high blast radius.
  Scope is fixed at Plan; acceptance met means stop and report.
  Gate 2 kept. This is the current default flow.
- **Balanced.** Medium tasks, a system with some track record.
  Build completes the agreed tasks, may fix problems it discovers
  and make minor improvements, and runs the obvious next step
  inside the agreed direction; anything that changes direction or
  scope stops for the human. Gate 2 becomes a notification
  (plan posted, agent proceeds unless vetoed).
- **Aggressive.** Long tasks, a mature system, cheap reversibility
  (draft PRs, sandboxes, eval harnesses). The goal may be set
  higher or fuzzier, and the agent is expected to improve the
  application on its own initiative: noticing insufficiencies
  while building and testing, adding improvement goals to the
  queue, and pursuing them inside the direction. Discovered
  problems enter the queue and get solved, results spawn next
  experiments, stage reports do not stop the run. No Gate 2. The
  human returns at acceptance or on a stop condition — or
  intervenes mid-run off the status stream. Self-set goals stay
  bounded by direction, stop conditions and budget, and stay
  visible in the queue; initiative is not licence to wander.

Mode is a property of the task and the system's maturity, not of
the agent's confidence. When in doubt, start one mode lower; a
clean run is the evidence that earns the next mode up. This mirrors
permission practice generally: new agents start with less, widen
with a track record.

## Stop conditions (the real contract)

Autonomy is defined less by what the agent may do than by when it
must stop. At Plan time, write down which of these fire:

1. **Permission wall** — needs credentials, admin rights, or access
   the human has not granted.
2. **Irreversible act** — merge, deploy, send, spend, delete.
   Prepared and reported; executed only on human approval.
3. **Genuine fork** — two directions with materially different
   outcomes and no evidence to choose between them. Present
   options with a recommendation; do not pick silently.
4. **Premise broken** — results contradict an assumption the Plan
   rested on. Stop and re-plan rather than patch around it.
5. **Budget** — time, cost, or step limit agreed at Plan time.

Everything not on this list is the agent's to handle, including
problems nobody foresaw. "The stage acceptance passed" is never by
itself a stop condition outside Conservative mode.

## What this changes in practice

- Dispatching long work: write direction + stop conditions, not a
  fixed scope with a finish line.
- Reporting: stage results are checkpoints in a stream, each with
  "what I found, what I queued next" — not a completion claim. The
  stream is also the human's correction channel: a correction can
  land at any checkpoint (or between them) and Build re-plans
  around it; silence means continue, not approval of every step.
- Acceptance: the human judges the result and the queue; redefining
  the goal there is normal, not a failure of the first Plan.
- Retrospective: record which mode ran, which stop conditions
  fired, and whether the mode was right. That record is how the
  next task's mode gets chosen on evidence.

## Permissions: allow most, ask where it matters

Host permission prompts are the same problem in miniature. A host
that asks about almost everything does not make the human a
gatekeeper; it makes them a rubber stamp pressing Enter, and the
gatekeeping quietly stops happening while the agent stalls. Approval
fatigue destroys the signal the prompts were meant to create.

So the permission model mirrors the modes: allow most, ask only
where asking carries information. Two layers:

- **Rules (deterministic).** Reversible and inside the agreed
  direction: auto-allow, no prompt. Irreversible (push, merge,
  delete, send, publish, change shared config) or outside the
  direction: always ask. This layer is written down — host deny
  rules, hard stops — and never depends on model discretion. It is
  the stop-conditions list enforced by the host.
- **Model judgment (the grey zone).** What the rules do not cover,
  the model assesses itself and asks only when the risk warrants
  it (Copilot's assisted permissions are this shape). Model
  judgment can be wrong, so it governs the grey zone only — never
  the irreversible line.

Without this, a long Build is unusable: the human becomes the
bottleneck the loop was designed to remove. Host wiring is in
[host-hooks.md](host-hooks.md#permissions-allow-most).

## Open questions

- Mode selection: human picks at Plan, or agent proposes from
  maturity signals (iterations completed, regression coverage,
  reversibility) and human confirms? Leaning: agent proposes,
  human confirms — options-first, as elsewhere.
- Does Balanced need a time-boxed veto window for the plan
  notification, or is proceed-unless-vetoed enough when the human
  is away? A veto window reintroduces waiting; proceed-and-report
  risks building on a plan the human would have changed. Probably
  depends on reversibility of the first build step.
- How does the queue of discovered problems persist across sessions
  so Build can resume after acceptance without re-deriving it?
  (Backlog file in the repo is the current candidate.)
