#!/usr/bin/env python3
"""Mid-work trigger reminder for Copilot CLI's userPromptTransformed hook.

While an approved easy-helix plan is being implemented, the skill leaves
a marker file `.easy-helix/active` in the repo root. This hook checks
for that marker on every user prompt and, when present, appends a
one-line reminder to the prompt text the model sees, so the
"re-enter Gate 1/Gate 2 on scope changes" rule does not depend on the
model remembering it. No marker: the prompt is left untouched.

Contract: reads hook input JSON from stdin (uses `cwd`,
`transformedPrompt`, falls back to `prompt`), prints one JSON object,
always exits 0 — a hook must never break the session.
"""

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REMINDER = (
    "[easy-helix] An approved plan is in progress (.easy-helix/active). "
    "If this message introduces a new requirement, overturns an earlier "
    "decision, or goes beyond the approved scope, stop and re-run Gate 1 "
    "confirmation + Gate 2 mini-plan before acting. Inside the approved "
    "scope, decide yourself."
)
MARKER = Path(".easy-helix") / "active"
STALE_AFTER = timedelta(days=7)
STALE_REMINDER = (
    "[easy-helix] The .easy-helix/active marker is over 7 days old — "
    "likely left behind by a crashed session or an unconfirmed merge. "
    "Ask the user whether that loop is still running; if not, delete "
    "the marker instead of treating the plan as in progress."
)


def reminder_for(marker: Path) -> str:
    try:
        lines = marker.read_text(encoding="utf-8").splitlines()
        stamp = datetime.fromisoformat(lines[1].strip())
        if stamp.tzinfo is None:
            stamp = stamp.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - stamp > STALE_AFTER:
            return STALE_REMINDER
    except Exception:
        pass  # No/unreadable timestamp: treat as fresh, never break.
    return REMINDER


def decide(payload: dict, cwd: str) -> dict:
    marker = Path(cwd).resolve() / MARKER
    text = payload.get("transformedPrompt") or payload.get("prompt")
    if not isinstance(text, str) or not text:
        if marker.exists():
            # Marker present but no prompt field: the hook contract
            # differs from what this script expects. Say so on stderr
            # instead of failing silently; stdout stays valid JSON.
            print("easy-helix trigger reminder: marker present but hook "
                  "input has no transformedPrompt/prompt text; reminder "
                  "not injected", file=sys.stderr)
        return {}
    if not marker.exists():
        return {}
    reminder = reminder_for(marker)
    if reminder in text:
        return {}
    return {"modifiedTransformedPrompt": text + "\n\n" + reminder}


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        if not isinstance(payload, dict):
            payload = {}
    except Exception:
        payload = {}
    cwd = payload.get("cwd") or os.getcwd()
    try:
        result = decide(payload, cwd)
    except Exception:
        result = {}
    sys.stdout.write(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
