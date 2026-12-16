# agents-skills

[Chinese version](README_zh.md)

Agent Skills by Wei Sun — a shelf of on-demand skills for coding agents. Each skill is a folder with a `SKILL.md`; only its name and description sit in context, and the body loads when the description matches the task. Pick the ones you need, skip the rest.

## Install

```bash
npx skills add stoneskin/agents-skills
```

Pick skills, target agent, and scope (project or global) when prompted. Update later with `npx skills update`.

## Skills

| Skill | What it does | Origin |
|---|---|---|
| [skill-discovery-first](skills/skill-discovery-first/SKILL.md) | When no installed skill fits, search the catalog and the ecosystem and adapt before building from scratch; audit source files before publishing a skill to a public repo. | Original |
| [doc-probe](skills/doc-probe/SKILL.md) | Probe understanding or requirements in frontier rounds of questions, each with the agent's recommended answer — for learning acceptance and pre-work requirement clarification. | Adapted from mattpocock/skills (MIT) |
| [handoff](skills/handoff/SKILL.md) | Compact the current session into a handoff document a fresh agent can pick up: state with evidence, decisions, open questions, next step, skills to load next. | Adapted from mattpocock/skills (MIT) |
| [verification-before-completion](skills/verification-before-completion/SKILL.md) | No completion claims without fresh verification evidence: identify the proving command, run it, read the full output, then claim. | Adapted from obra/superpowers (MIT) |

`index.json` is the machine-readable registry (name, description, path, version) for tools that want to discover skills without scraping the README.

## License

MIT. Adapted skills keep their upstream attribution in each `SKILL.md`.
