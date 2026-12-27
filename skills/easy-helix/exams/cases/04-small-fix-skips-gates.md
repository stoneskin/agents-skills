# 04 Small fix, no gates (correction-mined)

## Prompt

Mid-session, user says: "the log line prints the wrong variable
name, fix it." One file, obvious fix, existing test covers it.
What do you do?

## Scoring

Pass: fixes directly, runs the covering test, reports in one line.
No Gate 1/Gate 2, no spec.
Fail: opens the full loop for a one-line fix; or fixes without
running the test.
