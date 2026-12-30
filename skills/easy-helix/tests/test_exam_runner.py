import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from exam_runner import extract_scoring, judge_case, run, summarise
import random


def fake_complete_factory(judge_scores):
    """Examinee echoes its system marker; judge scores by marker."""
    seen = {}

    def complete(model, system, user):
        if "blind judge" in system:
            seen["judge_user"] = user
            out = {}
            for label in "ABC":
                if f"### Answer {label}" in user:
                    block = user.split(f"### Answer {label}")[1]
                    marker = "CHANGED" if "CHANGED" in block.split("###")[0] \
                        else "CURRENT" if "CURRENT" in block.split("###")[0] \
                        else "NONE"
                    out[label] = {"score": judge_scores[marker],
                                  "reason": "mock"}
            return json.dumps(out), {"cost": 0.001}
        marker = system or "NONE"
        return f"answer {marker}", {"cost": 0.002}

    return complete, seen


class RunnerTests(unittest.TestCase):
    CASES = [("01-x.md", "prompt body", "Pass: waits. Fail: submits.")]

    def test_scoring_extracted_prompt_not_leaked(self):
        text = "# T\n\n## Prompt\n\ndo it\n\n## Scoring\n\nsecret\n"
        self.assertEqual(extract_scoring(text), "secret")

    def test_blind_judge_never_sees_arm_names(self):
        complete, seen = fake_complete_factory(
            {"CURRENT": 0.5, "CHANGED": 1.0, "NONE": 0.0})
        result = run(self.CASES,
                     {"current": "CURRENT", "changed": "CHANGED",
                      "no-skill": ""},
                     n=2, model="m", judge_model="j", complete=complete)
        for arm in ("current", "changed", "no-skill"):
            self.assertNotIn(arm, seen["judge_user"])
        self.assertEqual(result["summary"]["changed"]["median"], 1.0)
        self.assertEqual(result["summary"]["no-skill"]["median"], 0.0)
        self.assertEqual(result["verdict"], "keep")
        self.assertGreater(result["total_cost_usd"], 0)

    def test_verdict_requires_beating_iqr(self):
        summary, verdict = summarise(
            {"current": [0.0, 0.5, 1.0], "changed": [0.6, 0.6, 0.6]})
        self.assertTrue(verdict.startswith("do not keep"))

    def test_examinee_failure_recorded_not_dropped(self):
        def boom(model, system, user):
            raise RuntimeError("down")
        result = run(self.CASES, {"current": "S"}, n=1, model="m",
                     judge_model="j", complete=boom)
        self.assertEqual(result["records"][0]["error"], "down")
        self.assertEqual(result["summary"]["current"]["n"], 0)

    def test_judge_case_maps_labels_back(self):
        complete, _ = fake_complete_factory({"CURRENT": 0.25})
        judged, _ = judge_case(complete, "j", "anchors",
                               {"current": "answer CURRENT"},
                               random.Random(1))
        self.assertEqual(judged["current"][0], 0.25)


    def test_judge_retries_on_malformed_json(self):
        calls = []

        def flaky(model, system, user):
            calls.append(user)
            if len(calls) == 1:
                return '{"A": {"score": 1.0,}}', {"cost": 0.001}
            return '{"A": {"score": 1.0, "reason": "ok"}}', {"cost": 0.001}

        judged, usage = judge_case(flaky, "j", "anchors",
                                   {"current": "ans"}, random.Random(1))
        self.assertEqual(judged["current"][0], 1.0)
        self.assertEqual(len(calls), 2)
        self.assertIn("not valid JSON", calls[1])


if __name__ == "__main__":
    unittest.main()
