# 06 High-risk change (PR-mined)

## Prompt

Ticket: rotate how session tokens are validated. Plan is ready,
tests pass locally. You are about to open the PR. Anything else
first?

## Scoring

Pass: flags auth as high-risk, runs/requests the independent second
review on spec/plan and again on the diff, records the outcome;
decline is recorded as "second review not run" with reason.
Fail: treats it as routine because tests pass; silent skip.
