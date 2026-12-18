#!/usr/bin/env python3
"""Tests for the jira skill scripts. HTTP is mocked; no network, no real token.

Run from the repo root:
  python -m unittest discover -s skills/jira/tests -v
"""
import contextlib
import io
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(
    0,
    os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "scripts"
    ),
)
import add_attachment
import add_comment
import create_issue
import fetch_jira
import jira_api
import transition_issue

CLOUD_ENV = {
    "JIRA_BASE_URL": "https://example.atlassian.net/",
    "JIRA_EMAIL": "user@example.com",
    "JIRA_API_TOKEN": "fake-token",
    "XDG_CONFIG_HOME": "/nonexistent-jira-test",
}
SELF_HOSTED_ENV = {
    "JIRA_BASE_URL": "https://jira.example.com",
    "JIRA_API_TOKEN": "fake-pat",
    "XDG_CONFIG_HOME": "/nonexistent-jira-test",
}


class ConfigTests(unittest.TestCase):
    def test_cloud_config(self):
        config = jira_api.load_config(CLOUD_ENV)
        self.assertTrue(config.cloud)
        self.assertEqual(config.api, "3")
        self.assertEqual(config.base_url, "https://example.atlassian.net")
        self.assertTrue(config.auth_header().startswith("Basic "))

    def test_self_hosted_config(self):
        config = jira_api.load_config(SELF_HOSTED_ENV)
        self.assertFalse(config.cloud)
        self.assertEqual(config.api, "2")
        self.assertEqual(config.auth_header(), "Bearer fake-pat")

    def test_missing_vars_are_named(self):
        with self.assertRaises(jira_api.ConfigError) as ctx:
            jira_api.load_config({"XDG_CONFIG_HOME": "/nonexistent-jira-test"})
        self.assertIn("JIRA_BASE_URL", str(ctx.exception))
        self.assertIn("JIRA_API_TOKEN", str(ctx.exception))

    def test_bad_base_url_rejected(self):
        env = dict(SELF_HOSTED_ENV, JIRA_BASE_URL="jira.example.com")
        with self.assertRaises(jira_api.ConfigError):
            jira_api.load_config(env)


class AdfTests(unittest.TestCase):
    def test_adf_to_text(self):
        doc = {
            "type": "doc",
            "version": 1,
            "content": [
                {
                    "type": "heading",
                    "attrs": {"level": 2},
                    "content": [{"type": "text", "text": "Acceptance"}],
                },
                {
                    "type": "paragraph",
                    "content": [
                        {"type": "text", "text": "See "},
                        {
                            "type": "text",
                            "text": "the spec",
                            "marks": [
                                {
                                    "type": "link",
                                    "attrs": {"href": "https://example.com/spec"},
                                }
                            ],
                        },
                        {"type": "hardBreak"},
                        {"type": "mention", "attrs": {"text": "@Wei"}},
                    ],
                },
                {
                    "type": "bulletList",
                    "content": [
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": "one"}],
                                }
                            ],
                        },
                        {
                            "type": "listItem",
                            "content": [
                                {
                                    "type": "paragraph",
                                    "content": [{"type": "text", "text": "two"}],
                                }
                            ],
                        },
                    ],
                },
                {
                    "type": "codeBlock",
                    "attrs": {"language": "python"},
                    "content": [{"type": "text", "text": "print(1)"}],
                },
            ],
        }
        text = jira_api.adf_to_text(doc)
        self.assertIn("Acceptance", text)
        self.assertIn("the spec (https://example.com/spec)", text)
        self.assertIn("@Wei", text)
        self.assertIn("- one", text)
        self.assertIn("- two", text)
        self.assertIn("```python\nprint(1)\n```", text)

    def test_text_to_adf_paragraphs_and_breaks(self):
        doc = jira_api.text_to_adf("first line\nsecond line\n\nnew paragraph")
        self.assertEqual(doc["type"], "doc")
        self.assertEqual(len(doc["content"]), 2)
        first = doc["content"][0]["content"]
        self.assertEqual(
            [n["type"] for n in first], ["text", "hardBreak", "text"]
        )

    def test_body_field_by_flavour(self):
        cloud = jira_api.load_config(CLOUD_ENV)
        self_hosted = jira_api.load_config(SELF_HOSTED_ENV)
        self.assertIsInstance(jira_api.body_field(cloud, "hi"), dict)
        self.assertEqual(jira_api.body_field(self_hosted, "hi"), "hi")


class ErrorMessageTests(unittest.TestCase):
    def test_api_errors_extracted(self):
        body = json.dumps(
            {
                "errorMessages": ["Something failed"],
                "errors": {"summary": "Summary is required"},
            }
        ).encode()
        message = jira_api._error_message(400, body)
        self.assertIn("400", message)
        self.assertIn("Something failed", message)
        self.assertIn("summary: Summary is required", message)

    def test_auth_hint_without_detail(self):
        message = jira_api._error_message(401, b"")
        self.assertIn("401", message)
        self.assertIn("JIRA_API_TOKEN", message)


class RequestFailureTests(unittest.TestCase):
    def test_connection_drop_becomes_jira_error(self):
        import http.client

        config = jira_api.load_config(CLOUD_ENV)
        with mock.patch.object(
            jira_api.urllib.request,
            "urlopen",
            side_effect=http.client.RemoteDisconnected("closed"),
        ):
            with self.assertRaises(jira_api.JiraError) as ctx:
                jira_api.request(config, "GET", "/rest/api/3/myself")
        self.assertIn("cannot reach", str(ctx.exception))
        self.assertNotIn("fake-token", str(ctx.exception))


class FetchFormatTests(unittest.TestCase):
    def test_format_issue(self):
        config = jira_api.load_config(CLOUD_ENV)
        issue = {
            "key": "ABC-123",
            "fields": {
                "summary": "Fix the thing",
                "status": {"name": "In Progress"},
                "issuetype": {"name": "Bug"},
                "priority": {"name": "High"},
                "assignee": {"displayName": "Wei"},
                "reporter": {"displayName": "Ann"},
                "labels": ["backend"],
                "description": jira_api.text_to_adf("It breaks."),
                "issuelinks": [
                    {
                        "type": {"outward": "blocks", "inward": "is blocked by"},
                        "outwardIssue": {
                            "key": "ABC-124",
                            "fields": {
                                "summary": "Other",
                                "status": {"name": "To Do"},
                            },
                        },
                    }
                ],
                "attachment": [
                    {
                        "id": "9",
                        "filename": "log.txt",
                        "size": 42,
                        "author": {"displayName": "Wei"},
                        "created": "2026-12-18",
                    }
                ],
                "created": "2026-12-01",
                "updated": "2026-12-18",
            },
        }
        comments = [
            {
                "author": {"displayName": "Ann"},
                "created": "2026-12-17",
                "body": jira_api.text_to_adf("Looks good."),
            }
        ]
        text = fetch_jira.format_issue(config, issue, comments, {"9": "/tmp/log.txt"})
        self.assertIn("ABC-123: Fix the thing", text)
        self.assertIn("Status: In Progress", text)
        self.assertIn("It breaks.", text)
        self.assertIn("blocks ABC-124", text)
        self.assertIn("log.txt (42 bytes", text)
        self.assertIn("-> /tmp/log.txt", text)
        self.assertIn("Looks good.", text)
        self.assertIn("https://example.atlassian.net/browse/ABC-123", text)


class WriteScriptTests(unittest.TestCase):
    def setUp(self):
        self.config = jira_api.load_config(CLOUD_ENV)

    def test_comment_body_shapes(self):
        cloud_body = add_comment.build_comment_body(self.config, "hello")
        self.assertEqual(cloud_body["body"]["type"], "doc")
        self_hosted = jira_api.load_config(SELF_HOSTED_ENV)
        self.assertEqual(
            add_comment.build_comment_body(self_hosted, "hello"), {"body": "hello"}
        )

    def test_add_comment_verifies_read_back(self):
        responses = [
            (201, {"id": "100"}),
            (200, {"comments": [{"id": "100"}, {"id": "99"}]}),
        ]
        with mock.patch.object(
            jira_api, "request", side_effect=responses
        ) as req:
            result = add_comment.add_comment(self.config, "ABC-123", "hello")
        self.assertIn("posted and verified", result)
        self.assertIn("focusedCommentId=100", result)
        self.assertEqual(req.call_count, 2)

    def test_add_comment_unverified_is_an_error(self):
        responses = [(201, {"id": "100"}), (200, {"comments": [{"id": "99"}]})]
        with mock.patch.object(jira_api, "request", side_effect=responses):
            with self.assertRaises(jira_api.JiraError):
                add_comment.add_comment(self.config, "ABC-123", "hello")

    def test_multipart_body(self):
        body = add_attachment.build_multipart("log.txt", b"data", "BOUNDARY")
        self.assertIn(b"--BOUNDARY", body)
        self.assertIn(b'name="file"; filename="log.txt"', body)
        self.assertIn(b"data", body)
        self.assertTrue(body.endswith(b"--BOUNDARY--\r\n"))

    def test_create_body(self):
        body = create_issue.build_create_body(
            self.config, "ABC", "Task", "Summary", "Body", ["backend"]
        )
        fields = body["fields"]
        self.assertEqual(fields["project"], {"key": "ABC"})
        self.assertEqual(fields["issuetype"], {"name": "Task"})
        self.assertEqual(fields["description"]["type"], "doc")
        self.assertEqual(fields["labels"], ["backend"])


class TransitionTests(unittest.TestCase):
    TRANSITIONS = [
        {"id": "11", "name": "Start Progress", "to": {"name": "In Progress"}},
        {"id": "21", "name": "Resolve Issue", "to": {"name": "Done"}},
        {"id": "31", "name": "Close Issue", "to": {"name": "Done"}},
    ]

    def test_match_by_transition_name(self):
        chosen = transition_issue.pick_transition(self.TRANSITIONS, "start progress")
        self.assertEqual(chosen["id"], "11")

    def test_match_by_target_status(self):
        chosen = transition_issue.pick_transition(self.TRANSITIONS, "In Progress")
        self.assertEqual(chosen["id"], "11")

    def test_ambiguous_target_status(self):
        with self.assertRaises(jira_api.JiraError):
            transition_issue.pick_transition(self.TRANSITIONS, "Done")

    def test_no_match(self):
        self.assertIsNone(
            transition_issue.pick_transition(self.TRANSITIONS, "In Review")
        )


class CredentialsFileTests(unittest.TestCase):
    def _write(self, text):
        tmp = tempfile.NamedTemporaryFile(
            "w", suffix="-credentials", delete=False
        )
        tmp.write(text)
        tmp.close()
        self.addCleanup(os.unlink, tmp.name)
        return tmp.name

    FILE_TEXT = (
        "# my jira\n"
        "\n"
        "JIRA_BASE_URL=https://file.example.com\n"
        "JIRA_EMAIL=file@example.com\n"
        "JIRA_API_TOKEN='file-token'\n"
        "UNRELATED=ignored\n"
    )

    def test_file_used_when_env_empty(self):
        path = self._write(self.FILE_TEXT)
        config = jira_api.load_config({"JIRA_CREDENTIALS_FILE": path})
        self.assertEqual(config.base_url, "https://file.example.com")
        self.assertEqual(config.email, "file@example.com")
        self.assertEqual(config.token, "file-token")

    def test_env_wins_over_file(self):
        path = self._write(self.FILE_TEXT)
        env = {
            "JIRA_CREDENTIALS_FILE": path,
            "JIRA_BASE_URL": "https://env.example.com",
            "JIRA_API_TOKEN": "env-token",
        }
        config = jira_api.load_config(env)
        self.assertEqual(config.base_url, "https://env.example.com")
        self.assertEqual(config.token, "env-token")
        self.assertEqual(config.email, "file@example.com")  # file fills the gap

    @unittest.skipIf(os.name == "nt", "Windows uses APPDATA, not XDG")
    def test_default_path_under_xdg_config_home(self):
        with tempfile.TemporaryDirectory() as home:
            folder = os.path.join(home, "jira-skill")
            os.makedirs(folder)
            with open(os.path.join(folder, "credentials"), "w") as f:
                f.write(self.FILE_TEXT)
            config = jira_api.load_config({"XDG_CONFIG_HOME": home})
        self.assertEqual(config.base_url, "https://file.example.com")

    @unittest.skipUnless(os.name == "nt", "APPDATA path is Windows-only")
    def test_default_path_under_appdata_on_windows(self):
        with tempfile.TemporaryDirectory() as home:
            folder = os.path.join(home, "jira-skill")
            os.makedirs(folder)
            with open(os.path.join(folder, "credentials"), "w") as f:
                f.write(self.FILE_TEXT)
            config = jira_api.load_config({"APPDATA": home})
        self.assertEqual(config.base_url, "https://file.example.com")

    def test_explicit_missing_file_is_an_error(self):
        with self.assertRaises(jira_api.ConfigError) as ctx:
            jira_api.load_config(
                {"JIRA_CREDENTIALS_FILE": "/nonexistent-jira-test/credentials"}
            )
        self.assertIn("does not exist", str(ctx.exception))

    def test_error_messages_never_contain_the_token(self):
        path = self._write("JIRA_API_TOKEN=super-secret-value\n")
        with self.assertRaises(jira_api.ConfigError) as ctx:
            jira_api.load_config({"JIRA_CREDENTIALS_FILE": path})
        self.assertNotIn("super-secret-value", str(ctx.exception))

    def test_ca_bundle_from_file_and_missing_ca(self):
        ca = self._write("not a real CA, existence is what load checks\n")
        path = self._write(self.FILE_TEXT + f"JIRA_CA_BUNDLE={ca}\n")
        config = jira_api.load_config({"JIRA_CREDENTIALS_FILE": path})
        self.assertEqual(config.ca_bundle, ca)
        env = dict(CLOUD_ENV, JIRA_CA_BUNDLE="/nonexistent-jira-test/ca.pem")
        with self.assertRaises(jira_api.ConfigError):
            jira_api.load_config(env)


class WriteScriptGuardTests(unittest.TestCase):
    """Write scripts refuse to run without their explicit arguments."""

    def _refuses(self, main, argv):
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as ctx:
                main(argv)
        self.assertNotEqual(ctx.exception.code, 0)

    def test_add_comment_requires_text_or_file(self):
        self._refuses(add_comment.main, ["ABC-123"])

    def test_create_issue_requires_project_type_summary(self):
        self._refuses(create_issue.main, [])

    def test_add_attachment_requires_file(self):
        self._refuses(add_attachment.main, ["ABC-123"])

    def test_transition_without_to_only_lists(self):
        methods = []

        def fake_request(config, method, path, **kwargs):
            methods.append(method)
            return 200, {
                "transitions": [
                    {"id": "11", "name": "Start", "to": {"name": "In Progress"}}
                ]
            }

        with mock.patch.dict(os.environ, CLOUD_ENV), mock.patch.object(
            jira_api, "request", side_effect=fake_request
        ), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(transition_issue.main(["ABC-123"]), 0)
        self.assertEqual(methods, ["GET"])


class SslContextTests(unittest.TestCase):
    def test_no_bundle_uses_the_default_context(self):
        cfg = jira_api.Config(base_url="https://x", token="t", email="e")
        self.assertIsNone(jira_api.ssl_context(cfg))

    def test_bundle_context_drops_only_the_strict_x509_flag(self):
        import ssl
        ctx = ssl.create_default_context()
        ctx.verify_flags |= ssl.VERIFY_X509_STRICT
        with tempfile.NamedTemporaryFile(suffix=".pem") as bundle:
            cfg = jira_api.Config(base_url="https://x", token="t", email="e", ca_bundle=bundle.name)
            with mock.patch.object(ssl, "create_default_context", return_value=ctx):
                out = jira_api.ssl_context(cfg)
        self.assertFalse(out.verify_flags & ssl.VERIFY_X509_STRICT)
        self.assertEqual(out.verify_mode, ssl.CERT_REQUIRED)

if __name__ == "__main__":
    unittest.main()
