# Report: grouping, contradictions, templates

## Grouping

- Organize by theme, never by source or by agent. No "Agent 1 found X, Agent 2 found Y".
- Two agents finding the same fact on their own is corroboration, but only if their sources are independent (see SOURCES.md). Note it.
- If an agent found nothing useful for a theme, don't mention the agent; do list the angle and the queries in Research Gaps.

## When sources disagree

Resolve in this order:

1. **Tier.** Tier 1 beats Tier 3.
2. **Specificity.** A quantified claim with a method beats a vague one.
3. **Recency.** For current-state questions newer wins; for historical questions sources from the time win.
4. **Independence.** Support from sources that do not rely on each other beats several sources that trace back to one.

If it is still unresolved, give both positions with their tiers, label it **Contested**, and say what evidence would settle it. Always report the resolution and the disagreement; never drop the losing side silently.

## Templates

Findings cite ledger ids in square brackets. Every scope has Research Gaps.

### quick

```
## Executive Summary
2-3 sentences that answer the question and say: fully answered, partially answered, or not answerable with the evidence found.

## Key Findings
1. **<finding>** - Confidence: <label> [S1, S3]
   One sentence of support.

## Source Ledger
Opened sources only.
| ID | Source | Tier | Read | Date | Supports | Passage (verbatim, if quoted) |
|---|---|---|---|---|---|---|
| S1 | [Title](URL) | Tier 1 - why | full | 2026-03 | finding 1 | "..." |

## Unverified Leads
- Sources or claims you did not open or could not confirm, each marked "not opened". Leads, not findings. Write "none" if there are none.

## Research Gaps
- What could not be determined and why; failed angles and the queries tried.

## Methodology
- Angles: <list>. Agents started: <n>, or "none were independent: worked sequentially in one conversation".
```

### standard

The quick template, plus a Detailed Analysis section between Key Findings and Source Ledger:

```
## Detailed Analysis
### <theme 1>
Where sources agree and disagree, with tiers. Short quotes only if they were returned verbatim.
### <theme 2>
```

and in Research Gaps, suggested next sources to check.

### thorough

The standard template; its Methodology section gets the extra lines below, and a verification table is added before it:

```
## Source Verification Results
| Claim | Source | Verdict | Verbatim passage |
|---|---|---|---|
| <claim> | S4 | YES / PARTIALLY / NO / UNAVAILABLE | "..." |

## Methodology (extends the short one above)
- Agents started: <n> breadth, <n> depth, <n> verification (or "none were independent: worked sequentially in one conversation")
- Angles that returned NO_USEFUL_FINDINGS: <list or none>
- Leads followed from the breadth phase: <list>
```

Finish every report with the self-check line from SKILL.md.
