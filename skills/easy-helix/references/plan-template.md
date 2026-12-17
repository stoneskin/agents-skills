# Implementation Plan: [FEATURE]

**Branch**: `[###-feature-name]` | **Date**: [DATE] | **Spec**: [link]

**Input**: Feature specification from `specs/[###-feature-name]/spec.md`

<!--
  How to use this template (easy-helix step 4):
  - Keep only the sections that apply; delete the rest.
  - The four review blocks (Decisions, Assumptions, Impact, FR coverage)
    and Challenges sit at the TOP, before the summary: they are what
    Gate 2 reviews.
  - Create research / data-model / contracts files only when they hold
    real content.
  - The spec covers the whole ticket; the plan may split phases. State
    which phase this run implements; later phases get a plan section
    but no tasks.
-->

## Decisions for your review

At most 5. Each: the decision, the risk, what changes if it is wrong.
Include the proposed branch name.

1. [Decision] — risk: [what breaks]; if wrong: [what changes].

## Assumptions

- [Assumption the plan depends on, stated so the user can confirm or
  veto it]

## Impact

Before Gate 2, not after:

- **Environments reached**: [which environments this change reaches]
- **Consumers**: [alarms, monitors, dashboards, scripts or other
  consumers that read what this change alters — evidence (`file:line`)
  or "none found" with what was searched. A change that alters what is
  counted or logged must name the alarms that count it.]
- **Undo**: [how to undo the change, or "not reversible" and why]

## FR coverage

| FR | Covered by |
|---|---|
| FR-001 | [plan section or task id] |

An uncovered FR is a defect; fix it before presenting the plan.

## Challenges

Exactly 3, attacking this plan. Each one line: the way it could be
wrong, with evidence or the word "unchecked", plus options in the form
`agree / change the plan to X / I don't know`. Use these three: the
premise most likely to be wrong; the assumption verified least; what
the ticket did not say but the work depends on. Do not repeat a
Decisions-for-review item. If you cannot find three real ones, write
fewer and say so.

1. [Challenge] — [evidence or "unchecked"] — agree / change the plan
   to [X] / I don't know

## Summary

[Primary requirement from the spec + the technical approach]

## Architecture Overview *(include if the change adds or moves components)*

[Components introduced or changed, new service boundaries, data
models or API contracts. A diagram is welcome; keep it to what the
plan actually changes.]

## Technical Context

**Language/Version**: [e.g. Python 3.11, or NEEDS CLARIFICATION]

**Primary Dependencies**: [e.g. FastAPI, or NEEDS CLARIFICATION]

**Storage**: [if applicable, or N/A]

**Testing**: [e.g. pytest, or NEEDS CLARIFICATION]

**Target Platform**: [e.g. Linux server, or NEEDS CLARIFICATION]

**Project Type**: [library / cli / web-service / mobile-app / other]

**Performance Goals**: [domain-specific, or NEEDS CLARIFICATION]

**Constraints**: [domain-specific, or NEEDS CLARIFICATION]

**Scale/Scope**: [domain-specific, or NEEDS CLARIFICATION]

## Project Structure

### Documentation (this feature)

```text
specs/[###-feature]/
├── spec.md
├── plan.md              # This file
├── tasks.md             # Minimal task list (see below)
└── verification-report.md
```

Add `research.md`, `data-model.md` or `contracts/` only when they
hold real content.

### Source Code

[The concrete layout this feature touches, with real paths. Delete
this section if the change creates no new structure.]

**Structure Decision**: [why this layout, referencing the real
directories above]

## Tasks

`tasks.md` sits next to this plan: a flat list of the edits acceptance
needs, lines exactly:

```text
- [] T001 [P] [US1] <description> <exact file path>
```

No task packages, lanes or workstream tables. `[P]` marks tasks that
can run in parallel; `[US1]` ties the task to a user story.

## Complexity Tracking

> Fill ONLY if the plan adds complexity that must be justified.

| Complexity added | Why needed | Simpler alternative rejected because |
|---|---|---|
| [e.g. a new service] | [current need] | [why the simpler option fails] |
