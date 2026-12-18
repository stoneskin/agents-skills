#!/usr/bin/env python3
"""Attach a file to a Jira issue.

  add_attachment.py ABC-123 path/to/file

Uploads one file and prints the attachment id, name and size from
the API response. Credentials come from the environment; see
jira_api.py.
"""
from __future__ import annotations

import argparse
import mimetypes
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api


def build_multipart(filename: str, data: bytes, boundary: str) -> bytes:
    content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
    head = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
        f"Content-Type: {content_type}\r\n\r\n"
    ).encode("utf-8")
    tail = f"\r\n--{boundary}--\r\n".encode("utf-8")
    return head + data + tail


def add_attachment(config, key: str, path: str) -> str:
    with open(path, "rb") as f:
        data = f.read()
    filename = os.path.basename(path)
    boundary = uuid.uuid4().hex
    _, created = jira_api.request(
        config,
        "POST",
        f"/rest/api/{config.api}/issue/{key}/attachments",
        raw_body=build_multipart(filename, data, boundary),
        content_type=f"multipart/form-data; boundary={boundary}",
        headers={"X-Atlassian-Token": "no-check"},
    )
    att = created[0] if isinstance(created, list) and created else {}
    return (
        f"attached {att.get('filename', filename)} to {key} "
        f"(id {att.get('id', '?')}, {att.get('size', len(data))} bytes)"
    )


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Attach a file to a Jira issue.")
    parser.add_argument("key", help="issue key, e.g. ABC-123")
    parser.add_argument("file", help="path of the file to attach")
    args = parser.parse_args(argv)
    if not os.path.isfile(args.file):
        print(f"error: no such file: {args.file}", file=sys.stderr)
        return 1
    config = jira_api.load_config()
    print(add_attachment(config, args.key, args.file))
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
