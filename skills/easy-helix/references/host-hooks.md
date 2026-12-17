# Host hooks (optional session-start wiring)

Optional. The flow works without any hook: the `load-skills-first`
rule in `agents-md-rules.md` covers session start by instruction.
A hook makes it deterministic — `scripts/session_start.py` runs at
session start and injects the open TODO items (and, if configured, a
memory list) as context, whether or not the model follows the rule.

Nothing here is applied automatically. Paste the snippet for your
host by hand, adjust the paths, and check your host's current hook
documentation first — hook formats change between versions, and the
snippets below are shapes to adapt, not guaranteed-current config.

## The script contract

`scripts/session_start.py`:

- reads hook input JSON from stdin (uses `cwd` if present),
- prints one JSON object: `{"additionalContext": "..."}`,
- always exits 0 — a hook must never break the session,
- TODO section: runs the `todo` companion's `todo.py read` if found
  (`--skills <dir>` points at the installed-skills directory);
  skipped with a note if absent,
- memory section: only if `--memory-cmd "<command>"` is given (any
  command that prints a short memory list); omitted otherwise.

Test it before wiring:

```bash
echo '{"cwd": "."}' | python scripts/session_start.py --skills ~/.agents/skills
```

## Copilot CLI / VS Code Copilot harness

Hook files live in `~/.copilot/hooks/` as JSON. Create
`easy-helix-session-start.json`:

```json
{
  "version": 1,
  "hooks": {
    "sessionStart": [
      {
        "type": "command",
        "powershell": "python \"<path-to>/session_start.py\" --skills \"<skills-dir>\"",
        "bash": "python \"<path-to>/session_start.py\" --skills \"<skills-dir>\"",
        "timeoutSec": 30
      }
    ]
  }
}
```

Copy `session_start.py` next to it or point at the installed skill's
`scripts/` folder. Note: some editor versions do not run
`sessionStart` hooks even when the CLI does; if the injected block
never appears, the rule-based fallback still applies.

## Claude Code

In `~/.claude/settings.json` (or the project `.claude/settings.json`),
add a `SessionStart` hook. Claude Code injects a command hook's stdout
as context, so the script's JSON output shape may need adapting to
plain text — check the current docs for what your version expects:

```json
{
  "hooks": {
    "SessionStart": [
      {
        "hooks": [
          {
            "type": "command",
            "command": "python \"<path-to>/session_start.py\" --skills \"<skills-dir>\""
          }
        ]
      }
    ]
  }
}
```

## OpenCode

OpenCode loads skills from its skills directories and runs plugins
for lifecycle events; there is no drop-in JSON hook file equivalent
at the time of writing. Options, in order of effort:

1. Skip the hook; rely on the `load-skills-first` rule.
2. Wrap `session_start.py` in a small plugin that runs it on session
   creation and injects the output, following OpenCode's current
   plugin documentation.

## Removing the hook

Delete the JSON entry (or the plugin). The script itself is inert
when nothing calls it, and the flow does not depend on it.
