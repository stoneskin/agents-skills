import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "trigger_reminder.py"
sys.path.insert(0, str(SCRIPT.parent))
import trigger_reminder as tr


class DecideTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.cwd = self.tmp.name

    def mark(self):
        marker = Path(self.cwd) / ".easy-helix" / "active"
        marker.parent.mkdir(parents=True)
        marker.write_text("specs/001-x\n", encoding="utf-8")

    def test_no_marker_leaves_prompt_untouched(self):
        self.assertEqual(tr.decide({"transformedPrompt": "hi"}, self.cwd), {})

    def test_marker_appends_reminder(self):
        self.mark()
        out = tr.decide({"transformedPrompt": "also change the API"}, self.cwd)
        self.assertTrue(out["modifiedTransformedPrompt"].startswith("also change the API"))
        self.assertIn(tr.REMINDER, out["modifiedTransformedPrompt"])

    def test_prompt_fallback_field(self):
        self.mark()
        out = tr.decide({"prompt": "hi"}, self.cwd)
        self.assertIn(tr.REMINDER, out["modifiedTransformedPrompt"])

    def test_no_double_reminder(self):
        self.mark()
        text = "hi\n\n" + tr.REMINDER
        self.assertEqual(tr.decide({"transformedPrompt": text}, self.cwd), {})

    def test_stale_marker_prompts_to_clear(self):
        marker = Path(self.cwd) / ".easy-helix" / "active"
        marker.parent.mkdir(parents=True)
        marker.write_text("specs/001-x\n2020-01-01T00:00:00+00:00\n",
                          encoding="utf-8")
        out = tr.decide({"transformedPrompt": "hi"}, self.cwd)
        self.assertIn(tr.STALE_REMINDER, out["modifiedTransformedPrompt"])
        self.assertNotIn(tr.REMINDER, out["modifiedTransformedPrompt"])

    def test_fresh_timestamp_keeps_normal_reminder(self):
        from datetime import datetime, timezone
        marker = Path(self.cwd) / ".easy-helix" / "active"
        marker.parent.mkdir(parents=True)
        marker.write_text(
            "specs/001-x\n" + datetime.now(timezone.utc).isoformat() + "\n",
            encoding="utf-8")
        out = tr.decide({"transformedPrompt": "hi"}, self.cwd)
        self.assertIn(tr.REMINDER, out["modifiedTransformedPrompt"])

    def mark_v2(self, status="running", heartbeat="2020-01-01T00:00:00+00:00",
                pr="31"):
        marker = Path(self.cwd) / ".easy-helix" / "active"
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(
            f"spec=specs/001-x\nstatus={status}\nheartbeat={heartbeat}\n"
            f"owner=test\npr={pr}\n", encoding="utf-8")

    def test_paused_marker_light_reminder_even_when_old(self):
        self.mark_v2(status="paused")
        out = tr.decide({"transformedPrompt": "hi"}, self.cwd)
        self.assertIn(tr.PAUSED_REMINDER, out["modifiedTransformedPrompt"])

    def test_done_marker_prompts_delete(self):
        self.mark_v2(status="done")
        out = tr.decide({"transformedPrompt": "hi"}, self.cwd)
        self.assertIn(tr.DONE_REMINDER, out["modifiedTransformedPrompt"])

    def test_running_old_heartbeat_is_stale(self):
        self.mark_v2(status="running")
        out = tr.decide({"transformedPrompt": "hi"}, self.cwd)
        self.assertIn(tr.STALE_REMINDER, out["modifiedTransformedPrompt"])
        self.assertIn("pr=", out["modifiedTransformedPrompt"])

    def test_missing_or_bad_text(self):
        self.mark()
        self.assertEqual(tr.decide({}, self.cwd), {})
        self.assertEqual(tr.decide({"transformedPrompt": 42}, self.cwd), {})


class CliTests(unittest.TestCase):
    def run_hook(self, payload, cwd):
        return subprocess.run(
            [sys.executable, str(SCRIPT)],
            input=json.dumps(payload), capture_output=True, text=True,
            encoding="utf-8", cwd=cwd, timeout=30)

    def test_cli_marker_present(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / ".easy-helix" / "active"
            marker.parent.mkdir(parents=True)
            marker.write_text("x\n", encoding="utf-8")
            r = self.run_hook({"cwd": tmp, "transformedPrompt": "new idea"}, tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Gate 1", json.loads(r.stdout)["modifiedTransformedPrompt"])

    def test_cli_marker_without_prompt_field_warns_on_stderr(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / ".easy-helix" / "active"
            marker.parent.mkdir(parents=True)
            marker.write_text("x\n", encoding="utf-8")
            r = self.run_hook({"cwd": tmp}, tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {})
        self.assertIn("reminder not injected", r.stderr)

    def test_cli_relative_cwd_resolves_against_process_cwd(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "repo" / ".easy-helix" / "active"
            marker.parent.mkdir(parents=True)
            marker.write_text("x\n", encoding="utf-8")
            r = self.run_hook(
                {"cwd": "repo", "transformedPrompt": "new idea"}, tmp)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("Gate 1", json.loads(r.stdout)["modifiedTransformedPrompt"])

    def test_cli_garbage_input_exits_zero(self):
        r = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="not json", capture_output=True, text=True,
            encoding="utf-8", timeout=30)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {})


if __name__ == "__main__":
    unittest.main()
