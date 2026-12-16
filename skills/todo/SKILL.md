---
name: todo
description: Keep the two-layer TODO.md files (global ~/TODO.md and <repo>/TODO.md) as the single source of what is next. Use before starting any new piece of work, when the user says "todo", "what's next", "check the todo", or asks to record, tick off or report tasks, and when a workflow skill gathers context, approves a plan or ends an implement session.
---

# todo

Two plain Markdown files are the only state: **global** `~/TODO.md` (personal and cross-project) and **project** `<repo>/TODO.md` (this repo only). Not memory entries, not Jira tickets.

## Rules

- **One item lives in one place.** Inside one project, the project file. Across projects or personal, the global file. Never both, or the morning report disagrees with itself.
- **Read before you start.** Before starting any new piece of work, read both files, then act. Do not ask "what do you want to do today" when the files answer it. Reading is context, not a question for the user.
- **Never create an empty file.** A missing file is skipped. Create one only when there is an item to record.
- **State stays in the file.** Do not save todo items or their status into a memory store. When an item is done, tick it here; only a lasting conclusion (a decision, its reason, a lesson) may go to memory.
- **Not a ticket.** Do not put `TODO.md` in `specs/`, and do not create or comment on Jira tickets for it.
- **An existing file keeps its style.** Edit it in place and keep its other content and line endings; use the template only for a new file. A free-form file with no checkboxes is read directly, and items are added at its end.
- A project `TODO.md` change goes in the branch and PR of the work it tracks: never a PR of its own and never a direct push to main. Commit the work first, then tick its item in a following commit of the same PR; never tick an item before its work is committed. The global `~/TODO.md` is outside any repo: edit it in place, also after the work is done.

## Commands

Run `python "<skill-dir>/scripts/todo.py" <command>` from the repo root, where `<skill-dir>` is the folder this SKILL.md lives in (use `--repo-root <path>` otherwise).

| Command | What it does |
|---|---|
| `read` | Print the open items of the global and the project file, each under its source path. Skips missing files, creates nothing. |
| `add "<text>" [--source ticket\|manual\|<other>] [--section Today\|Backlog] [--global]` | Append an open item (default: project file, `Today`). Creates the file from the template if missing. Repeating the same text is a no-op. Put the ticket key in the text. |
| `done "<text fragment>" [--global]` | Tick the one open item that contains the fragment, date it, move it to `Done (last 7 days)`, and drop done items older than 7 days. Exit 2 and a list if several match (nothing changes); exit 1 if none. |

The template for a new file:

```markdown
# TODO

> Agent note: before starting any work, read this file (and the global ~/TODO.md); update it when you finish.

## Today

## Backlog

## Done (last 7 days)
```

## When to use which

- **Starting work:** `read`, then say in one line what you found (with source file); proceed with what the user asked, using the items as context.
- **The user mentions a new to-do:** `add` it in the right file. If it is unclear whether it is project or cross-project, ask once.
- **Finished something that is an item:** commit the work, then `done`. Not finished: leave it. New work found on the way: `add` it.
- **Reports ("what is open", end of day):** use `read`; do not edit the file unless asked. For "what got done today", compare with the `Done` section and the session's actual work, and add newly found items rather than deleting open ones.

## With a workflow skill

A spec-driven workflow skill can call this skill at three points, and at no others:

1. **Gather context:** run `read` as context. Show what it returned, with the source file. It adds no question.
2. **After a plan is approved** (not before): put the approved action items from the workflow's task list into the project file with `add` (ticket key in the text, `--source ticket`). Cross-project items go to the global file with `--global`.
3. **Implement:** when a task from the task list is finished, `done` it. Unfinished items stay. New items found on the way: `add`.

## Scheduled reports (optional, not created by this skill)

Morning and evening reports can be scheduled jobs (cron or the agent platform's scheduler) that read `~/TODO.md` only; a per-project report needs its own job that reads both files. Create them only when the user asks; show the schedule and the prompt first, because they run unattended.

## Language

Reply in the language the user writes in. Items are written in the language the user used for them.
