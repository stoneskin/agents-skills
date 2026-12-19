import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "session_start.py"


class EmptyOutputTests(unittest.TestCase):
    def test_a_command_that_succeeds_with_no_output_does_not_print_none(self):
        with tempfile.TemporaryDirectory() as tmp:
            skills = Path(tmp) / "skills"
            (skills / "todo" / "scripts").mkdir(parents=True)
            (skills / "todo" / "scripts" / "todo.py").write_text("pass\n", encoding="utf-8")
            quiet = Path(tmp) / "quiet.py"
            quiet.write_text("pass\n", encoding="utf-8")
            mem = f'"{Path(sys.executable).as_posix()}" "{quiet.as_posix()}"'
            r = subprocess.run(
                [sys.executable, str(SCRIPT), "--skills", str(skills), "--memory-cmd", mem],
                input=json.dumps({"cwd": tmp}), capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        ctx = json.loads(r.stdout)["additionalContext"]
        self.assertNotIn("None", ctx)
        self.assertIn("### Open TODO items (todo.py read)", ctx)
        self.assertIn("### Saved memories", ctx)


if __name__ == "__main__":
    unittest.main()
