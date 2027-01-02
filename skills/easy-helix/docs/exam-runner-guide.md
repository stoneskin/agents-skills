# Exam runner: purpose, use, and trigger tiers

`scripts/exam_runner.py` mechanises the frozen exam set in
[`exams/`](../exams/README.md). This page explains why it exists,
what it does and does not govern, how to run it, and how it is
triggered today versus how it could be triggered later. The
protocol itself stays in `exams/README.md`; this is the operator's
guide, not a second copy of the rules.

## Purpose: it governs the skill, not the project

Two different quality loops are easy to confuse:

- **Running a project with easy-helix** — Gate 1 sets direction,
  Gate 2 and the Build loop govern that project's quality, and the
  human corrects at the two ends.
- **Changing easy-helix itself** — editing `SKILL.md`, a Gate
  rule, or a reference. Nothing in the Gates judges whether the
  edit made the skill better or worse.

The exam runner fills the second loop. In one line: **the Gates
govern the project; the exam governs the Gates.** A skill change
is a hypothesis until it beats the current version on the frozen
set, and the runner is what makes that sentence executable instead
of aspirational. It is never run as part of ordinary project work.

## Impact

1. **Anti-regression.** Skills degrade by accretion: a rule added
   for one incident quietly breaks behaviour elsewhere. The 17
   frozen cases are a regression suite for judgement, not code —
   a change that breaks a case shows up as a score drop, not as a
   surprise three projects later.
2. **Anti-bloat.** Every rule must earn its context cost. A change
   whose median does not beat the current arm beyond noise is not
   kept, however good it sounds in the diff. Skill reduction by
   measurement, not by taste.
3. **Indirect project effect.** A skill that measurably improves
   produces less rework in the projects run under it. That is the
   only project-level claim; the runner does not review, approve,
   or block any project's code.

## How to use it (three steps)

Only when changing easy-helix itself:

1. **Prepare two arms.** Keep the current `SKILL.md` as the
   current arm (the default) and the edited file as the changed
   arm. Do not edit cases or rubric in the same change — the set
   is frozen before evaluation, and case changes need human
   sign-off recorded in the case file.
2. **Smoke, then run.** One case first to verify the pipe, then
   the full battery:

   ```bash
   export EXAM_API_KEY=...            # any OpenAI-compatible endpoint
   # optional: EXAM_API_BASE=https://openrouter.ai/api/v1 (default)

   python scripts/exam_runner.py --model M --judge-model J \
       --changed-skill path/to/SKILL.md \
       --case 01-human-at-the-ends.md --n 1 --out runs/

   python scripts/exam_runner.py --model M --judge-model J \
       --changed-skill path/to/SKILL.md --n 5 --out runs/
   ```

   Pick the examinee model to match the model that actually runs
   projects under the skill, and a strong model as judge —
   judging stability is the bottleneck. `--current-skill` overrides
   the current arm when comparing two non-default versions.
3. **Read the verdict.** The report prints per-arm `n`, median and
   IQR, a verdict, and total cost; the full JSON run log (every
   answer, score, judge reason, usage, and any failure — failures
   are recorded, never silently dropped) lands in `--out`.
   `keep` means the changed median beat the current median by more
   than the current arm's IQR. Anything else is "do not keep":
   revert the edit or improve it and re-run. Attach the verdict to
   the skill-change PR so the reviewer sees the number, not a
   claim.

## Protocol summary

Full text in [`exams/README.md`](../exams/README.md). The shape:

- **17 frozen cases** mined from real incidents, human
  corrections, merged PRs, and basic-regression behaviours, each
  rolled back to the moment before the mistake with the solution
  hidden.
- **Three arms** on the same set: current skill, changed skill,
  and no skill as a diagnostic floor (it confirms the skill earns
  its keep; it never decides).
- **Blind both ways.** The examinee sees only the case's
  `## Prompt`; the judge sees `## Scoring` plus anonymised
  answers — arm names never reach the judge prompt (locked by a
  unit test). Scores are 0..1 per answer against the case's
  pass/fail anchors.
- **N=5 per arm by default**, medians compared; keep only if the
  changed median beats the current median by more than the
  current arm's interquartile range. The IQR margin is the point:
  run-to-run noise must not masquerade as improvement. (The first
  smoke run made this concrete: identical files in both arms
  scored 1.0 vs 0.0 at N=1 on a small model — pure noise, and
  exactly what N=5 plus the IQR bar exists to absorb.)

## Cost

A full battery is 17 cases × 3 arms × N=5 = 255 examinee calls
plus 85 judge calls (one per case per run, scoring all three
arms). The report states the actual total from endpoint usage.
Reference points: the single-case N=1 smoke on a small model cost
$0.0008; a full battery on a small model is on the order of $0.2;
frontier examinee/judge models cost more — estimate from the
smoke run's per-call cost before committing to a full battery on
an expensive pairing. Cost is a reason to choose models
deliberately, not a reason to skip the gate: the battery is
cheaper than one project reworked under a degraded skill.

## Trigger tiers: manual today, two candidates later

1. **Manual (current).** Whoever drives a skill change proposes
   the run; the human approves; the verdict rides on the PR. The
   runner never fires on its own, and ordinary project work never
   triggers it.
2. **Semi-automatic (candidate, not committed).** A CI workflow
   on skill-change PRs runs the battery and posts the verdict as
   a PR comment. It defends against the realistic failure mode —
   forgetting to run it — at a few dimes to a few dollars per PR.
   Worth doing once the first full A/B has validated judge
   consistency; wiring CI around an unvalidated judge automates
   noise.
3. **Self-evolution (end state, not now).** The agent proposes
   skill changes itself, runs the exam, keeps only what passes,
   and the human reads a periodic report. In that world the exam
   is the brake that makes autonomy safe: a change that fails the
   frozen set rolls back automatically. It waits on two
   preconditions — a case set representative of real tickets, and
   a calibrated judge (today the judge's agreement with human
   rulings is unmeasured). Until then, adopting a new trick still
   goes through human confirmation first.

## Baseline run (2027-01-01, first full battery)

First full battery, run as a baseline: the changed arm was the
same `SKILL.md` as the current arm (no pending skill change), so
the run measures the current version plus the noise floor.

- **Setup.** Examinee and judge both
  `mistralai/mistral-small-24b-instruct-2501` (OpenRouter);
  17 cases × 3 arms × N=5 = 255 examinee + 85 judge calls, zero
  errors, about 29 minutes. Total cost **$0.0664**.
- **Scores (n=85 per arm).** Current: median **0.9**, IQR 0.5,
  mean 0.709. Changed (identical file): median **1.0**, IQR 0.5,
  mean 0.743. No-skill: median **0.0**, IQR 0.6, mean 0.322.
  Verdict: do not keep — the identical-file median difference of
  **0.1** is the measured noise floor, and the IQR bar correctly
  blocked it.
- **Cost per solved** (computed from the run log; solved =
  score ≥ 0.5, examinee-side cost only). Current and changed:
  67/85 solved, about $0.0004 per solved. No-skill: 32/85,
  about $0.0001 per solved — cheaper per solve but solves under
  half as many; the skill's context cost buys about 2.1× the
  solved count.
- **Weak cases.** With the skill, cases 04
  (high-risk-second-review), 05 (stale-marker), and 06
  (permission-rubber-stamp) sat near median 0.5; on 06, 13, and
  14 the no-skill arm matched or beat the skill arms. Per-case
  N=5 medians are still noisy (identical arms differed by 1.0 on
  cases 11 and 15), so treat per-case readings as leads to
  inspect, not conclusions; the aggregate median is the stable
  number.
- **Caveat.** The judge was the same small model as the
  examinee, against this guide's own advice to judge with a
  strong model. This is a cheap baseline: absolute scores are
  not meaningful, the noise floor (IQR 0.5, identical-file diff
  0.1) and the skill-vs-no-skill gap are. For a real skill A/B,
  re-run the baseline with a strong judge before comparing.
- **Log.** Full JSON run log (every answer, score, judge reason,
  usage) kept with the operator's agent-evolution records as
  `exam-runs/exam-run-20270102-015242.json`, not in this repo.

## Limits, stated plainly

- The exam measures behaviour on 17 cases, not wisdom. A change
  can pass and still be wrong for situations the set does not
  cover; new lessons enter as new cases through Retrospective.
- The judge is a model. Blind judging and anchors reduce bias;
  they do not eliminate it. Judge calibration against historical
  human rulings is open work.
- Coverage is easy-helix only. The other shelf skills have no
  frozen set yet; this runner is the template when they get one.
