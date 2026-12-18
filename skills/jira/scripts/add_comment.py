#!/usr/bin/env python3
"""Add a comment to a Jira issue, then verify it by reading back.

  add_comment.py ABC-123 --text "Comment text"
  add_comment.py ABC-123 --file comment.txt      (--file - reads stdin)

The skill's hard stop applies before this runs: show the exact text
and post only after the user says yes. After posting, the issue's
comments are read back and the comment is reported as posted only
when it is actually there. Credentials come from the environment;
see jira_api.py.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api


def build_comment_body(config, text: str) -> dict:
    return {"body": jira_api.body_field(config, text)}


def add_comment(config, key: str, text: str) -> str:
    _, created = jira_api.request(
        config,
        "POST",
        f"/rest/api/{config.api}/issue/{key}/comment",
        json_body=build_comment_body(config, text),
    )
    comment_id = str((created or {}).get("id", ""))
    _, page = jira_api.request(
        config,
        "GET",
        f"/rest/api/{config.api}/issue/{key}/comment?maxResults=100",
    )
    ids = [str(c.get("id", "")) for c in (page or {}).get("comments") or []]
    if comment_id and comment_id not in ids:
        raise jira_api.JiraError(
            0,
            f"comment POST returned id {comment_id} but read-back does not "
            f"show it on {key}; treat as not posted and check manually",
        )
    return (
        f"comment posted and verified on {key} (id {comment_id}): "
        f"{config.issue_url(key)}?focusedCommentId={comment_id}"
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Add a comment to a Jira issue.")
    parser.add_argument("key", help="issue key, e.g. ABC-123")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="comment text")
    group.add_argument("--file", help="read comment text from this file (- for stdin)")
    args = parser.parse_args(argv)
    if args.file == "-":
        text = sys.stdin.read()
    elif args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    else:
        text = args.text
    if not text.strip():
        print("error: comment text is empty", file=sys.stderr)
        return 1
    config = jira_api.load_config()
    print(add_comment(config, args.key, text))
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
