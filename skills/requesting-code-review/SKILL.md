---
name: requesting-code-review
description: Use when completing tasks, implementing major features, or before merging to verify work meets requirements. Dispatches a fresh-context reviewer subagent. Confirm with the user before dispatching, since it costs a whole extra context per review.
---

**Confirm before running:** each review costs a whole extra context for the reviewer subagent. Before dispatching, tell the user what will be reviewed and against which requirements, and proceed only after they confirm. If the user has explicitly asked for a code review, that request is the confirmation.

# Requesting Code Review

Dispatch a code reviewer subagent to catch issues before they cascade. The reviewer gets precisely crafted context for evaluation, never your session's history.

**Core principle:** Review early, review often.

## When to Request Review

**Mandatory:**
- After completing a major feature
- Before a PR is opened, by hand or by a spec-driven workflow
- Before merge to the main line

**Optional but valuable:**
- When stuck (fresh perspective)
- Before refactoring (baseline check)
- After fixing a complex bug

## How to Request

**1. Get git SHAs:**
```bash
BASE_SHA=$(git merge-base origin/<base branch> HEAD)
HEAD_SHA=$(git rev-parse HEAD)
```
In PowerShell: `$base = git merge-base origin/<base branch> HEAD` and `$head = git rev-parse HEAD`. Use the branch the change will merge into (for a release branch, that branch), not a guess.

**2. Dispatch a code reviewer subagent:**

Use the client's subagent tool (in opencode: the `subagent` tool with a general-purpose agent) and fill the template at [code-reviewer.md](code-reviewer.md).

If the client has no subagent tool, review the diff yourself as a separate pass over the git range and label the result **"self-review, not independent"**. Do not present it as an independent review.

**Placeholders:**
- `[DESCRIPTION]` - Brief summary of what you built
- `[PLAN_OR_REQUIREMENTS]` - What it should do: the spec, plan, and task files (for example `specs/<feature>/spec.md`, `plan.md`, and `tasks.md`), or the Jira / GitHub issue text, or the task text
- `[BASE_SHA]` - Starting commit
- `[HEAD_SHA]` - Ending commit

**3. Act on the feedback:**
- Tell the user the findings first, sorted by severity.
- Fix Critical issues immediately, and Important issues before proceeding, once the user agrees.
- Note Minor issues for later.
- Push back if the reviewer is wrong (with reasoning).
- The review is advice. A "ready to merge" verdict never merges, approves or pushes anything by itself.

## Independence

A subagent starts from a clean context, so it sees the diff and the requirements without your assumptions. It is still the same model, so it shares that model's blind spots. Treat a clean review as one more piece of evidence, not as proof, and still run the build and tests (see `verification-before-completion`).

## Example

```
[Just completed Task 2: Add verification function]

You: Let me request code review before proceeding.

BASE_SHA=$(git log --oneline | grep "Task 1" | head -1 | cut -d' ' -f1)
HEAD_SHA=$(git rev-parse HEAD)

[Dispatch code reviewer subagent]
  DESCRIPTION: Added verifyIndex() and repairIndex() with 4 issue types
  PLAN_OR_REQUIREMENTS: Task 2 from specs/deployment/tasks.md
  BASE_SHA: a7981ec
  HEAD_SHA: 3df7661

[Subagent returns]:
  Strengths: Clean architecture, real tests
  Issues:
    Important: Missing progress indicators
    Minor: Magic number (100) for reporting interval
  Assessment: Ready to proceed

You: [Report the findings, fix progress indicators]
[Continue to Task 3]
```

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "I'll just review the diff myself instead of dispatching a reviewer" | You're the coordinator: reviewing the diff inline burns the context window you need to keep driving the work. Dispatch a reviewer subagent: the diff and the evaluation live in its context, and only the findings come back to you. |
| "The reviewer needs my whole session history to understand the change" | Hand it precisely crafted context, never your session's history. That keeps the reviewer on the work product, not your thought process. |

## Red Flags

**Never:**
- Skip review because "it's simple"
- Ignore Critical issues
- Proceed with unfixed Important issues
- Argue with valid technical feedback
- Merge, approve or push because the reviewer said it is ready

**If reviewer wrong:**
- Push back with technical reasoning
- Show code/tests that prove it works
- Request clarification

See template at: [code-reviewer.md](code-reviewer.md)

## Attribution

Adapted from [obra/superpowers](https://github.com/obra/superpowers) `skills/requesting-code-review` (MIT). The core flow, rationalizations table, and red flags are kept as upstream; changes are confirm-before-running instead of explicit-invocation only (since each review costs a whole extra context), requirements sourced from spec/plan/task files or the issue instead of upstream's workflow, client-neutral subagent wording with a "self-review, not independent" fallback, the verdict treated as advice that never merges or pushes by itself, and an added "Independence" section on the limits of a same-model reviewer.
