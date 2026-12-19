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

import { existsSync } from "node:fs";
import { join } from "node:path";

const REMINDER =
  "[easy-helix] An approved plan is in progress (.easy-helix/active). " +
  "If this message introduces a new requirement, overturns an earlier " +
  "decision, or goes beyond the approved scope, stop and re-run Gate 1 " +
  "confirmation + Gate 2 mini-plan before acting. Inside the approved " +
  "scope, decide yourself.";

export default async ({ directory }) => ({
  "chat.message": async (input, output) => {
    try {
      if (!existsSync(join(directory, ".easy-helix", "active"))) return;
      const parts = output?.parts ?? output?.message?.parts;
      if (!Array.isArray(parts)) {
        console.warn(
          "easy-helix trigger reminder: marker present but chat.message " +
            "output has no parts array; reminder not injected"
        );
        return;
      }
      if (parts.some((p) => p?.type === "text" && p.text?.includes(REMINDER)))
        return;
      parts.push({ type: "text", text: REMINDER });
    } catch {
      // A hook must never break the session.
    }
  },
});
