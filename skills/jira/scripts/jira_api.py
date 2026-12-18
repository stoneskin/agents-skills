#!/usr/bin/env python3
"""Shared Jira REST API client for the jira skill scripts.

Configuration comes from the environment only:

  JIRA_BASE_URL   e.g. https://your-site.atlassian.net (Jira Cloud)
                  or the base URL of a self-hosted instance
  JIRA_API_TOKEN  Atlassian API token (Cloud) or personal access
                  token (self-hosted)
  JIRA_EMAIL      set for Jira Cloud (HTTP Basic auth, API v3);
                  leave unset for self-hosted Jira (Bearer token, API v2)

The token is read here and sent in the Authorization header. It is
never printed, logged, or included in error messages, so it stays out
of the agent's context and transcripts.
"""
from __future__ import annotations

import base64
import http.client
import json
import os
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass


class ConfigError(Exception):
    """Missing or invalid environment configuration."""


class JiraError(Exception):
    """The Jira API returned an error, or could not be reached."""

    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


@dataclass
class Config:
    base_url: str
    token: str
    email: str = ""

    @property
    def cloud(self) -> bool:
        return bool(self.email)

    @property
    def api(self) -> str:
        """REST API version path segment: Cloud is v3, self-hosted v2."""
        return "3" if self.cloud else "2"

    def auth_header(self) -> str:
        if self.cloud:
            raw = f"{self.email}:{self.token}".encode("utf-8")
            return "Basic " + base64.b64encode(raw).decode("ascii")
        return f"Bearer {self.token}"

    def issue_url(self, key: str) -> str:
        return f"{self.base_url}/browse/{key}"


def load_config(env=None) -> Config:
    env = os.environ if env is None else env
    base = (env.get("JIRA_BASE_URL") or "").strip().rstrip("/")
    token = (env.get("JIRA_API_TOKEN") or "").strip()
    email = (env.get("JIRA_EMAIL") or "").strip()
    missing = [
        name
        for name, value in (("JIRA_BASE_URL", base), ("JIRA_API_TOKEN", token))
        if not value
    ]
    if missing:
        raise ConfigError(
            "missing environment variable(s): "
            + ", ".join(missing)
            + ". Set JIRA_BASE_URL and JIRA_API_TOKEN (plus JIRA_EMAIL "
            "for Jira Cloud) outside the chat; never paste a token in chat."
        )
    if not base.startswith(("https://", "http://")):
        raise ConfigError(
            f"JIRA_BASE_URL must start with https:// or http:// (got {base!r})"
        )
    return Config(base_url=base, token=token, email=email)


def _parse(body: bytes):
    if not body:
        return None
    try:
        return json.loads(body.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return body.decode("utf-8", errors="replace")


def _error_message(status: int, body: bytes) -> str:
    parsed = _parse(body)
    parts = []
    if isinstance(parsed, dict):
        for msg in parsed.get("errorMessages") or []:
            parts.append(str(msg))
        for field, msg in (parsed.get("errors") or {}).items():
            parts.append(f"{field}: {msg}")
    detail = "; ".join(parts) if parts else ""
    hints = {
        400: "bad request (payload or field value)",
        401: "unauthorized (check JIRA_EMAIL / JIRA_API_TOKEN)",
        403: "forbidden (the account lacks permission for this)",
        404: "not found (wrong key or base URL, or no permission to view it)",
        429: "rate limited (wait, then retry once)",
    }
    hint = hints.get(status, "request failed")
    return f"Jira API {status} {hint}" + (f": {detail}" if detail else "")


def request(config: Config, method: str, path: str, json_body=None,
            raw_body: bytes = None, content_type: str = None,
            headers: dict = None):
    """Make one API call. Returns (status, parsed_json_or_text).

    Raises JiraError on HTTP errors and connection failures. Error
    messages carry the API's own explanation, never credentials.
    """
    url = config.base_url + path
    data = raw_body
    hdrs = {"Authorization": config.auth_header(), "Accept": "application/json"}
    if json_body is not None:
        data = json.dumps(json_body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    elif content_type:
        hdrs["Content-Type"] = content_type
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, method=method, headers=hdrs)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status, _parse(resp.read())
    except urllib.error.HTTPError as e:
        raise JiraError(e.code, _error_message(e.code, e.read())) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
        reason = getattr(e, "reason", e)
        raise JiraError(0, f"cannot reach {config.base_url}: {reason}") from None


def download(config: Config, url: str, dest_path: str) -> int:
    """Download an attachment content URL to dest_path. Returns bytes written."""
    req = urllib.request.Request(
        url, method="GET", headers={"Authorization": config.auth_header()}
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp, open(dest_path, "wb") as out:
            data = resp.read()
            out.write(data)
            return len(data)
    except urllib.error.HTTPError as e:
        raise JiraError(e.code, _error_message(e.code, e.read())) from None
    except (urllib.error.URLError, OSError, http.client.HTTPException) as e:
        reason = getattr(e, "reason", e)
        raise JiraError(0, f"cannot reach {config.base_url}: {reason}") from None


def adf_to_text(node, _depth: int = 0) -> str:
    """Flatten Atlassian Document Format to readable plain text."""
    if node is None:
        return ""
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(adf_to_text(child, _depth) for child in node)
    if not isinstance(node, dict):
        return ""

    kind = node.get("type", "")
    content = node.get("content") or []
    attrs = node.get("attrs") or {}

    if kind == "text":
        text = node.get("text", "")
        for mark in node.get("marks") or []:
            if mark.get("type") == "link":
                href = (mark.get("attrs") or {}).get("href", "")
                if href and href != text:
                    text = f"{text} ({href})"
        return text
    if kind == "hardBreak":
        return "\n"
    if kind == "mention":
        return attrs.get("text") or ("@" + str(attrs.get("id", "")))
    if kind == "emoji":
        return attrs.get("text") or attrs.get("shortName") or ""
    if kind == "inlineCard":
        return attrs.get("url", "")
    if kind in ("media", "mediaInline"):
        return "[media]"
    if kind == "rule":
        return "\n---\n"
    if kind in ("paragraph", "heading"):
        return adf_to_text(content, _depth) + "\n\n"
    if kind == "codeBlock":
        lang = attrs.get("language") or ""
        return f"```{lang}\n{adf_to_text(content, _depth)}\n```\n\n"
    if kind == "blockquote":
        inner = adf_to_text(content, _depth).strip()
        return "\n".join("> " + line for line in inner.splitlines()) + "\n\n"
    if kind in ("bulletList", "orderedList", "taskList"):
        lines = []
        for i, item in enumerate(content, 1):
            if kind == "bulletList":
                marker = "- "
            elif kind == "orderedList":
                marker = f"{i}. "
            else:
                state = ((item.get("attrs") or {}).get("state") or "").upper()
                marker = "- [x] " if state == "DONE" else "- [ ] "
            body = adf_to_text(item.get("content") or [], _depth + 1).strip()
            body_lines = body.splitlines() or [""]
            indent = "  " * _depth
            lines.append(indent + marker + body_lines[0])
            for extra in body_lines[1:]:
                lines.append(indent + "  " + extra)
        return "\n".join(lines) + "\n\n"
    if kind == "table":
        rows = []
        for row in content:
            cells = [
                adf_to_text(cell.get("content") or [], _depth).strip()
                for cell in row.get("content") or []
            ]
            rows.append(" | ".join(cells))
        return "\n".join(rows) + "\n\n"
    # doc, listItem, panel, expand, and anything unknown: recurse.
    return adf_to_text(content, _depth)


def text_to_adf(text: str) -> dict:
    """Build a minimal ADF document from plain text.

    Blank lines separate paragraphs; single newlines become hard breaks.
    """
    paragraphs = []
    for block in text.strip().split("\n\n"):
        nodes = []
        for i, line in enumerate(block.split("\n")):
            if i:
                nodes.append({"type": "hardBreak"})
            if line:
                nodes.append({"type": "text", "text": line})
        if nodes:
            paragraphs.append({"type": "paragraph", "content": nodes})
    if not paragraphs:
        paragraphs = [{"type": "paragraph", "content": []}]
    return {"type": "doc", "version": 1, "content": paragraphs}


def body_field(config: Config, text: str):
    """A description/comment body in the shape this instance expects."""
    return text_to_adf(text) if config.cloud else text


def run(main_fn) -> int:
    """Script entry wrapper: clean errors, no tracebacks, no secrets."""
    try:
        return main_fn()
    except (ConfigError, JiraError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
