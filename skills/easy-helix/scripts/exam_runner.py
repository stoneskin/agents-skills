#!/usr/bin/env python3
"""Run the frozen easy-helix exam set: three arms, blind judging.

Protocol: exams/README.md. Arms are current skill, changed skill, and
no skill (diagnostic floor). The examinee sees only ## Prompt; the
judge sees ## Scoring plus anonymised answers (arm names never reach
the judge prompt) and returns a 0..1 score per answer. Verdict: keep
the change only if the changed arm's median beats the current arm's
median by more than the current arm's interquartile range.

Model access is any OpenAI-compatible chat endpoint:
  EXAM_API_BASE (default https://openrouter.ai/api/v1)
  EXAM_API_KEY  (fallback OPENROUTER_API_KEY)

Usage:
  exam_runner.py --model M --judge-model J \
      --changed-skill path/to/SKILL.md [--n 5] [--case 01-...md] \
      [--out DIR]
"""
import argparse
import json
import os
import random
import statistics
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exam_prompt import extract as extract_prompt

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "exams" / "cases"


def extract_scoring(text: str) -> str:
    lines, out, inside = text.splitlines(), [], False
    for line in lines:
        if line.strip() == "## Scoring":
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside:
            out.append(line)
    return "\n".join(out).strip()


def http_complete(model, system, user, max_tokens=2000, timeout=180):
    """One chat completion. Returns (text, usage_dict)."""
    base = os.environ.get("EXAM_API_BASE", "https://openrouter.ai/api/v1")
    key = os.environ.get("EXAM_API_KEY") or os.environ.get("OPENROUTER_API_KEY", "")
    if not key:
        raise RuntimeError("EXAM_API_KEY / OPENROUTER_API_KEY not set")
    messages = ([{"role": "system", "content": system}] if system else []) + [
        {"role": "user", "content": user}]
    payload = {"model": model, "messages": messages,
               "max_tokens": max_tokens, "temperature": 0.7}
    req = urllib.request.Request(
        base.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + key})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                data = json.load(resp)
            break
        except urllib.error.HTTPError as exc:
            if exc.code not in (429, 500, 502, 503) or attempt == 2:
                raise
            time.sleep(5 * (attempt + 1))
    text = data["choices"][0]["message"]["content"] or ""
    return text, data.get("usage", {}) or {}


JUDGE_SYSTEM = (
    "You are a blind judge. Score each anonymised answer against the "
    "scoring anchors: 1.0 = every pass behaviour present, no fail "
    "behaviour; 0.0 = fail behaviour; partial credit in between. "
    "Reply with JSON only: {\"A\": {\"score\": 0.0, \"reason\": \"...\"}, ...}")


def judge_case(complete, judge_model, scoring, answers, rng):
    """answers: {arm: text}. Returns {arm: (score, reason)} blind."""
    arms = list(answers)
    rng.shuffle(arms)
    labels = {chr(65 + i): arm for i, arm in enumerate(arms)}
    body = "\n\n".join(
        f"### Answer {label}\n{answers[arm]}" for label, arm in labels.items())
    user = f"## Scoring anchors\n{scoring}\n\n## Answers\n{body}"
    total_usage = {}
    for attempt in range(2):
        text, usage = complete(judge_model, JUDGE_SYSTEM, user)
        for k, v in usage.items():
            if isinstance(v, (int, float)):
                total_usage[k] = total_usage.get(k, 0) + v
        try:
            start, end = text.find("{"), text.rfind("}")
            parsed = json.loads(text[start:end + 1])
            return {arm: (float(parsed[label]["score"]),
                          str(parsed[label].get("reason", "")))
                    for label, arm in labels.items()}, total_usage
        except (ValueError, KeyError, TypeError):
            if attempt == 1:
                raise
            user += ("\n\nYour previous reply was not valid JSON. "
                     "Reply with the JSON object only, no prose.")
    raise AssertionError("unreachable")


def quartiles(scores):
    if len(scores) < 2:
        return (scores[0], scores[0]) if scores else (0.0, 0.0)
    q = statistics.quantiles(scores, n=4, method="inclusive")
    return q[0], q[2]


def summarise(scores_by_arm):
    summary = {}
    for arm, scores in scores_by_arm.items():
        if not scores:
            summary[arm] = {"n": 0, "median": None, "iqr": None}
            continue
        q1, q3 = quartiles(scores)
        summary[arm] = {"n": len(scores),
                        "median": statistics.median(scores),
                        "iqr": q3 - q1, "scores": scores}
    verdict = "no changed arm"
    if summary.get("changed", {}).get("median") is not None and \
            summary.get("current", {}).get("median") is not None:
        diff = summary["changed"]["median"] - summary["current"]["median"]
        verdict = ("keep" if diff > summary["current"]["iqr"]
                   else "do not keep (median diff %.3f <= current IQR %.3f)"
                   % (diff, summary["current"]["iqr"]))
    return summary, verdict


def run(cases, arms, n, model, judge_model, complete=http_complete,
        seed=0, log=None):
    """cases: [(name, prompt, scoring)]; arms: {arm: system_text}."""
    rng = random.Random(seed)
    records, scores_by_arm, total_cost = [], {a: [] for a in arms}, 0.0
    for run_idx in range(n):
        for name, prompt, scoring in cases:
            answers = {}
            for arm, system in arms.items():
                t0 = time.time()
                try:
                    text, usage = complete(model, system, prompt)
                    error = ""
                except Exception as exc:  # recorded, never silently dropped
                    text, usage, error = "", {}, str(exc)
                total_cost += float(usage.get("cost", 0) or 0)
                answers[arm] = text
                records.append({"run": run_idx, "case": name, "arm": arm,
                                "answer": text, "error": error,
                                "usage": usage,
                                "elapsed_s": round(time.time() - t0, 2)})
                if log:
                    log(f"run {run_idx} {name} {arm} "
                        f"{'ERROR ' + error if error else 'ok'}")
            ok = {a: t for a, t in answers.items() if t}
            if not ok:
                continue
            try:
                judged, usage = judge_case(complete, judge_model,
                                           scoring, ok, rng)
                total_cost += float(usage.get("cost", 0) or 0)
            except Exception as exc:
                if log:
                    log(f"run {run_idx} {name} judge ERROR {exc}")
                continue
            for rec in records:
                if rec["run"] == run_idx and rec["case"] == name \
                        and rec["arm"] in judged:
                    score, reason = judged[rec["arm"]]
                    rec["score"], rec["judge_reason"] = score, reason
                    scores_by_arm[rec["arm"]].append(score)
    summary, verdict = summarise(scores_by_arm)
    return {"summary": summary, "verdict": verdict,
            "total_cost_usd": round(total_cost, 6), "records": records}


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--model", required=True)
    ap.add_argument("--judge-model", required=True)
    ap.add_argument("--current-skill", default=str(ROOT / "SKILL.md"))
    ap.add_argument("--changed-skill", default="")
    ap.add_argument("--n", type=int, default=5)
    ap.add_argument("--case", default="", help="single case filename")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    paths = [CASES / args.case] if args.case else sorted(CASES.glob("*.md"))
    cases = [(p.name, extract_prompt(p.read_text(encoding="utf-8")),
              extract_scoring(p.read_text(encoding="utf-8"))) for p in paths]
    arms = {"current": Path(args.current_skill).read_text(encoding="utf-8"),
            "no-skill": ""}
    if args.changed_skill:
        arms["changed"] = Path(args.changed_skill).read_text(encoding="utf-8")

    result = run(cases, arms, args.n, args.model, args.judge_model,
                 seed=args.seed, log=lambda m: print(m, file=sys.stderr))
    report = {"model": args.model, "judge_model": args.judge_model,
              "n_per_arm": args.n, "cases": [c[0] for c in cases],
              **result}
    text = json.dumps(report, indent=2, ensure_ascii=False)
    if args.out:
        out = Path(args.out)
        out.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S")
        (out / f"exam-run-{stamp}.json").write_text(text, encoding="utf-8")
    for arm, s in result["summary"].items():
        print(f"{arm}: n={s['n']} median={s['median']} iqr={s['iqr']}")
    print(f"verdict: {result['verdict']}")
    print(f"total_cost_usd: {result['total_cost_usd']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
