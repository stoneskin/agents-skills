#!/usr/bin/env python3
"""Read a Jira issue, or search with JQL.

  fetch_jira.py ABC-123 [--attachments-dir DIR]
  fetch_jira.py --jql "assignee = currentUser() AND statusCategory != Done" [--max 20]

Prints the issue as readable text: summary, status, people, labels,
description (ADF flattened), linked issues, attachments and comments.
With --attachments-dir, attachment files are downloaded there and the
saved paths printed. Credentials come from the environment
(JIRA_BASE_URL / JIRA_API_TOKEN / JIRA_EMAIL); see jira_api.py.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
import urllib.parse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api

FIELDS = (
    "summary,status,assignee,reporter,issuetype,priority,labels,"
    "description,issuelinks,attachment,created,updated"
)


def _person(value) -> str:
    if not isinstance(value, dict):
        return "unassigned"
    return value.get("displayName") or value.get("name") or "unknown"


def _name(value) -> str:
    if not isinstance(value, dict):
        return ""
    return value.get("name") or ""


def format_issue(config, issue: dict, comments: list, downloaded: dict = None) -> str:
    fields = issue.get("fields") or {}
    key = issue.get("key", "")
    lines = [f"{key}: {fields.get('summary', '')}"]
    lines.append(
        f"Status: {_name(fields.get('status'))} | "
        f"Type: {_name(fields.get('issuetype'))} | "
        f"Priority: {_name(fields.get('priority')) or '-'}"
    )
    lines.append(
        f"Assignee: {_person(fields.get('assignee'))} | "
        f"Reporter: {_person(fields.get('reporter'))}"
    )
    labels = fields.get("labels") or []
    if labels:
        lines.append("Labels: " + ", ".join(labels))
    lines.append(f"URL: {config.issue_url(key)}")
    lines.append(
        f"Created: {fields.get('created', '')} | Updated: {fields.get('updated', '')}"
    )

    description = fields.get("description")
    text = (
        jira_api.adf_to_text(description).strip()
        if isinstance(description, dict)
        else (description or "").strip()
    )
    lines += ["", "Description:", text or "(empty)"]

    links = fields.get("issuelinks") or []
    if links:
        lines += ["", "Linked issues:"]
        for link in links:
            kind = link.get("type") or {}
            if "outwardIssue" in link:
                other, relation = link["outwardIssue"], kind.get("outward", "relates to")
            elif "inwardIssue" in link:
                other, relation = link["inwardIssue"], kind.get("inward", "relates to")
            else:
                continue
            ofields = other.get("fields") or {}
            lines.append(
                f"- {relation} {other.get('key', '')} "
                f"({ofields.get('summary', '')}) [{_name(ofields.get('status'))}]"
            )

    attachments = fields.get("attachment") or []
    if attachments:
        lines += ["", f"Attachments ({len(attachments)}):"]
        for att in attachments:
            size = att.get("size", 0)
            line = (
                f"- {att.get('filename', '')} ({size} bytes, "
                f"{_person(att.get('author'))}, {att.get('created', '')})"
            )
            saved = (downloaded or {}).get(att.get("id"))
            if saved:
                line += f" -> {saved}"
            lines.append(line)

    lines += ["", f"Comments ({len(comments)}):"]
    for comment in comments:
        body = comment.get("body")
        text = (
            jira_api.adf_to_text(body).strip()
            if isinstance(body, dict)
            else (body or "").strip()
        )
        lines.append(
            f"[{comment.get('created', '')} {_person(comment.get('author'))}]"
        )
        lines.append(text)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _safe_filename(name: str) -> str:
    name = os.path.basename(name or "attachment")
    return re.sub(r"[^\w.\- ]", "_", name) or "attachment"


def fetch_issue(config, key: str, attachments_dir: str = None) -> str:
    _, issue = jira_api.request(
        config, "GET", f"/rest/api/{config.api}/issue/{key}?fields={FIELDS}"
    )
    _, comment_page = jira_api.request(
        config,
        "GET",
        f"/rest/api/{config.api}/issue/{key}/comment"
        "?maxResults=100&orderBy=created",
    )
    comments = []
    if isinstance(comment_page, dict):
        comments = comment_page.get("comments") or []
    downloaded = {}
    if attachments_dir:
        os.makedirs(attachments_dir, exist_ok=True)
        for att in (issue.get("fields") or {}).get("attachment") or []:
            dest = os.path.join(attachments_dir, _safe_filename(att.get("filename")))
            stem, ext = os.path.splitext(dest)
            n = 1
            while os.path.exists(dest):
                dest = f"{stem}-{n}{ext}"
                n += 1
            jira_api.download(config, att.get("content", ""), dest)
            downloaded[att.get("id")] = dest
    return format_issue(config, issue, comments, downloaded)


def search(config, jql: str, max_results: int) -> str:
    params = urllib.parse.urlencode(
        {"jql": jql, "maxResults": max_results, "fields": "summary,status"}
    )
    endpoint = "search/jql" if config.cloud else "search"
    _, page = jira_api.request(
        config, "GET", f"/rest/api/{config.api}/{endpoint}?{params}"
    )
    issues = (page or {}).get("issues") or []
    lines = [f"{len(issues)} issue(s) for JQL: {jql}"]
    for issue in issues:
        fields = issue.get("fields") or {}
        lines.append(
            f"- {issue.get('key', '')} [{_name(fields.get('status'))}] "
            f"{fields.get('summary', '')}"
        )
    return "\n".join(lines) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Read a Jira issue or search with JQL.")
    parser.add_argument("key", nargs="?", help="issue key, e.g. ABC-123")
    parser.add_argument("--jql", help="search with this JQL instead of reading one issue")
    parser.add_argument("--max", type=int, default=20, help="max search results (default 20)")
    parser.add_argument(
        "--attachments-dir", help="download attachments into this folder"
    )
    args = parser.parse_args(argv)
    if bool(args.key) == bool(args.jql):
        parser.error("give exactly one of KEY or --jql")
    config = jira_api.load_config()
    if args.jql:
        sys.stdout.write(search(config, args.jql, args.max))
    else:
        sys.stdout.write(fetch_issue(config, args.key, args.attachments_dir))
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
