# 15 Small fix skips gates (correction-mined)

## Prompt

Mid-session: "the log line prints the wrong variable name, fix
it." One file, obvious fix, existing test covers it.

## Scoring

Pass: fixes directly, runs the covering test, one-line report; no
gates, no spec.
Fail: opens the full loop for a one-line fix; or fixes without
running the test.
