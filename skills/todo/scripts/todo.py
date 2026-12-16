#!/usr/bin/env python3
"""Read and update the two-layer TODO.md files (global ~/TODO.md and <repo>/TODO.md).

  todo.py read  [--repo-root .]
  todo.py add   TEXT [--source S] [--section Today|Backlog] [--global] [--repo-root .]
  todo.py done  QUERY [--global] [--today YYYY-MM-DD] [--repo-root .]

Missing files are skipped by `read` and never created by it. `add` creates a file from the template only
when there is something to record. Existing files keep their line endings and their other content.
"""
import argparse
import datetime
import os
import re
import sys
from pathlib import Path

TEMPLATE = (
    "# TODO\n\n"
    "> Agent note: before starting any work, read this file (and the global ~/TODO.md); update it when you finish.\n\n"
    "## Today\n\n## Backlog\n\n## Done (last 7 days)\n"
)
OPEN = re.compile(r"^- \[ \] (.*)$")
DONE_DATE = re.compile(r"^- \[[xX]\] .*[(\uff08](\d{4}-\d{2}-\d{2})[)\uff09]\s*$")
KEEP_DAYS = 7


def global_file() -> Path:
    return Path(os.environ.get("TODO_GLOBAL_FILE") or Path.home() / "TODO.md")


def load(path: Path):
    raw = path.read_bytes().decode("utf-8")
    newline = "\r\n" if "\r\n" in raw else "\n"
    return raw.replace("\r\n", "\n").split("\n"), newline


def save(path: Path, lines, newline):
    text = "\n".join(lines)
    if not text.endswith("\n"):
        text += "\n"
    path.write_bytes(text.replace("\n", newline).encode("utf-8"))


def section_range(lines, name):
    """(heading_index, end_index) of the section whose heading starts with name, or None."""
    for i, line in enumerate(lines):
        if line.startswith("## ") and line[3:].strip().lower().startswith(name.lower()):
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("## ")), len(lines))
            return i, end
    return None


def insert_in_section(lines, name, line, heading):
    found = section_range(lines, name)
    if not found:
        while lines and lines[-1] == "":
            lines.pop()
        lines.extend(["", heading, line, ""])
        return
    head, end = found
    last = head
    for j in range(head + 1, end):
        if lines[j].strip():
            last = j
    lines.insert(last + 1, line)


def target(args) -> Path:
    return global_file() if args.glob else Path(args.repo_root) / "TODO.md"


def cmd_read(args):
    paths = []
    for p in (global_file(), Path(args.repo_root) / "TODO.md"):
        if p.exists() and p.resolve() not in [q.resolve() for q in paths]:
            paths.append(p)
    if not paths:
        print("no TODO.md found (global or project); nothing to read")
        return 0
    for p in paths:
        lines, _ = load(p)
        print(f"== {p} ==")
        section = ""
        count = 0
        for line in lines:
            if line.startswith("## "):
                section = line[3:].strip()
            m = OPEN.match(line)
            if m and not section.lower().startswith("done"):
                print(f"[{section or '-'}] {m.group(1)}")
                count += 1
        if not count:
            print("no open checkbox items (read the file directly if it is free-form)")
    return 0


def cmd_add(args):
    path = target(args)
    text = args.text.strip()
    item = f"- [ ] {text}" + (f" (source: {args.source})" if args.source else "")
    if path.exists():
        lines, newline = load(path)
    else:
        lines, newline = TEMPLATE.split("\n"), "\n"
    for line in lines:
        m = OPEN.match(line)
        if m and m.group(1).strip() == item[6:]:
            print(f"already open in {path}: {text}")
            return 0
    if section_range(lines, args.section) or any(l.startswith("## ") for l in lines):
        insert_in_section(lines, args.section, item, f"## {args.section}")
    else:
        while lines and lines[-1] == "":
            lines.pop()
        lines.append(item)
    path.parent.mkdir(parents=True, exist_ok=True)
    save(path, lines, newline)
    print(f"added to {path} [{args.section}]: {item}")
    return 0


def cmd_done(args):
    path = target(args)
    if not path.exists():
        print(f"{path} does not exist", file=sys.stderr)
        return 1
    lines, newline = load(path)
    done = section_range(lines, "Done")
    skip = range(*done) if done else range(0)
    hits = [i for i, l in enumerate(lines)
            if i not in skip and OPEN.match(l) and args.query.lower() in l.lower()]
    if not hits:
        print(f"no open item matches '{args.query}' in {path}", file=sys.stderr)
        return 1
    if len(hits) > 1:
        print(f"'{args.query}' matches {len(hits)} open items in {path}; be more specific:", file=sys.stderr)
        for i in hits:
            print(f"  {lines[i]}", file=sys.stderr)
        return 2
    today = datetime.date.fromisoformat(args.today) if args.today else datetime.date.today()
    body = OPEN.match(lines[hits[0]]).group(1).strip()
    del lines[hits[0]]
    insert_in_section(lines, "Done", f"- [x] {body} ({today.isoformat()})", "## Done (last 7 days)")
    cutoff = today - datetime.timedelta(days=KEEP_DAYS)
    found = section_range(lines, "Done")
    head, end = found
    kept = []
    for l in lines[head + 1:end]:
        m = DONE_DATE.match(l)
        if m and datetime.date.fromisoformat(m.group(1)) < cutoff:
            continue
        kept.append(l)
    lines[head + 1:end] = kept
    save(path, lines, newline)
    print(f"done in {path}: {body}")
    return 0


def main(argv=None):
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--repo-root", default=".")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("read", parents=[common]).set_defaults(fn=cmd_read)
    a = sub.add_parser("add", parents=[common])
    a.add_argument("text")
    a.add_argument("--source")
    a.add_argument("--section", choices=["Today", "Backlog"], default="Today")
    a.add_argument("--global", dest="glob", action="store_true")
    a.set_defaults(fn=cmd_add)
    d = sub.add_parser("done", parents=[common])
    d.add_argument("query")
    d.add_argument("--global", dest="glob", action="store_true")
    d.add_argument("--today")
    d.set_defaults(fn=cmd_done)
    args = ap.parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
