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

## Mid-work trigger reminder (optional)

The flow's mid-work rule — a new requirement, an overturned decision,
or an idea outside the approved scope re-enters Gate 1/Gate 2 — is
text the model must remember. A hook can repeat it deterministically
on every user message, but only while a plan is actually in progress:
the skill writes `.easy-helix/active` in the repo root at Implement
and deletes it when the work closes, and the hook stays silent
without that marker, so unrelated sessions get no noise. The marker
is repo-global, not per-session, so it carries `key=value` state —
`spec`, `status` (running/paused/done), `heartbeat` (refreshed at
checkpoints and on resume), `owner`, `pr` — and the hook routes by
it: paused gets a light "resume only if asked" note, done prompts
deletion, and running with a heartbeat stopped over 7 days reads as
crashed/shelved/unconfirmed-merge, pointing at the recorded PR for
a merge check before anyone guesses.

The reminder is one line appended to the message the model sees:

> [easy-helix] An approved plan is in progress (.easy-helix/active).
> If this message introduces a new requirement, overturns an earlier
> decision, or goes beyond the approved scope, stop and re-run Gate 1
> confirmation + Gate 2 mini-plan before acting. Inside the approved
> scope, decide yourself.

Judging whether a message really is a scope change still belongs to
the model; the hook guarantees the rule is present and fresh, nothing
more.

### OpenCode

Copy `hooks/opencode-trigger.js` to `~/.config/opencode/plugins/`
(global) or `.opencode/plugins/` (project). It uses the stable
`chat.message` hook: marker present → append the reminder as a text
part; absent → untouched. Restart OpenCode to load it.

### Copilot CLI

`scripts/trigger_reminder.py` is written for the
`userPromptTransformed` hook, whose command hooks may return
`modifiedTransformedPrompt` to rewrite the prompt text the model
sees. (The `userPromptSubmitted` hook's output is discarded for
command hooks, so it cannot inject.) Create
`~/.copilot/hooks/easy-helix-trigger.json`:

```json
{
  "version": 1,
  "hooks": {
    "userPromptTransformed": [
      {
        "type": "command",
        "powershell": "python \"<path-to>/trigger_reminder.py\"",
        "bash": "python \"<path-to>/trigger_reminder.py\"",
        "timeoutSec": 10
      }
    ]
  }
}
```

The script reads the hook JSON from stdin, prints one JSON object,
and always exits 0. Test it before wiring:

```bash
mkdir -p .easy-helix && echo specs/001-x > .easy-helix/active
echo '{"cwd": ".", "transformedPrompt": "also change the API"}' \
  | python scripts/trigger_reminder.py
rm .easy-helix/active
```

Not yet verified on a real Copilot CLI install — confirm the appended
line reaches the model on your version before relying on it; the
text rule remains the fallback.

## Permissions: allow most

easy-helix assumes the host allows most tool calls and asks only at
stop conditions (see
[autonomy-modes.md](autonomy-modes.md#permissions-allow-most-ask-where-it-matters)).
A host that prompts for almost everything turns the human into a
rubber stamp and makes a long Build unusable.

Copilot CLI:

- Start with `copilot --allow-all-tools` — every tool runs without
  a prompt; path and URL checks still apply. `--allow-all` /
  `--yolo` also drops those two; prefer the narrower flag.
- Already in a session: `/yolo` (or `/permissions allow-all`)
  turns it on without restarting; `/reset-allowed-tools` revokes.
- Keep the irreversible line with deny rules, which win over
  allow-all: e.g. `--deny-tool` for the shell commands that push,
  merge, delete or publish. Deny syntax follows the CLI reference
  (`shell(git push:*)` style filters).
- Grey zone: assisted permissions (`/permissions assisted`) lets a
  model review decide what needs the human, instead of asking
  about everything.

VS Code Copilot: pick **Allow all** in the chat permissions
picker (or `/yolo` in session); permanent form is
`"chat.tools.global.autoApprove": true` in user settings, with
`chat.tools.terminal.autoApprove` rules keeping destructive
commands prompting.

Business/Enterprise licences may have allow-all disabled by an
administrator; if the flag has no effect, that is why, and assisted
permissions are the fallback.

## Removing the hook

Delete the JSON entry (or the plugin). The script itself is inert
when nothing calls it, and the flow does not depend on it.
