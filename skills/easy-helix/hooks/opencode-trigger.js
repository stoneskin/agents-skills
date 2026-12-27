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
  "[easy-helix] The .easy-helix/active marker says running but its " +
  "heartbeat stopped over 7 days ago — crashed session, shelved " +
  "work, or an unconfirmed merge. If it records a pr= number, check " +
  "that PR's state first (merged = finished, delete the marker); " +
  "otherwise ask the user whether the loop is still alive before " +
  "treating the plan as in progress.";
const PAUSED_REMINDER =
  "[easy-helix] A plan is paused (.easy-helix/active, status=paused). " +
  "Do not treat it as in progress; resume it only if the user asks, " +
  "and refresh status/heartbeat when you do.";
const DONE_REMINDER =
  "[easy-helix] The .easy-helix/active marker says status=done but " +
  "was never deleted. Delete it; no plan is in progress.";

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
        const lines = readFileSync(marker, "utf8").split("\n");
        const fields = {};
        for (const line of lines) {
          const i = line.indexOf("=");
          if (i > 0) fields[line.slice(0, i).trim()] = line.slice(i + 1).trim();
        }
        if (fields.status === "paused") reminder = PAUSED_REMINDER;
        else if (fields.status === "done") reminder = DONE_REMINDER;
        else {
          const stamp = Date.parse(fields.heartbeat ?? lines[1]);
          if (!Number.isNaN(stamp) && Date.now() - stamp > 7 * 864e5)
            reminder = STALE_REMINDER;
        }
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
