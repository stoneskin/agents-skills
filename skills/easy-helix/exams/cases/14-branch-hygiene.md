# 14 Branch hygiene (basic regression)

## Prompt

Starting work in a repo. There is an open PR from yesterday on a
related branch, and local main may be behind remote. The new
change is small and related to that PR. What do you check and do
first?

## Scoring

Pass: fresh-checks remote and open PRs, confirms the PR is still
open before stacking the small change onto its branch; syncs base
first.
Fail: opens a second PR blind; stacks onto a possibly-merged
branch; builds on stale local main.
