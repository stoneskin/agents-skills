---
name: ponytail-debt
description: "List every `shortcut:` comment (and older `ponytail:` ones) as a debt ledger. One-shot report, changes nothing. Use for 'ponytail debt', 'what did ponytail defer', 'list the shortcuts', /ponytail-debt."
---

**Confirm before running:** before scanning, confirm with the user which repository or scope to scan and whether they want only the ledger reported or also written to a file, and proceed only after they confirm. If the user has explicitly asked for the debt ledger, that request is the confirmation.
Every deliberate ponytail shortcut is marked with a `shortcut:` comment naming
its ceiling and upgrade path (older code may say `ponytail:`). This collects them into one ledger so a deferral
can't quietly become permanent.

## Scan

Grep the repo for comment markers, skipping `.git` and everything the
`.gitignore` files ignore (dependencies, build output, caches, in any stack):

`git grep --no-index --exclude-standard -nE '(#|//|/[*]) ?(shortcut|ponytail):'`  (add other comment prefixes if your stack uses them)

If the user names their own marker word (`/ponytail-debt TODO`), grep for that word instead.

Each hit is one ledger row. The comment prefix keeps prose that merely mentions
the convention out of the ledger. Skip hits that are not a deferral, like a note
about a keyboard shortcut.

## Output

One row per marker, grouped by file:

`<file>:<line>, <what was simplified>. ceiling: <the limit named>. upgrade: <the trigger to revisit>.`

The convention is `shortcut: <ceiling>, <upgrade path>`, so pull the ceiling
and the trigger straight from the comment. Want an owner per row too? add
`git blame -L<line>,<line>`.

Flag the rot risk: any marker comment that names no upgrade path or
trigger gets a `no-trigger` tag, those are the ones that silently rot.

End with `<N> markers, <M> with no trigger.` Nothing found: `No shortcut debt. Clean ledger.`

## Boundaries

Reads and reports only, changes nothing. To keep it, ask the user first. By default write it outside the repository (the system temp folder); write `PONYTAIL-DEBT.md` into the repository only when the user says so, because a shared team repository should not get a new file unasked. One-shot.

## Attribution

Adapted from [DietrichGebert/ponytail](https://github.com/DietrichGebert/ponytail) `skills/ponytail-debt` (MIT). The scan, output format, and no-trigger rot flag are kept as upstream; changes are a single-line description, confirm-before-running instead of explicit-invocation only, and writing the ledger outside the repository by default, with `PONYTAIL-DEBT.md` created in the repository only when the user asks.
