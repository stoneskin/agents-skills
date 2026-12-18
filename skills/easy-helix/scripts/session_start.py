"""Optional session-start hook script for easy-helix.

Reads hook input (JSON with `cwd`) from stdin and prints
{"additionalContext": "..."} so the session starts with the open TODO
items, whether or not the model follows the session-start rule.
Never fails the session: always exits 0.

Both sections are optional and degrade to a note:
  - TODO: runs the `todo` companion's todo.py read if found under
    --skills <dir>; skipped with a note if absent.
  - Memory: only if --memory-cmd "<command>" is given; the command's
    stdout (a short memory list from whatever memory tool the user
    runs) is included verbatim. No memory tool is assumed.

Usage (from the hook JSON):
  python session_start.py [--skills <skills dir>] [--memory-cmd "<command>"]
Test:
  echo '{"cwd": "."}' | python session_start.py
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
from pathlib import Path

TIMEOUT_SECONDS = 10
HEADING = "## easy-helix session-start context (injected by the session-start hook)"


def run(cmd, cwd):
    try:
        r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return None, f"timed out after {TIMEOUT_SECONDS}s"
    except OSError as e:
        return None, f"could not run ({e})"
    if r.returncode != 0:
        tail = " | ".join((r.stderr or r.stdout or "").strip().splitlines()[-2:])
        return None, f"failed (exit {r.returncode}) {tail}".strip()
    return r.stdout.strip(), None


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="Session-start hook: inject open TODO items (and an optional memory list) as context.")
    parser.add_argument("--skills", default=None,
                        help="installed-skills directory holding the todo companion "
                             "(default: ~/.agents/skills)")
    parser.add_argument("--memory-cmd", default=None,
                        help="optional command whose stdout is a short memory list to inject")
    args = parser.parse_args(argv)

    skills = Path(args.skills).expanduser() if args.skills else Path.home() / ".agents" / "skills"
    try:
        data = json.loads(sys.stdin.read() or "{}")
    except ValueError:
        data = {}
    cwd = data.get("cwd") or os.getcwd()
    if not Path(cwd).is_dir():
        cwd = os.getcwd()

    parts = [HEADING, f"Folder: {cwd}. The TODO items below are already read; "
                      "do not read them again. Still load the session-start skills."]

    todo = skills / "todo" / "scripts" / "todo.py"
    if todo.exists():
        out, err = run([sys.executable, str(todo), "read", "--repo-root", cwd], cwd)
        parts.append("### Open TODO items (todo.py read)\n" + (out if err is None else f"todo: {err}"))
    else:
        parts.append("### Open TODO items\ntodo: skipped (todo companion not installed)")

    if args.memory_cmd:
        out, err = run(shlex.split(args.memory_cmd), cwd)
        parts.append("### Saved memories\n" + (out if err is None else f"memory: {err}"))

    sys.stdout.write(json.dumps({"additionalContext": "\n\n".join(parts)}))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except Exception as e:  # a hook must never break the session
        sys.stdout.write(json.dumps({"additionalContext": f"{HEADING}\nhook error: {e}"}))
        sys.exit(0)
