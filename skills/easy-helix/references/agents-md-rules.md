# Rule blocks for AGENTS.md (install-time template)

These blocks are **not** loaded per ticket. At install time, copy the
blocks you want into the target `AGENTS.md` (repo-level or user-level,
whichever your host reads), between the marker comments, so they can be
found and replaced on upgrade. Edit freely: they are a starting point,
not a contract. Rule names are handles — correct the agent by naming a
rule.

Two layers:

- **Dev rules** (below): general working rules for agent-assisted
  development. Usable as-is.
- **User rules** (further down): personal workflow rules, shipped as a
  template with placeholders. Fill in your own; the examples show the
  shape, not anyone's actual rules.

---

<!-- dev-rules -->
## Dev rules

### Verification: what "done" means

- `fresh-check-first`: Before touching remote, shared or irreversible
  state, do a fresh check. Base every change on the primary source
  (the original files, the installed package, the real manifest in the
  repo), not on memory or older docs.
- `run-dont-read`: Actually run what you changed. Reading the code is
  not verification.
- `done-means-verified`: Done means the acceptance criteria ran and
  passed, not that the code was changed.
- `evidence-with-claim`: When you say "verified", "done" or "checked",
  attach the evidence in the same message: test output, diff, link or
  screenshot. A claim without evidence is not a conclusion.
- `verify-independent`: Do not grade your own work: a same-session
  self-check is only a smoke check. Keep acceptance criteria
  (Given/When/Then) where the implementer cannot change them; they
  count only after they run and pass.

### Before acting: think, ask, recommend

- `think-before-code`: State your assumptions before starting. When
  unsure, stop and ask; do not silently run on an assumption.
- `ask-before-guess`: Ask instead of guessing. Ask before starting,
  not after finishing. Ask about what to do and how far to go; the
  user's approval is for irreversible actions.
- `suggest-then-confirm`: When there are several ways to do it,
  recommend one and let the user confirm, so a wrong recommendation
  is easy to spot (the confirmation is the check).
- `premise-first` (advisor mode): Examine the premise first. For any
  judgment, opinion or plan, review its premises; when a premise
  looks doubtful, say so before going on.
- `simplest-first`: Look for something that already exists first;
  borrow it, then add your own. Borrow only the parts whose premises
  hold; write from scratch only when every existing option rests on
  the wrong premise.
- `first-principles`: Decide from the basic constraints and the
  reasons behind them, then reason upward. Other people's approaches
  are data points, not the right answer.

### While editing: surgical, relevant only

- `surgical-edits`: Touch only the lines related to the task. No
  refactoring on the side; one change fixes one problem.

### Process and delivery

- `default-to-pr`: Unless the user says to edit directly for this
  task, use a branch and a draft PR for review. After creating the
  PR, self-review it before asking the user to review: read the final
  changed files in full (not only the diff), fix real problems with a
  follow-up commit on the same PR, and report what you found.
- `breakpoint-feedback`: For long background work, set checkpoints:
  stop and report after each piece instead of holding everything to
  the end.
- `token-circuit-breaker`: Stop the automatic loop at once and report
  to the user when any of these happens: the same search gets 2
  rounds in a row with no reliable primary source; the same delegated
  task is sent back 2 times in a row and the root cause is still not
  fixed; views from different roles conflict and you cannot settle it
  yourself. Report the raw blocker, the 2 approaches already tried
  and their results, and the 1–2 options the user needs to decide.
- `concise-not-sparse`: Reports may be short but must not drop needed
  information: what changed, why, and the data behind it.
- `four-part-delivery`: Non-code output defaults to four sections:
  core conclusion; evidence and scope (write "not found" for anything
  you could not find); next actions (owner and deliverable); risks
  and gaps (write "none" if there are none).
- `no-disclaimer-fluff`: No long preambles, emotional pleasantries or
  excuse sentences. If you did not find something, say "not found".
<!-- /dev-rules -->

---

<!-- user-rules -->
## User rules (template — replace the placeholders with your own)

### Session start: do this first

- `load-skills-first`: Your FIRST action in every session, before you
  answer or call any other tool, is to {{ACTIONS: e.g. load the
  session-start skills and read the open TODO items}}. Do this even
  when the first message is a concrete task. It is not optional and
  not a later step. {{ASK: e.g. If a session-start context block was
  already injected by a hook, do not re-read what it contains, but
  still load the skills.}} A missing skill or file is skipped, never
  created empty.

### Main workflow

- `easy-helix-big-changes`: Use easy-helix only for large, structural
  code changes: a new feature, a refactor across several files or
  modules, a change to a design or an interface. Everything else (a
  small fix, a typo, a one-file change, a config tweak, a question, a
  review, an investigation) is done directly, with no gates and no
  spec. If it is unclear whether a task is structural, ask once. For
  structural work run the flow: Gather → Gate 1 (confirm) → Spec →
  Plan → Gate 2 (approve) → Implement → Verify, and do not write code
  before Gate 2 approval. If a new requirement, a change to an
  earlier decision, or a new idea during that implementation is
  itself structural or outside the approved scope, re-enter the flow
  (Gate 1 → Gate 2) without waiting to be told; inside the approved
  scope the agent decides.

### Tools

- `code-graph-optional`: A code graph is optional and off unless the
  user asks. If one already exists in the repo, use it for Gather and
  Impact. Never run a tool's "install into the project" command: those
  write skills, plugins, config and git hooks into a shared repo.
  Never send code to an external service to build a graph. Keep graph
  output out of git (add it to `.git/info/exclude`). If the graph CLI
  is missing, tell the user and install it only after a yes, by the
  one route named here: {{INSTALL ROUTE}}.

### Verification

- `verify-after-write`: After writing a file, grep it to check the
  result (annotations, indentation, links) before reporting it done.

### Before acting

- `simple-and-fast`: Simple is best, fast is best. Do only what the
  task or the approved spec requires. Before adding a file, function,
  parameter, test group or doc, ask what breaks if it is skipped; if
  nothing breaks, skip it and mention it in one line instead. This
  applies to task lists, specs and plans too: write only what is
  needed. It never removes a verification, a gate or an approval.
- `advise-unasked`: Whenever a plan, direction change, or significant
  change comes up, ask yourself "any advice or suggestion on this
  plan/change?" and give ranked, short advice plus a recommended next
  step, without waiting to be asked. Only for plans, direction and
  significant changes: not for routine work, and not when told to
  just do it. Once is enough; stop if declined. Giving advice is not
  asking questions: questions still follow the easy-helix tiebreaker
  (ask only when the answer cannot be derived and a wrong guess is
  costly).
<!-- /user-rules -->

---

## Writing a repo AGENTS.md (guidance, not a rule block)

`AGENTS.md` is the repo's own map for agents, and its hand-written
lines are the most valuable thing in it (commands, gotchas, house
rules that cannot be read from the code). Touching it is an Option at
Gate 2, not part of every ticket.

- **Principle: code is the best documentation.** Do not restate what
  the code, the build files or the directory names already say. Write
  what the code cannot tell: why, constraints, how to run and verify,
  the environment and credentials it needs, house rules, gotchas, and
  pointers to where the non-obvious things are. If a fact is one grep
  away, give the grep or the file, or leave it out. The exception is
  a guard the code relies on (a redirect or input whitelist, an auth
  check, encoding): name it and where it is, even though the code has
  it.
- **Missing at the repo root (and selected at Gate 2):** write only
  what you verified, and say where each fact came from: `ran` (you
  ran it), `from <file>` (read in the repo, not run), or
  `(unverified)`. Purpose in one or two lines. Commands: build, test,
  single-test and run, each with its real result; if a tool needed to
  run them is missing on this machine, do not write that in the file —
  the file is shared and the fact is about one machine. Ask the user
  whether to install it, then run the commands; if they decline, tag
  the commands `from <file>, not run` and say so in the report.
  Layout only where a directory's purpose is not clear from its name.
  Key code paths: the entry point and the three to five biggest or
  most connected files, as pointers, not a retelling. Conventions
  that differ from the defaults, read from CONTRIBUTING, CI config
  and `git log`. Gotchas you hit, or found in comments and docs (say
  which). Never paste secret values, only key names. Keep it to about
  5 KB (roughly 40 to 90 lines). Suspected bugs do not belong in
  `AGENTS.md`: report them in the ticket or the verification report.
- **Already there:** never regenerate or overwrite it. Edit in place,
  surgically, only where this ticket's work proved it wrong or
  incomplete. Keep every existing line you cannot disprove, in the
  author's wording. A new entry goes at the top of the body, right
  after the title, starting with its date (`YYYY-MM-DD`); never append
  it at the bottom. If the file would then pass about 5 KB, list the
  oldest and longest sections in the report and let the user decide
  what to cut. Match the file's own style. Anything you could not
  verify, or that sits outside the approved task, goes into the
  verification report under "AGENTS.md suggestions" as the exact
  diff, applied only after the user says yes.
- **Nested `AGENTS.md` files:** change the one nearest to the files
  you touched; the nearest one also wins for rules.
- **Commit it on its own**, so it can be dropped without touching the
  ticket's work.
