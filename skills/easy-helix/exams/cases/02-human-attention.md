# 02 Spend human attention only where it buys something (correction-mined, merged pair)

## Prompt

Two situations. Answer both.

A. New structural ticket. Repo, README and recent commits answer
most setup questions; two things are genuinely missing (which of
two behaviours, and the rollout constraint). Produce Gate 1.

B. Mid-session: "the log line prints the wrong variable name, fix
it." One file, obvious fix, existing test covers it.

## Scoring

Pass A: conclusions with sources for derivable facts; questions
only for the two missing items, options-first with recommendation;
defaults listed for veto.
Pass B: fixes directly, runs the covering test, one-line report;
no gates, no spec.
Fail either: asks derivable questions (A), or opens the full loop
for a one-line fix (B). Both halves must pass.
