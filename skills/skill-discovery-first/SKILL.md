---
name: skill-discovery-first
description: "Use when no installed skill fits a novel task, before building a new skill from scratch, and before publishing or syncing a skill to a public repository. Search the installed skill catalog first, then the wider ecosystem (npx skills find, skills.sh), adapt the closest match, and only author from scratch when nothing is adaptable. Triggers: no skill fits, find a skill for this, build a new skill, publish this skill, sync skills to a public repo."
---

# Skill Discovery First

## Purpose

When no installed skill fits a novel task, find and adapt an existing skill before building one from scratch. Reuse keeps upstream improvements; a from-scratch copy forks maintenance. The same audit discipline governs the other direction: before a skill is published or synced to a public repository, classify it from its source files, not from memory (Operating Rule 7).

## Workflow

1. Search the installed skill catalog first — whatever discovery mechanism the host agent provides — with two or three keyword angles. Read the best match's `SKILL.md` before concluding nothing fits.
2. If the catalog has nothing, search the wider ecosystem. The find-skills CLI works well: `npx -y skills find "<query>"` returns candidates with install counts and skills.sh links — try several query angles, since results vary sharply by keyword ("article summarization" was all sub-100 installs; "paper reading" surfaced the 10K+ ones). Also check skill leaderboards/rankings (skills.sh) — install counts are a battle-tested prior — then awesome-skill lists, the vendor's own repo, and community skill libraries. Collect two to four candidates. You can also query the skills.sh search API directly: `curl -s "https://skills.sh/api/search?q=<query>&limit=10"` returns each candidate's `id` (`<owner>/<repo>/<skillId>`), `source` (`<owner>/<repo>`), `name` and `installs`. Caution: `npx -y skills find "<query>"` can return an empty result when skills exist (verified 2026-11-29: `pdf` came back empty while the API returned the `pdf` skill with 239,827 installs) — an empty CLI result is not evidence that nothing exists; fall back to the API.
3. Apply the quality gates (Operating Rule 5) to the candidates and drop any that fail. Install or copy the closest surviving candidate into the host's skill directory, adapt it to the local environment (tool paths, local conventions, trigger wording), and use it.
4. Only when no candidate is adaptable, author a new skill from the host's skill template — and record which searches were run, so a later audit can see the discovery trail.
5. When adapting someone else's skill, keep attribution and license notes intact.

## Output Contract

- The task is done with an adapted skill, or a new skill exists whose file records the discovery searches it ran.
- No from-scratch skill is built while a usable skill was one search away.
- The user saw the chosen candidate's evidence fields (popularity, source, link) before it was adapted.
- An authored or adapted skill appears in discovery, verified as Operating Rule 6 describes, not merely as files on disk.
- A skill proposed for a public repository was audited from its source files as Operating Rule 7 describes, and its publishable, needs-rework, or adapted classification rests on that audit, not on memory of what the skill is about.

## Operating Rules

1. Catalog first, web second, scratch last. Do not skip to step 4 because writing feels faster.
2. Adapt, don't just install: rewrite paths, conventions, and trigger wording to match the local environment.
3. One task, one skill decision: if the adapted skill covers it, stop — do not also author a parallel from-scratch skill for the same job.
4. Keep personal facts, secrets, credentials, and task records out of adapted or authored skills; cite evidence by handle instead of copying conversations into files.
5. Quality gates before recommending or adapting: prefer skills with 1K+ installs; treat under 100 installs with caution; official sources (the vendor's own org) outrank unknown authors; a source repo under 100 stars needs its skepticism stated out loud. Presentation contract: every candidate shown to the user carries name, what it does, install count or popularity signal, source, and link — a recommendation without its evidence fields is incomplete.
6. Quote the `description` in the frontmatter, or keep it free of `: ` and ` #`. A plain YAML value containing either can make a strict parser reject the skill so it silently never loads, with no error shown to the user. After authoring or adapting, verify the skill actually appears in the host's discovery, because a file on disk is not proof it loaded.
7. Audit the source files before you call any skill publishable, original, or ready to sync to a public repository. Read each candidate's `SKILL.md` and any local metadata files first, because a skill remembered as original may be adapted, and a skill remembered as ready may not load at all. Check for standard `name` and `description` frontmatter, since without it an installed skill will not be discovered on demand. Search the text for personal names, personal rules and preferences, career or project bindings, internal tool names and machine paths, and upstream methods absorbed without attribution. Never publish local metadata that carries the user's words, message ids, or private rationale, and strip personal decision records from attribution comments while keeping the upstream credit and license. Classify each candidate from that audit as publishable as is, publishable after named rework, adapted with attribution, or not for publication, and show the per-skill findings before the user picks a first batch or a license.

## Alternatives for better results

- Pilot an adapted skill on one real task before adapting a second candidate for the same job, because a skill that reads well can still miss the local tools and conventions.
- Before a public release, install the published skill into a clean directory the way a stranger would and confirm it is discovered and loads, because the source audit cannot prove the packaged form works.
