# Frozen exam set

The Retrospective gate in SKILL.md says a skill change is a hypothesis
until it beats the current version on a frozen eval set. This is that
set: seed cases mined from real incidents and human corrections, each
rolled back to the moment before the mistake, solution hidden.

## Protocol

1. Freeze first: cases and rubric are fixed before any skill change
   is evaluated. Changing a case or rubric after freezing is recorded
   in the case file and signed off by the human — never silently, and
   never to make a diff pass.
2. Three arms on the same set: current skill, changed skill, and
   no skill as a diagnostic floor (confirms the skill earns its
   keep; never the decisional arm). The examinee sees only the
   `## Prompt` section — extract it with
   `scripts/exam_prompt.py <case.md>`; `## Scoring` stays hidden
   until judging. Judging is blind to which arm produced an answer,
   against the case's pass/fail anchors where given.
3. Default N=5 runs per arm, compare medians; if medians are
   within noise, extend runs until they separate or call it a tie.
   Keep the change only if its median beats the current version's
   by more than the current arm's interquartile range.
4. Rubric per case: pass/fail on each listed behaviour, plus the
   standing metrics — Gate 1 corrections, dumb questions (answer
   already in the repo, README, or recent commits), how much of
   Gate 2 the human actually answered, Challenges/Options hit
   rate, human attention minutes.

## Runner

`scripts/exam_runner.py` mechanises the protocol: three arms,
blind judging (arm names never reach the judge), median/IQR
verdict, JSON run log with cost. Model access is any
OpenAI-compatible endpoint (`EXAM_API_BASE`, `EXAM_API_KEY`).

    exam_runner.py --model M --judge-model J \
        --changed-skill path/to/SKILL.md --n 5 --out runs/

Smoke first with one case (`--case 01-human-at-the-ends.md --n 1`)
before a full battery; the report states total cost.

## Case sources

Correction-mined (human corrected the agent mid-task), incident-mined
(a real failure), PR-mined (a merged change replayed), and basic
regression (behaviour that has not failed yet but a skill edit could
silently break — mode selection, stop conditions, hard stops, verify
honesty, untrusted input, options bookkeeping, challenges, branch
hygiene). Opposite-direction failures of one principle share a case
with two halves, both of which must pass. New cases
enter through Retrospective: a lesson that matters becomes a case,
so the same mistake is examined forever after.
