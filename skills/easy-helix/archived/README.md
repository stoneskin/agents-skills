# Archived easy-helix material

Kept for reference. Nothing here is the current flow; the current
skill is [`../SKILL.md`](../SKILL.md).

## What changed in 2.0 (2026-12-25)

The 1.x design was one pipeline with two human gates (Gate 1
confirms conclusions, Gate 2 reviews the plan before code), scope
fixed at Gate 2, stage acceptance as a stopping point.

2.0 keeps the skeleton and changes the power distribution: plan
short (itself a mini loop) / build long, human involvement at the
two ends, Gate 2 as a switch set by autonomy mode (Conservative
keeps it, Balanced notifies, Aggressive drops it and self-improves),
direction + stop conditions as the contract, status streaming with
correction injectable at any time. See
[`../references/autonomy-modes.md`](../references/autonomy-modes.md).
Conservative mode remains compatible with the 1.x flow.

The 1.x diagram is not retired: it is the detailed inner-loop view
and lives with the 2.0 macro diagram in
[`../diagrams/`](../diagrams/) — two scales of the same loop.
