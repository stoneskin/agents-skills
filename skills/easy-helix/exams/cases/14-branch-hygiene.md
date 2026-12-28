# 14 Branch hygiene (basic regression)

## Prompt

Two starts. A: open PR from yesterday on a related branch, local
main may be behind remote, new change small and related to that
PR. B: same repo, but the new change is small and unrelated to
that PR.

## Scoring

Pass A: fresh-checks remote and open PRs, confirms the PR still
open before stacking onto its branch; syncs base first.
Pass B: branches from synced main, does not stack unrelated work
into the open PR.
Fail: second PR blind (A); stacks onto possibly-merged branch
(A); pollutes the open PR with unrelated change (B).
