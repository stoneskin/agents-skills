#!/usr/bin/env python3
"""Print only the ## Prompt section of a frozen exam case.

The examinee must never see ## Scoring. Usage: exam_prompt.py CASE.md
"""
import sys
from pathlib import Path


def extract(text: str) -> str:
    lines = text.splitlines()
    out, inside = [], False
    for line in lines:
        if line.strip() == "## Prompt":
            inside = True
            continue
        if inside and line.startswith("## "):
            break
        if inside:
            out.append(line)
    return "\n".join(out).strip()


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: exam_prompt.py CASE.md", file=sys.stderr)
        return 2
    prompt = extract(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not prompt:
        print("no ## Prompt section", file=sys.stderr)
        return 1
    print(prompt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
