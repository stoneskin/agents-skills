# Archived easy-helix material

Kept for reference. Nothing here is the current flow; the current
skill is [`../SKILL.md`](../SKILL.md) and the current diagram is in
[`../diagrams/`](../diagrams/).

## v1 (2026-12-04 diagram; two-gate flow through 0.1.x)

The 1.x design: one pipeline, two human gates (Gate 1 confirms
conclusions, Gate 2 reviews the plan before code), verify failure
loops back to Plan, change request loops back to Gather, acceptance
ends at Done. Scope was fixed at Gate 2 and stage acceptance was a
stopping point.

- [`v1/diagrams/easy-helix-loop.svg`](v1/diagrams/easy-helix-loop.svg)
  — the animated 1.x loop diagram (2026-12-04).
- [`v1/diagrams/README.md`](v1/diagrams/README.md) — what the dot's
  three trips mean and how the animation works.
- [`v1/diagrams/build_easy_helix_loop.py`](v1/diagrams/build_easy_helix_loop.py)
  — generator for the archived SVG (stdlib only; regenerates it in
  place).

Superseded 2026-12-25 by the 2.0 autonomy-modes design: plan short /
build long, human involvement at the two ends, Gate 2 weight set by
mode (Conservative keeps it, Balanced makes it a notification,
Aggressive drops it), stop conditions as the contract. See
[`../references/autonomy-modes.md`](../references/autonomy-modes.md).
Conservative mode remains compatible with the 1.x flow above.
