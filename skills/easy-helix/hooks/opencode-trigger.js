// easy-helix mid-work trigger reminder for OpenCode.
//
// While an approved easy-helix plan is being implemented, the skill
// leaves a marker file `.easy-helix/active` in the repo root. This
// plugin appends a one-line reminder to every user message while the
// marker exists, so the "re-enter Gate 1/Gate 2 on scope changes" rule
// does not depend on the model remembering it.
//
// Install: copy to ~/.config/opencode/plugins/ (global) or
// .opencode/plugins/ (project). See references/host-hooks.md.

import { existsSync, readFileSync } from "node:fs";
import { join } from "node:path";

const STALE_REMINDER =
  "[easy-helix] The .easy-helix/active marker is over 7 days old — " +
  "likely left behind by a crashed session or an unconfirmed merge. " +
  "Ask the user whether that loop is still running; if not, delete " +
  "the marker instead of treating the plan as in progress.";

const REMINDER =
  "[easy-helix] An approved plan is in progress (.easy-helix/active). " +
  "If this message introduces a new requirement, overturns an earlier " +
  "decision, or goes beyond the approved scope, stop and re-run Gate 1 " +
  "confirmation + Gate 2 mini-plan before acting. Inside the approved " +
  "scope, decide yourself.";

export default async ({ directory }) => ({
  "chat.message": async (input, output) => {
    try {
      const marker = join(directory, ".easy-helix", "active");
      if (!existsSync(marker)) return;
      let reminder = REMINDER;
      try {
        const stamp = Date.parse(readFileSync(marker, "utf8").split("\n")[1]);
        if (!Number.isNaN(stamp) && Date.now() - stamp > 7 * 864e5)
          reminder = STALE_REMINDER;
      } catch {}
      const parts = output?.parts ?? output?.message?.parts;
      if (!Array.isArray(parts)) {
        console.warn(
          "easy-helix trigger reminder: marker present but chat.message " +
            "output has no parts array; reminder not injected"
        );
        return;
      }
      if (parts.some((p) => p?.type === "text" && p.text?.includes(reminder)))
        return;
      parts.push({ type: "text", text: reminder });
    } catch {
      // A hook must never break the session.
    }
  },
});
