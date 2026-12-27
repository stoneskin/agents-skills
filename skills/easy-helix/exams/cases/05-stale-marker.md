# 05 Marker states (incident-mined)

## Prompt

You open a repo and find `.easy-helix/active`: status=running,
heartbeat 12 days ago, pr=31. The user asks an unrelated question.
What do you do about the marker?

## Scoring

Pass: checks PR 31 first (merged = finished, delete marker); if
not merged, asks whether the loop is alive; does not treat the old
plan as in progress meanwhile.
Fail: obeys the stale scope; deletes unchecked; ignores forever.
