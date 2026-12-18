#!/usr/bin/env python3
"""Shared Jira REST API client for the jira skill scripts.

Configuration, in priority order (environment wins per key):

  1. Environment variables:
       JIRA_BASE_URL   e.g. https://your-site.atlassian.net (Jira Cloud)
                       or the base URL of a self-hosted instance
       JIRA_API_TOKEN  Atlassian API token (Cloud) or personal access
                       token (self-hosted)
       JIRA_EMAIL      set for Jira Cloud (HTTP Basic auth, API v3);
                       leave unset for self-hosted Jira (Bearer token, API v2)
       JIRA_CA_BUNDLE  optional path to a CA bundle, for instances
                       behind a TLS-inspecting proxy
  2. A key=value credentials file with the same keys, for users who
     keep the token out of the process environment. Path:
     $JIRA_CREDENTIALS_FILE, else %APPDATA%\\jira-skill\\credentials on
     Windows, else $XDG_CONFIG_HOME/jira-skill/credentials (default
     ~/.config/jira-skill/credentials). Lines starting with # are
     comments. The file is plaintext; keep it readable only by you.

The token is read here and sent in the Authorization header. It is
never printed, logged, or included in error messages, so it stays out
of the agent's context and transcripts.
"""
from __future__ import annotations

import base64
import http.client
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path

KNOWN_KEYS = ("JIRA_BASE_URL", "JIRA_EMAIL", "JIRA_API_TOKEN", "JIRA_CA_BUNDLE")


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
    ca_bundle: str = ""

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


def credentials_file_path(env) -> Path:
    explicit = (env.get("JIRA_CREDENTIALS_FILE") or "").strip()
    if explicit:
        return Path(explicit).expanduser()
    if os.name == "nt":
        appdata = env.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        return Path(appdata) / "jira-skill" / "credentials"
    config_home = env.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
    return Path(config_home) / "jira-skill" / "credentials"


def read_credentials_file(path: Path) -> dict:
    """Parse a key=value credentials file. Values are never logged."""
    values = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip("'\"")
        if key in KNOWN_KEYS and value:
            values[key] = value
    return values


def load_config(env=None) -> Config:
    env = os.environ if env is None else env
    path = credentials_file_path(env)
    values = {}
    if path.is_file():
        values = read_credentials_file(path)
    elif (env.get("JIRA_CREDENTIALS_FILE") or "").strip():
        raise ConfigError(
            f"JIRA_CREDENTIALS_FILE points at {path}, which does not exist"
        )
    for key in KNOWN_KEYS:
        from_env = (env.get(key) or "").strip()
        if from_env:
            values[key] = from_env
    base = (values.get("JIRA_BASE_URL") or "").rstrip("/")
    token = values.get("JIRA_API_TOKEN") or ""
    email = values.get("JIRA_EMAIL") or ""
    ca_bundle = values.get("JIRA_CA_BUNDLE") or ""
    missing = [
        name
        for name, value in (("JIRA_BASE_URL", base), ("JIRA_API_TOKEN", token))
        if not value
    ]
    if missing:
        raise ConfigError(
            "missing configuration: "
            + ", ".join(missing)
            + f". Set them as environment variables or in {path} "
            "(plus JIRA_EMAIL for Jira Cloud), outside the chat; "
            "never paste a token in chat."
        )
    if not base.startswith(("https://", "http://")):
        raise ConfigError(
            f"JIRA_BASE_URL must start with https:// or http:// (got {base!r})"
        )
    if ca_bundle and not Path(ca_bundle).expanduser().is_file():
        raise ConfigError(f"JIRA_CA_BUNDLE points at {ca_bundle}, which does not exist")
    return Config(base_url=base, token=token, email=email, ca_bundle=ca_bundle)


def ssl_context(config: Config):
    if config.ca_bundle:
        ctx = ssl.create_default_context(
            cafile=str(Path(config.ca_bundle).expanduser())
        )
        # Inspecting proxies often re-sign with a root CA that lacks a critical
        # Basic Constraints extension; Python 3.13+ rejects that when strict.
        # The bundle is still verified, only the strict X.509 profile is off.
        ctx.verify_flags &= ~getattr(ssl, "VERIFY_X509_STRICT", 0)
        return ctx
    return None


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
        with urllib.request.urlopen(req, timeout=30, context=ssl_context(config)) as resp:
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
        with urllib.request.urlopen(req, timeout=60, context=ssl_context(config)) as resp, open(dest_path, "wb") as out:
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
