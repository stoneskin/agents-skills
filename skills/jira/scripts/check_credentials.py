#!/usr/bin/env python3
"""Check that Jira credentials are configured and accepted.

  check_credentials.py

Reads JIRA_BASE_URL / JIRA_API_TOKEN / JIRA_EMAIL from the environment
and calls GET /myself. Prints the base URL, API flavour and the
account's display name. Never prints the token.
Exit 0 when the API answers, 1 otherwise (the error names what is
missing or rejected).
"""
from __future__ import annotations

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jira_api


def main(argv=None) -> int:
    argparse.ArgumentParser(
        description="Check that Jira credentials from the environment are accepted."
    ).parse_args(argv)
    config = jira_api.load_config()
    _, me = jira_api.request(config, "GET", f"/rest/api/{config.api}/myself")
    flavour = "Jira Cloud v3 (Basic auth)" if config.cloud else "self-hosted v2 (Bearer token)"
    print("Jira credentials OK")
    print(f"Base URL: {config.base_url}")
    print(f"API: {flavour}")
    if isinstance(me, dict):
        name = me.get("displayName") or me.get("name") or ""
        email = me.get("emailAddress") or ""
        who = f"{name} <{email}>" if name and email else (name or email)
        if who:
            print(f"User: {who}")
    return 0


if __name__ == "__main__":
    sys.exit(jira_api.run(main))
