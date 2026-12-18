#!/usr/bin/env python3
"""List or perform a status transition on a Jira issue.

  transition_issue.py ABC-123                 list available transitions
  transition_issue.py ABC-123 --to "In Review"
  transition_issue.py ABC-123 --to Done --resolution Fixed

The skill's hard stop applies before --to runs: ask first, every
time, naming the target status. The transition is matched by name
(or target status name) against what the issue currently allows;
an unavailable name lists the options and stops. After the POST the
issue is read back and the new status reported. Credentials come
from the environment; see jira_api.py.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api


def list_transitions(config, key: str) -> list:
    _, page = jira_api.request(
        config, "GET", f"/rest/api/{config.api}/issue/{key}/transitions"
    )
    return (page or {}).get("transitions") or []


def describe(transitions: list) -> str:
    lines = []
    for t in transitions:
        target = (t.get("to") or {}).get("name", "")
        lines.append(f"- {t.get('name', '')} -> {target} (id {t.get('id', '')})")
    return "\n".join(lines)


def pick_transition(transitions: list, wanted: str):
    """Match by transition name, then by target status name.

    Returns the transition dict, or None when nothing matches.
    Raises JiraError when the match is ambiguous.
    """
    wanted_l = wanted.strip().lower()
    by_name = [t for t in transitions if (t.get("name") or "").lower() == wanted_l]
    matches = by_name or [
        t
        for t in transitions
        if ((t.get("to") or {}).get("name") or "").lower() == wanted_l
    ]
    if len(matches) > 1:
        raise jira_api.JiraError(
            0,
            f"{wanted!r} matches more than one transition:\n{describe(matches)}",
        )
    return matches[0] if matches else None


def transition(config, key: str, wanted: str, resolution: str = None) -> str:
    transitions = list_transitions(config, key)
    chosen = pick_transition(transitions, wanted)
    if chosen is None:
        raise jira_api.JiraError(
            0,
            f"no transition named {wanted!r} is available on {key}. "
            f"Available:\n{describe(transitions)}",
        )
    body = {"transition": {"id": chosen.get("id")}}
    if resolution:
        body["fields"] = {"resolution": {"name": resolution}}
    jira_api.request(
        config,
        "POST",
        f"/rest/api/{config.api}/issue/{key}/transitions",
        json_body=body,
    )
    _, issue = jira_api.request(
        config, "GET", f"/rest/api/{config.api}/issue/{key}?fields=status"
    )
    status = ((issue or {}).get("fields") or {}).get("status") or {}
    return f"{key} status is now: {status.get('name', '(unknown)')}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        description="List or perform a Jira status transition."
    )
    parser.add_argument("key", help="issue key, e.g. ABC-123")
    parser.add_argument("--to", help="transition name or target status name")
    parser.add_argument(
        "--resolution", help="resolution name, when the transition requires one"
    )
    args = parser.parse_args(argv)
    config = jira_api.load_config()
    if not args.to:
        transitions = list_transitions(config, args.key)
        print(f"Available transitions for {args.key}:")
        print(describe(transitions) or "(none)")
        return 0
    print(transition(config, args.key, args.to, args.resolution))
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
