#!/usr/bin/env python3
"""Cross-platform installer for the agents-skills shelf.

By default installs the latest main of the public shelf repository: it first
resolves and shows the exact commit (short SHA, date, title) and the skill
list, and downloads/installs only after the user confirms (--yes skips the
prompt for scripting; --pin <sha> installs a specific commit instead, still
shown and confirmed; --dry-run only shows the plan). Every selected skill
is validated (SKILL.md frontmatter: name matches the directory, description
present) before anything is written to the chosen hosts' skills directories.
Pure standard library; runs on Windows, macOS, and Linux with Python 3.9+.

Failure semantics: a failed download or any validation problem stops the
whole run before anything is written. The copy step runs per destination;
a failure in one destination is reported and the rest still install, and
the exit code is nonzero if any destination failed.

Host skills directories (personal scope, per each host's public docs):
  copilot   ~/.copilot/skills            (GitHub Docs, Copilot CLI skills)
  claude    ~/.claude/skills             (Claude Code personal skills)
  opencode  ~/.config/opencode/skills    (OpenCode global config skills;
                                          also reads ~/.claude/skills and
                                          ~/.agents/skills for compatibility)
By default all three hosts are installed (--host all). Repeat --host to
pick a subset, e.g. --host claude --host opencode. Use --dest <path> for
a single custom directory (cannot be combined with multiple hosts).
"""

import argparse
import io
import json
import shutil
import ssl
import subprocess
import os
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_REPO = "stoneskin/agents-skills"
LOCK_NAME = ".agents-skills.lock.json"
TRACKERS = ("jira", "github-issues")
ALL_HOSTS = ("copilot", "claude", "opencode")


def host_dest(host):
    home = Path.home()
    if host == "copilot":
        return home / ".copilot" / "skills"
    if host == "claude":
        return home / ".claude" / "skills"
    if host == "opencode":
        return home / ".config" / "opencode" / "skills"
    return None


def is_link(target):
    is_junction = getattr(target, "is_junction", None)
    return (target.is_symlink()
            or (is_junction is not None and is_junction())
            or os.path.islink(target))


def remove_target(target):
    if is_link(target):
        try:
            target.unlink()
        except OSError:
            # Windows directory symlinks and junctions are removed with
            # rmdir; unlink only handles file links there. rmdir on a
            # junction removes the junction, not the linked directory.
            os.rmdir(target)
    elif target.exists():
        shutil.rmtree(target)


def make_link(src, target):
    """Symlink target -> src; on Windows fall back to a junction."""
    try:
        target.symlink_to(src, target_is_directory=True)
        return "symlink"
    except OSError:
        if os.name != "nt":
            raise
    result = subprocess.run(
        ["cmd", "/c", "mklink", "/J", str(target), str(src)],
        capture_output=True, text=True)
    if result.returncode != 0:
        raise OSError(result.stderr.strip() or "mklink /J failed")
    return "junction"


def link_supported(dest):
    """Probe whether directory links can be created inside dest."""
    probe_src = dest / ".link-probe-src"
    probe_dst = dest / ".link-probe"
    try:
        dest.mkdir(parents=True, exist_ok=True)
        probe_src.mkdir(exist_ok=True)
        make_link(probe_src, probe_dst)
        return True
    except OSError:
        return False
    finally:
        for probe in (probe_dst, probe_src):
            try:
                if probe.is_symlink():
                    probe.unlink()
                elif probe.exists():
                    os.rmdir(probe)
            except OSError:
                pass

def parse_frontmatter(text):
    """Return {key: value} from a leading --- YAML block (flat keys only)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    current = None
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if line[:1] in (" ", "\t") and current:
            fields[current] = (fields[current] + " " + line.strip()).strip()
            continue
        if ":" in line:
            key, _, value = line.partition(":")
            current = key.strip()
            fields[current] = value.strip().strip("\"'")
    return None  # no closing ---


def open_url(req, timeout):
    """urlopen with one retry for TLS-inspecting proxies.

    Behind a corporate proxy (e.g. Zscaler) the intercepting root CA
    sits in the OS trust store but may lack the critical Basic
    Constraints extension Python 3.13+ strict verification demands
    (CERTIFICATE_VERIFY_FAILED: Basic Constraints of CA cert not
    marked critical), while curl/schannel accept it. On that specific
    failure, retry with the system default context and only the
    strict flag cleared; certificate verification stays required.
    """
    try:
        return urllib.request.urlopen(req, timeout=timeout)
    except urllib.error.URLError as exc:
        if not isinstance(exc.reason, ssl.SSLCertVerificationError):
            raise
        ctx = ssl.create_default_context()
        strict = getattr(ssl, "VERIFY_X509_STRICT", 0)
        if strict:
            ctx.verify_flags &= ~strict
        print("note: TLS verification failed with strict checks "
              f"({exc.reason}); retrying with system trust store and "
              "strict flag cleared (verification still required). "
              "Behind a TLS-inspecting proxy you can also point "
              "SSL_CERT_FILE at the proxy root CA bundle.",
              file=sys.stderr)
        return urllib.request.urlopen(req, timeout=timeout, context=ctx)


def resolve_commit(repo, ref):
    """Resolve ref to {sha, date, title} via the GitHub API (no token).

    Returns None on any API failure; the caller decides whether that is
    fatal (it is for latest-main, so we never silently install an
    unshown commit).
    """
    url = f"https://api.github.com/repos/{repo}/commits/{ref}"
    req = urllib.request.Request(url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "agents-skills-installer",
    })
    try:
        with open_url(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        commit = data["commit"]
        return {
            "sha": data["sha"],
            "date": commit["committer"]["date"],
            "title": commit["message"].splitlines()[0],
        }
    except (urllib.error.URLError, OSError, ValueError, KeyError,
            IndexError) as exc:
        # Never swallow the reason: "could not resolve" with no cause
        # leaves the user guessing (rate limit? TLS? proxy?).
        detail = getattr(exc, "code", None)
        print(f"note: GitHub API resolve failed for {ref}: {exc}"
              + (f" (HTTP {detail})" if detail else ""), file=sys.stderr)
        return resolve_via_git(repo, ref)


def resolve_via_git(repo, ref):
    """Fallback: `git ls-remote` needs no API quota. Branch/tag refs
    only; returns {sha, date: None, title: None} or None."""
    if not shutil.which("git"):
        return None
    try:
        out = subprocess.run(
            ["git", "ls-remote", f"https://github.com/{repo}.git",
             f"refs/heads/{ref}", f"refs/tags/{ref}"],
            capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    for line in out.stdout.splitlines():
        sha = line.split()[0] if line.split() else ""
        if len(sha) == 40:
            print(f"note: resolved {ref} via git ls-remote: {sha[:7]}",
                  file=sys.stderr)
            return {"sha": sha, "date": None, "title": None}
    return None


def fetch_remote_catalog(repo, sha):
    """Fetch index.json at sha (for the pre-confirm skill list)."""
    url = f"https://raw.githubusercontent.com/{repo}/{sha}/index.json"
    try:
        with open_url(url, timeout=30) as resp:
            catalog = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, OSError, ValueError) as exc:
        sys.exit(f"error: could not fetch shelf catalog ({exc}); "
                 "nothing was installed.")
    return {s["name"]: s for s in catalog.get("skills", [])}


def fetch_shelf(repo, sha):
    """Download the tarball at sha and extract to a temp dir. Returns Path."""
    url = f"https://codeload.github.com/{repo}/tar.gz/{sha}"
    print(f"Downloading {url}")
    try:
        with open_url(url, timeout=60) as resp:
            data = resp.read()
    except (urllib.error.URLError, OSError) as exc:
        sys.exit(f"error: download failed ({exc}); nothing was installed.")
    tmp = Path(tempfile.mkdtemp(prefix="agents-skills-"))
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            members = tar.getmembers()
            for m in members:  # refuse path traversal outside the temp dir
                target = (tmp / m.name).resolve()
                if not str(target).startswith(str(tmp.resolve())):
                    sys.exit(f"error: unsafe path in tarball: {m.name}")
            tar.extractall(tmp)
    except tarfile.TarError as exc:
        sys.exit(f"error: could not extract tarball ({exc}); nothing installed.")
    roots = [p for p in tmp.iterdir() if (p / "index.json").is_file()]
    if len(roots) != 1:
        sys.exit("error: tarball does not look like the shelf (no index.json).")
    return roots[0]


def load_catalog(shelf_root):
    index = shelf_root / "index.json"
    if not index.is_file():
        sys.exit(f"error: {index} not found; is this the shelf root?")
    catalog = json.loads(index.read_text(encoding="utf-8"))
    return {s["name"]: s for s in catalog.get("skills", [])}


def validate(shelf_root, catalog, names):
    """Validate all selected skills before any write. Returns error list."""
    errors = []
    for name in names:
        entry = catalog.get(name)
        if entry is None:
            errors.append(f"{name}: not in the shelf catalog")
            continue
        skill_md = shelf_root / entry["path"] / "SKILL.md"
        if not skill_md.is_file():
            errors.append(f"{name}: missing {entry['path']}/SKILL.md")
            continue
        fields = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fields is None:
            errors.append(f"{name}: SKILL.md has no frontmatter block")
            continue
        if fields.get("name") != name:
            errors.append(
                f"{name}: frontmatter name is {fields.get('name')!r}, "
                "must match the directory name"
            )
        desc = fields.get("description", "")
        if not desc:
            errors.append(f"{name}: frontmatter description is empty")
        elif len(desc) > 1024:
            errors.append(f"{name}: description is {len(desc)} chars (max 1024)")
    return errors



def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Install skills from the public agents-skills shelf "
        "into host agents' skills directories. Validates everything first; "
        "a failed download or validation writes nothing."
    )
    ap.add_argument("--host", action="append", dest="hosts", metavar="HOST",
                    choices=["copilot", "claude", "opencode", "all", "custom"],
                    help="target host; repeatable. 'all' (the default) means "
                    "copilot + claude + opencode; custom needs --dest")
    ap.add_argument("--dest", type=Path,
                    help="single skills directory to install into; cannot be "
                    "combined with multiple hosts or --host all")
    ap.add_argument("--skill", action="append", dest="skills", metavar="NAME",
                    help="install only this skill; repeatable (default: all)")
    ap.add_argument("--repo", default=DEFAULT_REPO,
                    help=f"shelf repository (default: {DEFAULT_REPO})")
    ap.add_argument("--pin", metavar="SHA",
                    help="install this commit instead of latest main "
                    "(still shown and confirmed unless --yes)")
    ap.add_argument("--yes", action="store_true",
                    help="skip the confirmation prompt (for scripting)")
    ap.add_argument("--shelf-root", type=Path,
                    help="use a local shelf checkout instead of downloading "
                    "(offline / testing; no API lookup, no prompt)")
    ap.add_argument("--copy", action="store_true",
                    help="copy into each host directory instead of the "
                    "default npx-compatible layout (one copy under "
                    "~/.agents/skills, linked into each host)")
    ap.add_argument("--all", action="store_true",
                    help="install every skill on the shelf (the old "
                    "no-flag default; interactive runs now show a "
                    "checklist with the easy-helix trio preselected)")
    ap.add_argument("--with-memory", action="store_true",
                    help="also install the open-memex memory plugin "
                    "(npm install -g open-memex, then run open-memex init); "
                    "memory is part of the easy-helix loop")
    ap.add_argument("--dry-run", action="store_true",
                    help="show the commit and plan; ask nothing, write nothing")
    args = ap.parse_args(argv)

    # Resolve target destinations: list of (host, dest).
    hosts = args.hosts or ["all"]
    if "all" in hosts:
        hosts = list(ALL_HOSTS) + [h for h in hosts
                                   if h not in ALL_HOSTS and h != "all"]
    hosts = list(dict.fromkeys(hosts))  # dedupe, keep order
    if args.dest is not None:
        if args.hosts and (len(hosts) > 1 or hosts == list(ALL_HOSTS)):
            ap.error("--dest names a single directory and cannot be combined "
                     "with multiple hosts or --host all; drop --dest or "
                     "pick one --host")
        label = hosts[0] if args.hosts and hosts[0] != "all" else "custom"
        dests = [(label, args.dest.expanduser())]
    else:
        if "custom" in hosts:
            ap.error("--host custom requires --dest")
        dests = [(h, host_dest(h)) for h in hosts]

    # Resolve exactly what would be installed, before downloading anything.
    commit = None  # {sha, date, title} for remote installs
    if args.shelf_root:
        shelf_root = args.shelf_root.expanduser()
        catalog = load_catalog(shelf_root)
    else:
        if args.pin:
            commit = resolve_commit(args.repo, args.pin)
            if commit is None:  # user named the commit; show it as given
                commit = {"sha": args.pin, "date": None, "title": None}
        else:
            commit = resolve_commit(args.repo, "main")
            if commit is None:
                sys.exit("error: could not resolve latest main via the "
                         "GitHub API; nothing was installed. "
                         "Use --pin <sha> to install a known commit.")
        catalog = fetch_remote_catalog(args.repo, commit["sha"])
        shelf_root = None  # downloaded only after confirmation
    names = args.skills or sorted(catalog)
    if not args.skills and not args.all and not args.yes \
            and not args.dry_run and sys.stdin.isatty():
        default = [n for n in ("easy-helix", "todo",
                               "verification-before-completion")
                   if n in catalog]
        print("Select skills to install (default: the easy-helix trio"
              " + memory):")
        for i, name in enumerate(sorted(catalog), 1):
            mark = "x" if name in default else " "
            print(f"  [{mark}] {i:2d}. {name} "
                  f"v{catalog[name].get('version', '?')}")
        print("  [x]  M. open-memex memory plugin (npm)")
        try:
            answer = input("Enter = default trio + memory; 'all' = "
                           "everything; or numbers/names separated by "
                           "commas (add M for memory): ").strip()
        except EOFError:
            answer = ""
        if answer.lower() == "all":
            names = sorted(catalog)
            args.with_memory = True
        elif answer:
            picked = []
            for token in answer.replace(",", " ").split():
                if token.upper() == "M":
                    args.with_memory = True
                elif token.isdigit() and 1 <= int(token) <= len(catalog):
                    picked.append(sorted(catalog)[int(token) - 1])
                else:
                    picked.append(token)
            names = picked
        else:
            names = default
            args.with_memory = True
    unknown = [n for n in names if n not in catalog]
    if unknown:
        sys.exit(f"error: not in the shelf catalog: {', '.join(unknown)}; "
                 "nothing was installed.")

    if commit is None:
        print(f"Shelf: {args.repo} (local checkout: {shelf_root})")
    else:
        label = "pinned" if args.pin else "latest main"
        print(f"Shelf: {args.repo} @ {commit['sha'][:12]} ({label})")
        if commit["date"] or commit["title"]:
            print(f"Commit: {commit['date'] or '?'}  {commit['title'] or ''}")
    for host, dest in dests:
        print(f"Dest:  {dest}  (host: {host})")
    for name in names:
        print(f"  {name}  v{catalog[name].get('version', '?')}")
    chosen_trackers = [t for t in TRACKERS if t in names]
    if len(chosen_trackers) == 2:
        print("note: both tracker adapters selected (jira, github-issues); "
              "that is fine - the workflow picks one per context. "
              "Use --skill to install only the one you need.")
    elif not chosen_trackers:
        print("note: no tracker adapter selected (jira / github-issues); "
              "ticket-driven workflows will fall back to pasted text.")
    if "easy-helix" in names and not args.with_memory:
        print("note: memory is part of the easy-helix loop (session-start "
              "recall, retrospective lessons). It is not a shelf skill; "
              "rerun with --with-memory to install the open-memex plugin, "
              "or see https://github.com/stoneskin/open-memex")
    if args.with_memory:
        print("memory: open-memex plugin will be installed after the "
              "skills (npm install -g open-memex)")

    if args.dry_run:
        print("dry-run: nothing written.")
        return 0

    if commit is not None and not args.yes:
        where = ", ".join(str(d) for _, d in dests)
        try:
            answer = input(f"Install {len(names)} skill(s) from "
                           f"{commit['sha'][:12]} into {where}? [y/N] ")
        except EOFError:
            answer = ""
        if answer.strip().lower() not in ("y", "yes"):
            print("aborted: nothing was installed.")
            return 1

    if shelf_root is None:
        shelf_root = fetch_shelf(args.repo, commit["sha"])
        catalog = load_catalog(shelf_root)
    errors = validate(shelf_root, catalog, names)
    if errors:
        for e in errors:
            print(f"error: {e}", file=sys.stderr)
        sys.exit("validation failed; nothing was installed.")

    installed = [{"name": name,
                  "version": catalog[name].get("version"),
                  "path": catalog[name]["path"]} for name in names]
    central = Path.home() / ".agents" / "skills"
    use_links = not args.copy and args.dest is None
    if use_links and not all(link_supported(dest) for _, dest in dests):
        print("note: directory links not permitted here (Windows needs "
              "Developer Mode or admin); falling back to per-host copies. "
              "If you also install with npx, remove the duplicate copy "
              f"under {central}.", file=sys.stderr)
        use_links = False
    if use_links:
        print(f"layout: npx-compatible - one copy under {central}, "
              "linked into each host directory (--copy for per-host copies).")
    elif args.copy:
        dupes = [name for name in names if (central / name).exists()]
        if dupes:
            print(f"warning: {', '.join(dupes)} also present under "
                  f"{central} (npx skills install). Two copies of the same "
                  "skill can leave a host loading the stale one; remove the "
                  "copy you do not use.", file=sys.stderr)

    failures = []
    if use_links:
        try:
            central.mkdir(parents=True, exist_ok=True)
            for name in names:
                src = shelf_root / catalog[name]["path"]
                target = central / name
                remove_target(target)
                shutil.copytree(src, target)
            lock = {
                "repo": args.repo,
                "commit": commit["sha"] if commit else None,
                "pin": commit["sha"] if commit else None,
                "source": (f"{args.repo}@{commit['sha']}" if commit
                           else f"local:{shelf_root}"),
                "layout": "link",
                "dest": str(central),
                "installed_at": datetime.now(timezone.utc).isoformat(),
                "skills": installed,
            }
            (central / LOCK_NAME).write_text(
                json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            print(f"error: install into {central} failed: {exc}",
                  file=sys.stderr)
            return 1
    for host, dest in dests:
        try:
            dest.mkdir(parents=True, exist_ok=True)
            for name in names:
                src = shelf_root / catalog[name]["path"]
                target = dest / name
                remove_target(target)
                if use_links:
                    make_link(central / name, target)
                else:
                    shutil.copytree(src, target)
            if not use_links:
                lock = {
                    "repo": args.repo,
                    "commit": commit["sha"] if commit else None,
                    "pin": commit["sha"] if commit else None,
                    "source": (f"{args.repo}@{commit['sha']}" if commit
                               else f"local:{shelf_root}"),
                    "host": host,
                    "dest": str(dest),
                    "installed_at": datetime.now(timezone.utc).isoformat(),
                    "skills": installed,
                }
                (dest / LOCK_NAME).write_text(
                    json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        except OSError as exc:
            failures.append((host, dest, exc))
            print(f"error: install into {dest} (host: {host}) failed: {exc}",
                  file=sys.stderr)
            continue
        print(f"Installed {len(installed)} skill(s) into {dest} "
              f"(host: {host})"
              + (f"; linked from {central}" if use_links
                 else f"; lock: {dest / LOCK_NAME}"))
    if failures:
        print(f"{len(failures)} of {len(dests)} destination(s) failed; "
              "see errors above.", file=sys.stderr)
        return 1
    if args.with_memory:
        npm = shutil.which("npm")
        if npm is None:
            print("note: npm not found; install memory manually: "
                  "npm install -g open-memex && open-memex init "
                  "(https://github.com/stoneskin/open-memex)")
        else:
            print("Installing open-memex memory plugin "
                  "(npm install -g open-memex) ...")
            result = subprocess.run([npm, "install", "-g", "open-memex"])
            if result.returncode != 0:
                print("error: npm install -g open-memex failed; skills "
                      "are installed, memory is not. Retry manually: "
                      "npm install -g open-memex && open-memex init",
                      file=sys.stderr)
                return 1
            print("open-memex installed. Finish setup with: "
                  "open-memex init")
    return 0


if __name__ == "__main__":
    sys.exit(main())
