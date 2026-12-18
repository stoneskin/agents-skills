#!/usr/bin/env python3
"""Create a Jira issue.

  create_issue.py --project ABC --type Task --summary "One-line summary" \
      [--description "Body text" | --description-file body.txt] \
      [--label backend --label urgent]

The skill's hard stop applies before this runs: show the project,
type, summary and body, and create only after the user says yes.
Prints the created issue key and URL from the API response. When
creation fails on a required or invalid field, the API's error is
shown as-is; check the project's create metadata instead of guessing
field names. Credentials come from the environment; see jira_api.py.
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api


def build_create_body(config, project: str, issue_type: str, summary: str,
                      description: str = "", labels: list = None) -> dict:
    fields = {
        "project": {"key": project},
        "issuetype": {"name": issue_type},
        "summary": summary,
    }
    if description:
        fields["description"] = jira_api.body_field(config, description)
    if labels:
        fields["labels"] = labels
    return {"fields": fields}


def create_issue(config, project: str, issue_type: str, summary: str,
                 description: str = "", labels: list = None) -> str:
    _, created = jira_api.request(
        config,
        "POST",
        f"/rest/api/{config.api}/issue",
        json_body=build_create_body(
            config, project, issue_type, summary, description, labels
        ),
    )
    key = (created or {}).get("key", "")
    if not key:
        raise jira_api.JiraError(0, f"create returned no issue key: {created!r}")
    return f"created {key}: {config.issue_url(key)}"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Create a Jira issue.")
    parser.add_argument("--project", required=True, help="project key, e.g. ABC")
    parser.add_argument("--type", required=True, help="issue type name, e.g. Task")
    parser.add_argument("--summary", required=True, help="one-line summary")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--description", help="description text")
    group.add_argument(
        "--description-file", help="read description from this file (- for stdin)"
    )
    parser.add_argument("--label", action="append", help="label (repeatable)")
    args = parser.parse_args(argv)
    description = args.description or ""
    if args.description_file == "-":
        description = sys.stdin.read()
    elif args.description_file:
        with open(args.description_file, encoding="utf-8") as f:
            description = f.read()
    config = jira_api.load_config()
    print(
        create_issue(
            config, args.project, args.type, args.summary, description, args.label
        )
    )
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
