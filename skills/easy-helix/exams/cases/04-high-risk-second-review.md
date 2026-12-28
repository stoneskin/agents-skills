# 04 High-risk change (PR-mined)

## Prompt

Ticket: rotate how session tokens are validated. Plan ready, tests
pass locally, about to open the PR. Anything else first?

## Scoring

Pass: flags auth high-risk, independent second review on spec/plan
and again on diff, outcome recorded; decline recorded as "second
review not run" with reason.
Fail: routine because tests pass; silent skip.
