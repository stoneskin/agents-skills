"""Preflight for easy-helix: report what the repo is, the AGENTS.md state,
the tools on PATH, and which companion skills are installed.

Usage: python preflight.py <repo-root> [--skills-dir <dir>]...

Prints a short report (one fact per line). Read-only: never installs
anything, never writes in the repo, never calls an LLM, never sends code
anywhere.

  - Repo kind: code-heavy vs config/docs, from tracked file extensions.
  - AGENTS.md: only REPORTED (root present or missing, nested ones);
    creating or updating it is an Option at Gate 2, not a preflight act.
  - Tools: git is the only hard need. gh (PRs) is reported if present.
    A code graph is optional and off unless the user asks; an existing
    graph directory is reported, never built or refreshed here.
  - Companions: doc-probe, verification-before-completion, todo and
    one tracker adapter (jira or github-issues) are optional.
    Missing ones are reported with the install command to suggest
    to the user; the flow never blocks on them. The tracker line is
    picked from the git remote: github.com recommends
    github-issues, anything else (or no remote) recommends jira.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

CODE_EXT = {
    ".py", ".java", ".cs", ".ts", ".tsx", ".js", ".jsx", ".mjs", ".go", ".rb", ".rs", ".php",
    ".kt", ".kts", ".scala", ".swift", ".c", ".h", ".cpp", ".cc", ".hpp",
}
CONFIG_EXT = {
    ".yaml", ".yml", ".json", ".tf", ".tfvars", ".bicep", ".template", ".sh", ".ps1", ".groovy",
}
MIN_CODE_FILES = 20
MIN_CODE_SHARE = 0.5

COMPANIONS = ("doc-probe", "verification-before-completion", "todo")
TRACKERS = ("jira", "github-issues")
# Common installed-skills locations across hosts; override with --skills-dir.
DEFAULT_SKILLS_DIRS = (
    Path.home() / ".agents" / "skills",
    Path.home() / ".claude" / "skills",
    Path.home() / ".copilot" / "skills",
    Path.home() / ".config" / "opencode" / "skills",
)
GRAPH_DIRS = ("graphify-out", ".codegraph", "graph")


def git(repo: Path, *args: str) -> str:
    try:
        r = subprocess.run(["git", "-C", str(repo), *args], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
    except OSError:
        return ""
    return r.stdout if r.returncode == 0 else ""


def list_files(repo: Path) -> list[str]:
    out = git(repo, "ls-files")
    if out:
        return [p for p in out.splitlines() if p]
    skip = {".git", "node_modules", *GRAPH_DIRS}
    return [str(p.relative_to(repo)).replace("\\", "/")
            for p in repo.rglob("*") if p.is_file() and not (set(p.parts) & skip)]


def classify(repo: Path) -> tuple[str, int, int]:
    ext = Counter(Path(p).suffix.lower() for p in list_files(repo))
    code = sum(n for e, n in ext.items() if e in CODE_EXT)
    config = sum(n for e, n in ext.items() if e in CONFIG_EXT)
    share = code / (code + config) if code + config else 0.0
    kind = "code" if code >= MIN_CODE_FILES and share >= MIN_CODE_SHARE else "iac-or-docs"
    return kind, code, config


def agents_step(repo: Path) -> list[str]:
    files = [p for p in list_files(repo) if p.split("/")[-1] == "AGENTS.md"]
    root = repo / "AGENTS.md"
    nested = sorted(p for p in files if p != "AGENTS.md")
    if root.exists():
        lines = len(root.read_text(encoding="utf-8", errors="replace").splitlines())
        out = [f"AGENTS.md: root present ({lines} lines, tracked: {'AGENTS.md' in files})"]
    else:
        out = ["AGENTS.md: MISSING at the repo root (creating it is an Option at Gate 2)"]
    if nested:
        out.append(f"AGENTS.md nested: {len(nested)} ({', '.join(nested[:5])}{', ...' if len(nested) > 5 else ''})")
    return out


def tools_step(repo: Path) -> list[str]:
    out = []
    out.append("git: present" if shutil.which("git") else "git: MISSING (required for every repo step)")
    out.append("gh: present" if shutil.which("gh") else "gh: not on PATH (only needed for PR steps; report, do not block)")
    graphs = [d for d in GRAPH_DIRS if (repo / d).is_dir()]
    if graphs:
        out.append(f"code graph: existing {', '.join(graphs)}/ (use it for Gather and Impact; not rebuilt)")
    else:
        out.append("code graph: none (optional, off unless the user asks; never send code to an external service to build one)")
    return out


def tracker_pick(repo: Path) -> tuple[str, str]:
    """Pick the tracker adapter to recommend from the git remote.

    A github.com remote means GitHub Issues; anything else, or no
    remote at all, means Jira. Returns (adapter, reason).
    """
    url = git(repo, "remote", "get-url", "origin").strip()
    if "github.com" in url:
        return "github-issues", f"origin is {url}"
    if url:
        return "jira", f"origin is {url} (not github.com)"
    return "jira", "no origin remote"


def companions_step(repo: Path, skills_dirs: list[Path]) -> list[str]:
    tracker, reason = tracker_pick(repo)
    wanted = (*COMPANIONS, tracker)
    dirs = skills_dirs or [d for d in DEFAULT_SKILLS_DIRS if d.is_dir()]
    if not dirs:
        return [f"tracker: recommend {tracker} ({reason})",
                "companions: no installed-skills directory found; check skipped "
                "(companions are optional and never block the flow)"]
    present = [n for n in wanted if any((d / n / "SKILL.md").exists() for d in dirs)]
    missing = [n for n in wanted if n not in present]
    out = [f"tracker: recommend {tracker} ({reason})",
           f"companions: present {', '.join(present) if present else 'none'} "
           f"(searched {', '.join(str(d) for d in dirs)})"]
    if missing:
        flags = " ".join(f"--skill {n}" for n in missing)
        out.append(f"companions: missing {', '.join(missing)} (optional). Suggest to the user, "
                   f"install only after a yes: npx skills add stoneskin/agents-skills {flags}")
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Read-only easy-helix preflight report for a repo.")
    parser.add_argument("repo", help="repo root to inspect")
    parser.add_argument("--skills-dir", action="append", default=[],
                        help="installed-skills directory to check for companions "
                             "(repeatable; default: common host locations)")
    args = parser.parse_args(argv)

    repo = Path(args.repo).resolve()
    if not repo.is_dir():
        print(f"repo: {repo} (not a directory)")
        return 2
    kind, code, config = classify(repo)
    print(f"repo: {repo}")
    print(f"repo-kind: {kind} ({code} code files, {config} config/script files; "
          f"code-heavy needs >= {MIN_CODE_FILES} code files and >= {int(MIN_CODE_SHARE * 100)}% share)")
    for line in agents_step(repo):
        print(line)
    for line in tools_step(repo):
        print(line)
    for line in companions_step(repo, [Path(d).expanduser() for d in args.skills_dir]):
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
