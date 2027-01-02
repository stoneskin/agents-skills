#!/usr/bin/env python3
"""Build the easy-helix 2.0 detailed loop as an ANIMATED SVG (SMIL, no JS).

Spec: detailed view of the 2.0 loop (plan short, build long;
updated 2027-01-02), three-trip revision. Supplement to the 2.0
macro diagram (easy-helix-loop-v2.svg): same loop, step-by-step,
with the Memory / Tools and Skills / Guardrails / Human rail.
The dot tells one story in three trips, all on a single open path:

- Trip 1: Preflight (outside the loop box) -> Gather -> Gate 1 -> Spec
  -> Plan -> Gate 2 -> Implement -> Verify. First time at Verify the
  case FAILS and the dot returns to Plan on the right-side dashed
  loop: out of Verify's right edge, up the x=640 lane, into Plan's
  right edge (2026-12-04: a verify failure is a plan problem,
  not a re-gather — the plan is what Verify measures against).
  Then Plan -> Gate 2 -> Implement -> Verify -> (pass) -> Goal
  completion -> PR (code review, open PR, merge with human approval)
  -> Human Accept / Change request diamond (first visit).
  Change request: out of the diamond's LEFT vertex, straight left
  along y=2008 to x=24, up into Gather (2026-12-04: draw it
  straight, no down-and-left detour).
- Trip 2: Gather -> Gate 1 -> Spec -> Plan -> Gate 2 -> Implement ->
  Verify -> (pass) -> Goal completion -> PR -> diamond (second visit).
  Accepted: out of the diamond's BOTTOM vertex, down into the green
  Done circle. The dot fades out over 0.5 s, stays hidden 1.5 s, and
  the loop restarts fresh from Preflight — there is NO Done ->
  Preflight return line (2026-12-04: the dot disappears at
  Done and restarts at Preflight).

Two loops, two triggers: the inner loop (Verify -> Plan) fixes the
plan; the outer loop (Change request -> Gather) fixes the requirements.
Verify's exits are pass -> Goal completion and the right-side dashed
loop (verify fails -> Plan). A second dashed exit (verify fails ->
Implement) is drawn as a short direct line in the gap between the
boxes — SKILL.md §7 lets a failure go back to the plan OR the
implementation; the dot does not travel it in the three trips. The
change-request line runs straight left from the diamond's left vertex
at y=2008, then up the left lane x=24 into Gather; its label sits
above the horizontal stretch, "accepted" beside the diamond-to-Done
line. The review loop (PR -> Plan, human requests changes) runs up
the left side at x=78 into Plan's left edge — no bottom detour.

Tokens are the diagram-design set (paper #f5f5f5, ink #2d3142, accent
#bf4520, fine lines, no shadows) — NOT the PingPilot color set. Dot and
glows use the accent. Human boxes use teal #d9ede6 / #1c6b58 (same as
the interactive version). Done is green #2e7d32. Draft output goes to
~/workspace/your_files (NOT any repo): this is a draft only; it moves
into the easy-helix kit only when approves the placement.

SMIL rules (2026-11-27 smil-motion-check):
- animateMotion displacement stacks on the circle's own cx/cy, so the dot
  is cx=0 cy=0 and the absolute path does all positioning.
- begin="0s" on the dot so it never sits at (0,0) before starting.
- No <script>, no event handlers, no external refs: GitHub strips scripts
  from embedded SVGs but keeps SMIL <animate>/<animateMotion>.
- Verify the animation in a real browser (CDP-driven headless Chrome),
  never from a static render.

Layout: W=1160, H=2650 (v10: +118 for the skill legend below the
existing legend; v11: +26 for the open-memex legend line; v13: Tools
and Skills rail box beside Plan, in the Guardrails–Human decision gap;
H unchanged — the box and both arrows fit inside the existing canvas,
the dot path and cycle are untouched; the caption block keeps its v9
absolute y; v14: Gate 2 narrowed 80px with the Plan -> Implement
direct arrow straight down the freed space, Verify -> Implement a
short direct line, the review loop retargeted to Plan up the left
side, the HELIX LOOP label moved below the change-request line;
H unchanged, dot path and cycle untouched; v15: Implement tools
rail box beside Implement (200 tall, 5 lines), the Implement
update arrow straight from Implement's right edge into it, the old
Implement -> Tools and Skills rise deleted, verification-before-
completion in Verify (5th line) and doc-probe in Gather (4th line),
Doc check rule as Verify's 6th line (plain grey, not a skill);
H unchanged, dot path and cycle untouched).
8 steps, boxes 516 wide: the standard height is 148, except Gather
(174, one skill line), Plan (200, two skill lines) and Implement (174,
one skill line) — Verify is 516x174 for its 4th subline. Pitch is 188
between 148-tall boxes (40 gap), wider below a taller box. Steps 5-8
(Plan, Gate 2, Implement, Verify) are inside the loop box;
Preflight, Gather, Gate 1 and Spec are outside it. Right rail
(8 boxes): Memory at Gather, Human input at Gate 1, Guardrails at
Spec, Tools and Skills beside Plan (in the Guardrails–Human decision
gap), Human decision at Gate 2, Implement tools beside Implement
(in the Human decision–Goal completion gap), Goal completion beside
Verify, PR below Goal completion (code review, open PR, merge),
then a Human Accept / Change request diamond below PR, then the
green Done circle below the diamond.

Dot path: one OPEN animateMotion path through the WAYPOINTS below —
it ends at the Done circle, it does NOT loop back to Preflight.
9304 units at 257.78 units/s, ~36.09 s of travel + a 2 s pause
(dot fades out 0.5 s, hidden 1.5 s) = ~38.09 s per cycle. Every glow
window and rail-arrow flow is computed from that waypoint list —
cumulative distances, then the dot's in-box time windows from each
box's borders (0.07 s ramps) — never hand-typed keyTimes. The build
self-checks the computed windows against the author's hand-computed table
and aborts on a mismatch. Preflight's window starts at 0 (the dot
is already there when the cycle restarts). The diamond glows teal
(#1c6b58, peak 0.2); Done glows green, fading out with the dot.
The 8 rail arrows (Memory -> Gather [read], Human input -> Memory
[update], Human decision -> Memory [update], Human input <-> Gate 1
[confirm · input], Guardrails -> Spec [limits], Human decision <->
Gate 2 [approve · input], Tools and Skills -> Plan [read graph],
Implement -> Implement tools [update graph]) are dashed; their dashes
march toward the step (or toward Memory / the Tools boxes for the
three update arrows) only while the dot is inside the target box (2 visits
for Gather/Gate 1/Spec, 3 for Gate 2/Plan/Implement; -28 offset per
visit = 2 dash periods), and freeze outside those windows. The
confirm and approve arrows are double-headed: the human also returns
input — corrections and answers at Gate 1, approval plus the chosen
Options and changes at Gate 2 (2026-12-04). The double head
itself is static; only the dashes march, toward the step. The
"confirm · input" / "approve · input" labels are two stacked lines
above the arrow: the single line is ~109px at 13px and the gap is
only 80px wide, so one line would strike through both box borders.
Human rail boxes glow teal (#1c6b58 wash, peak 0.2); Memory and
Guardrails glow accent (#bf4520, peak 0.14, same as the step glows)
— teal stays human, orange stays agent. Memory glows on its Gather
windows (read), its Gate 1 windows (update from Human input) and
its Gate 2 windows (update from Human decision, 2026-12-04:
the memory lines come from the human boxes, not from Gate 2 — the
human approves the plan and picks the TODO tracking option, then
the agent writes the tasks into memory).
"""
import os
import sys

OUT_DIR = os.path.dirname(os.path.abspath(__file__))
SVG_PATH = os.path.join(OUT_DIR, "easy-helix-loop.svg")

W, H = 1160, 2650
OLD_H = 2506  # v9 canvas height: the caption block (strip + 3 legend
# lines) keeps its v9 absolute y, so only the new skill legend sits
# below it; the dot path and every box are untouched.
FONT = "Noto Sans, DejaVu Sans, sans-serif"

C = {
    "paper": "#f5f5f5",
    "ink": "#2d3142",
    "muted": "#5a5f73",
    "accent": "#bf4520",
    "human": "#d9ede6",  # light teal: human boxes + Accept/Change request diamond
    "human_line": "#1c6b58",  # teal: human box borders + confirm/approve arrows
    "white": "#ffffff",
    "badge_fill": "#2d3142",
    "done": "#2e7d32",  # green: Done circle + its glow
    "done_dark": "#1b5e20",
    "skill": "#2563eb",  # blue: skill/tool names (italic) — distinct from
    # accent #bf4520, teal #1c6b58, green #2e7d32 and muted #5a5f73.
    # On the SVG's own #f5f5f5 paper it reads ~5.2:1 (AA); it also
    # stays distinguishable on a dark background (~2.9:1).
}

S = []


def add(s):
    S.append(s)


def esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, size=24, fill=None, bold=False, anchor="start", italic=False):
    fill = fill or C["ink"]
    w = ' font-weight="bold"' if bold else ""
    i = ' font-style="italic"' if italic else ""
    add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}"'
        f' fill="{fill}"{w}{i} text-anchor="{anchor}">{esc(s)}</text>')


def rich_text(x, y, segs, size=18, fill=None, anchor="start", bold=False):
    """A <text> built from (string, is_skill) segments. A skill segment
    renders in skill blue + italic; every other segment renders in the
    line's normal fill. textContent is unchanged (the line reads the
    same as before), only the skill names look different — so the
    legend can say "blue italic = a skill / tool name" and the reader
    can spot them. Only the name itself is styled (jira, todo,
    requesting-code-review, graphify, open-memex); the words around it
    ("skill", "update", "(code)" ...) stay normal. TODO.md is a file,
    not something the agent calls, and is never styled."""
    fill = fill or C["muted"]
    w = ' font-weight="bold"' if bold else ""
    parts = []
    for s, is_skill in segs:
        if is_skill:
            parts.append(f'<tspan fill="{C["skill"]}" font-style="italic">{esc(s)}</tspan>')
        else:
            parts.append(esc(s))
    add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}"'
        f' fill="{fill}"{w} text-anchor="{anchor}">{"".join(parts)}</text>')


def box(x, y, w, h, fill=None, stroke=None, sw=2, rx=12):
    fill = fill or C["white"]
    stroke = stroke or C["ink"]
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"'
        f' fill="{fill}" stroke="{stroke}" stroke-width="{sw}" />')


def num_badge(cx, cy, n, r=17):
    add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{C["badge_fill"]}" />')
    text(cx, cy + 8, str(n), size=22, fill="#FFFFFF", bold=True, anchor="middle")


# ---------- dot path: waypoint list (the three trips, one open path ending at Done) ----------
SPEED = 257.78  # units per second
PAUSE = 2.0  # seconds: dot fades out 0.5 s at Done, hidden 1.5 s
# ---------- geometry ----------
# Left pipeline boxes: x=84 w=516. STEP_Y is computed from HEIGHTS
# (40 gap between boxes), so the steps below a taller box shift down;
# every y below (rail boxes, loop box, diamond, Done, dot path,
# arrows) follows from STEP_Y / CY. Right rail: x=680 w=428.
LX, LW, LH = 84, 516, 148
RX, RW = 680, 428
# v14 (2026-12-04): Gate 2 is narrowed by 80px (x=164..600,
# w=436) so the Plan -> Implement direct arrow runs straight down the
# freed space on its left. The dot travels at x=342, inside both the
# old and the new box, so the Gate 2 glow windows do not move.
GATE2_X, GATE2_W = 164, 436
HEIGHTS = [148, 174, 148, 148, 200, 148, 174, 174]
STEP_Y = [160]
for _h in HEIGHTS[:-1]:
    STEP_Y.append(STEP_Y[-1] + _h + 40)
CY = [y + h // 2 for y, h in zip(STEP_Y, HEIGHTS)]
CX = LX + LW // 2  # 342, pipeline centre
GC_Y = STEP_Y[7]  # Goal completion sits beside Verify, in the rail column
TOOLS_Y = 964  # Tools and Skills rail box: centred in the
# Guardrails–Human decision gap (898–1178), so its centre (1038)
# lines up with Plan's centre CY[4].
IMPL_TOOLS_Y = 1353  # Implement tools rail box (v15): 5 sublines at
# pitch 26 need 200px (last baseline y+188, 12px bottom margin), so
# the box is 200 tall, centred on Implement (CY[6]=1453) — 27px clear
# of Human decision above (ends 1326) and Goal completion below
# (starts 1580). It sits in the same height band as Implement.
IMPL_TOOLS_H = 200
# PR below Goal completion (40 gap); diamond below PR (37 gap),
# Done below the diamond (128 gap).
PR_Y = GC_Y + LH + 40  # 1768
PR_CY = PR_Y + LH // 2  # 1842
DIA_TOP = PR_Y + LH + 37  # 1953
DIA_CY = DIA_TOP + 55  # 2008
DIAMOND_PTS = f"894,{DIA_TOP} 1024,{DIA_CY} 894,{DIA_TOP + 110} 764,{DIA_CY}"
DONE_CX, DONE_CY, DONE_R = 894, DIA_CY + 55 + 128 + 55, 55  # 2246

WAYPOINTS = [
    # Trip 1: Preflight -> Gather -> Gate 1 -> Spec -> Plan -> Gate 2
    # -> Implement -> Verify (FAIL) -> right-side dashed loop back to
    # Plan -> Gate 2 -> Implement -> Verify (pass) -> Goal completion
    # -> PR -> diamond (1st visit) -> Change request line back to Gather.
    (CX, CY[0]), (CX, CY[1]), (CX, CY[2]), (CX, CY[3]), (CX, CY[4]),
    (CX, CY[5]), (CX, CY[6]), (CX, CY[7]),
    (600, CY[7]), (600, CY[7] - 53), (640, CY[7] - 53), (640, CY[4] + 14),
    (600, CY[4] + 14), (CX, CY[4] + 14), (CX, CY[4]),
    (CX, CY[5]), (CX, CY[6]), (CX, CY[7]),
    (894, CY[7]), (894, PR_CY), (894, DIA_CY), (764, DIA_CY), (24, DIA_CY),
    (24, CY[1]), (84, CY[1]),
    # Trip 2: Gather -> ... -> Verify -> pass -> Goal completion ->
    # PR -> diamond (2nd visit) -> Accepted -> Done. The path ENDS at
    # Done; there is no Done -> Preflight return line.
    (CX, CY[1]), (CX, CY[2]), (CX, CY[3]), (CX, CY[4]),
    (CX, CY[5]), (CX, CY[6]), (CX, CY[7]),
    (894, CY[7]), (894, PR_CY), (894, DIA_CY), (894, DIA_CY + 55), (894, DONE_CY),
]
CUM = [0.0]
for (ax, ay), (bx, by) in zip(WAYPOINTS, WAYPOINTS[1:]):
    CUM.append(CUM[-1] + abs(bx - ax) + abs(by - ay))
TOTAL = CUM[-1]
TRAVEL = TOTAL / SPEED  # dot travel time; the cycle adds the pause
T = TRAVEL + PAUSE  # full cycle: travel + 2 s pause
DUR = f"{T:.3f}s"
RAMP = 0.07  # glow ramp, seconds

# Hand-computed cumulative distances — the build aborts if the
# waypoint list does not reproduce them exactly.
EXPECTED_CUM = {
    1: 201, 2: 402, 3: 590, 4: 804, 5: 1018, 6: 1219, 7: 1433,
    8: 1691, 9: 1744, 10: 1784, 11: 2346, 12: 2386, 13: 2644,
    14: 2658, 15: 2872, 16: 3073, 17: 3287, 18: 3839, 19: 4014,
    20: 4180, 21: 4310, 22: 5050, 23: 6623, 24: 6683, 25: 6941,
    26: 7142, 27: 7330, 28: 7544, 29: 7758, 30: 7959, 31: 8173,
    32: 8725, 33: 8900, 34: 9066, 35: 9121, 36: 9304,
}
for _i, _want in EXPECTED_CUM.items():
    if abs(CUM[_i] - _want) > 1e-9:
        sys.exit(f"waypoint cumulative mismatch at index {_i}: "
                 f"got {CUM[_i]}, want {_want}")
assert TOTAL == 9304, TOTAL


def rect_runs(x0, y0, x1, y1):
    """Contiguous runs of the dot path inside an axis-aligned rect.

    All path segments are axis-aligned, so each segment's overlap with
    the rect is a single interval. Returns [(d_in, d_out), ...] in
    path-distance units, merged where consecutive segments touch
    (e.g. the dot turning a corner inside a box). A run that only
    touches a box edge has zero length and is dropped.
    """
    runs = []
    for i in range(len(WAYPOINTS) - 1):
        (ax, ay), (bx, by) = WAYPOINTS[i], WAYPOINTS[i + 1]
        d0, d1 = CUM[i], CUM[i + 1]
        if d1 == d0:
            continue
        if ay == by:  # horizontal segment
            if not (y0 <= ay <= y1):
                continue
            lo, hi = min(ax, bx), max(ax, bx)
            olo, ohi = max(lo, x0), min(hi, x1)
            if ohi <= olo:
                continue
            if bx > ax:
                a, b = d0 + (olo - ax), d0 + (ohi - ax)
            else:
                a, b = d0 + (ax - ohi), d0 + (ax - olo)
            runs.append((a, b))
        else:  # vertical segment
            if not (x0 <= ax <= x1):
                continue
            lo, hi = min(ay, by), max(ay, by)
            olo, ohi = max(lo, y0), min(hi, y1)
            if ohi <= olo:
                continue
            if by > ay:
                a, b = d0 + (olo - ay), d0 + (ohi - ay)
            else:
                a, b = d0 + (ay - ohi), d0 + (ay - olo)
            runs.append((a, b))
    merged = []
    for a, b in runs:
        if merged and a - merged[-1][1] < 1e-9:
            merged[-1] = (merged[-1][0], max(merged[-1][1], b))
        else:
            merged.append((a, b))
    return merged


def runs_seconds(x0, y0, x1, y1):
    return [(a / SPEED, b / SPEED) for a, b in rect_runs(x0, y0, x1, y1)]


def _kt(v):
    s = f"{v:.5f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"


def _val(v):
    return f"{v:g}"


def glow_anim(windows, peak):
    """(values, keyTimes) for a glow over in-box windows (seconds).

    windows: [(t_in, t_out), ...] sorted, non-overlapping, in cycle time.
    Each window ramps up over RAMP, holds peak while the dot is inside,
    ramps down over RAMP. A window starting at 0 (Preflight: the dot
    is already there when the cycle restarts) starts at peak at t=0
    instead of ramping up from 0.
    """
    pts = []
    for tin, tout in windows:
        if tin - RAMP > 0:
            pts.append(((tin - RAMP) / T, 0.0))
            pts.append((tin / T, peak))
        else:
            pts.append((0.0, peak))
        pts.append((tout / T, peak))
        pts.append((min((tout + RAMP) / T, 1.0), 0.0))
    if not pts or pts[0][0] > 0:
        pts.insert(0, (0.0, 0.0))
    if pts[-1][0] < 1.0:
        pts.append((1.0, 0.0))
    merged = []
    for t, v in pts:
        if merged and abs(t - merged[-1][0]) < 1e-9:
            merged[-1] = (t, v)
        else:
            merged.append((t, v))
    times = [p[0] for p in merged]
    assert all(b > a for a, b in zip(times, times[1:])), \
        f"glow keyTimes not increasing: {times}"
    assert all(0.0 <= t <= 1.0 for t in times), f"glow keyTimes out of range: {times}"
    return ";".join(_val(p[1]) for p in merged), ";".join(_kt(p[0]) for p in merged)


def glow_for(runs_s, peak):
    return glow_anim(runs_s, peak)


def done_glow_anim():
    """Done's green halo: peak while the dot is in Done, then fades out
    with the dot over the 0.5 s fade (TRAVEL -> TRAVEL+0.5), dark
    through the rest of the pause."""
    tin, tout = WIN["done"][0]
    fade_end = TRAVEL + 0.5
    kt = [0.0, (tin - RAMP) / T, tin / T, tout / T, fade_end / T, 1.0]
    vals = [0.0, 0.0, 0.28, 0.28, 0.0, 0.0]
    assert all(b > a for a, b in zip(kt, kt[1:])), f"done glow keyTimes: {kt}"
    return ";".join(_val(v) for v in vals), ";".join(_kt(k) for k in kt)


def flow_anim(windows):
    """(values, keyTimes) for a flowing rail arrow over its visit
    windows (2 or 3 per cycle).

    Offset 0 before the first visit, then -28 per visit (2 dash
    periods of the "8 6" dash, so the cycle restarts seamlessly:
    -84 total is 6 periods), frozen between visits.
    """
    vals = [0]
    kt = [0.0]
    off = 0
    for tin, tout in windows:
        vals.append(off)
        kt.append(tin / T)
        off -= 28
        vals.append(off)
        kt.append(tout / T)
    vals.append(off)
    kt.append(1.0)
    assert len(vals) == len(kt) == 2 + 2 * len(windows)
    return ";".join(str(v) for v in vals), ";".join(_kt(k) for k in kt)


# ---------- in-box windows (seconds), computed from the waypoint list ----------
WIN = {
    "preflight": runs_seconds(LX, STEP_Y[0], LX + LW, STEP_Y[0] + HEIGHTS[0]),
    "gather": runs_seconds(LX, STEP_Y[1], LX + LW, STEP_Y[1] + HEIGHTS[1]),
    "gate1": runs_seconds(LX, STEP_Y[2], LX + LW, STEP_Y[2] + HEIGHTS[2]),
    "spec": runs_seconds(LX, STEP_Y[3], LX + LW, STEP_Y[3] + HEIGHTS[3]),
    "plan": runs_seconds(LX, STEP_Y[4], LX + LW, STEP_Y[4] + HEIGHTS[4]),
    "gate2": runs_seconds(GATE2_X, STEP_Y[5], GATE2_X + GATE2_W, STEP_Y[5] + HEIGHTS[5]),
    "implement": runs_seconds(LX, STEP_Y[6], LX + LW, STEP_Y[6] + HEIGHTS[6]),
    "verify": runs_seconds(LX, STEP_Y[7], LX + LW, STEP_Y[7] + HEIGHTS[7]),
    "goal": runs_seconds(RX, GC_Y, RX + RW, GC_Y + LH),
    "pr": runs_seconds(RX, PR_Y, RX + RW, PR_Y + LH),
    # Diamond and Done are not rects, but the dot crosses them on their
    # centre lines, so their bounding boxes give the exact windows:
    # diamond in at the top vertex, out at the left (trip 2) / bottom
    # (trip 3) vertex; Done in at the top edge, stops at the centre
    # (the path ends there — the old "out at the left edge" is gone).
    "diamond": runs_seconds(764, DIA_TOP, 1024, DIA_TOP + 110),
    "done": runs_seconds(DONE_CX - DONE_R, DONE_CY - DONE_R,
                         DONE_CX + DONE_R, DONE_CY + DONE_R),
}

# Self-check against the author's hand-computed window table (seconds).
# Preflight starts at 0: raw runs [(0, 0.287)] — the dot is already
# there when the cycle restarts, so its glow starts at peak.
EXPECTED_WIN = {
    "preflight": [(0.0, 0.287)],
    "gather": [(0.442, 1.117), (25.925, 27.263)],
    "gate1": [(1.272, 1.847), (27.418, 27.992)],
    "spec": [(2.002, 2.576), (28.148, 28.722)],
    "plan": [(2.731, 3.507), (9.256, 10.699), (28.877, 29.653)],
    "gate2": [(3.662, 4.236), (10.854, 11.428), (29.808, 30.382)],
    "implement": [(4.391, 5.066), (11.584, 12.259), (30.537, 31.212)],
    "verify": [(5.222, 6.765), (12.414, 13.752), (31.367, 32.706)],
    "goal": [(14.062, 15.129), (33.016, 34.083)],
    "pr": [(15.284, 15.858), (34.238, 34.812)],
    "diamond": [(16.002, 16.720), (34.956, 35.382)],
    "done": [(35.879, 36.092)],
}
for _name, _want in EXPECTED_WIN.items():
    _got = WIN[_name]
    if len(_got) != len(_want) or any(
            abs(g - w) > 0.01 for (ga, gb), (wa, wb) in zip(_got, _want)
            for g, w in ((ga, wa), (gb, wb))):
        sys.exit(f"window mismatch for {_name}: computed "
                 f"{[(round(a, 3), round(b, 3)) for a, b in _got]}, "
                 f"want {_want}")

print(f"dot path: {TOTAL:.0f} units, travel {TRAVEL:.3f} s + pause {PAUSE} s,"
      f" cycle {T:.3f} s")
for _name in ("preflight", "gather", "gate1", "spec", "plan", "gate2",
              "implement", "verify", "goal", "pr", "diamond", "done"):
    print(f"  {_name}: "
          + ", ".join(f"[{a:.3f}-{b:.3f}]" for a, b in WIN[_name]))


def arrow(points, dashed=False, color=None, width=2.5, marker=None, dash="11 7",
          flow=None, double=False):
    color = color or (C["muted"] if dashed else C["ink"])
    d = " ".join(f"{x},{y}" for x, y in points)
    dash_attr = f' stroke-dasharray="{dash}"' if dashed else ""
    marker = marker or ("arr-d" if dashed else "arr")
    # double: a head on both ends (the human also returns input). The
    # markers use orient="auto-start-reverse", so the start head points
    # back toward the rail box.
    start = f' marker-start="url(#{marker})"' if double else ""
    el = (f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{width}"'
          f'{dash_attr} marker-end="url(#{marker})"{start}')
    if flow is None:
        add(el + " />")
    else:
        values, key_times = flow
        add(el + f'><animate attributeName="stroke-dashoffset" values="{values}"'
            f' keyTimes="{key_times}" dur="{DUR}" repeatCount="indefinite" /></polyline>')


def line_dashed(x1, y1, x2, y2, color, width=2.5, start_marker=None,
                end_marker="arr-d", dash="11 7", flow=None):
    s = (f' marker-start="url(#{start_marker})"' if start_marker else "")
    el = (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" fill="none" stroke="{color}"'
          f' stroke-width="{width}" stroke-dasharray="{dash}"'
          f' marker-end="url(#{end_marker})"{s}')
    if flow is None:
        add(el + " />")
    else:
        values, key_times = flow
        add(el + f'><animate attributeName="stroke-dashoffset" values="{values}"'
            f' keyTimes="{key_times}" dur="{DUR}" repeatCount="indefinite" /></line>')


def step_box(y, title, subs, sub_size=18, h=None, pitch=26, sub_y0=84, x=None, w=None):
    """One pipeline box: title + sublines (pitch 26 by default;
    tighter pitch + sub_y0 for a 4-line box like Spec). A subline may
    be a plain string or a list of (string, is_skill) segments; skill
    segments render blue + italic (see rich_text). x/w narrow the box
    (v14: Gate 2 is narrower so the Plan -> Implement direct arrow
    runs straight down the freed space on its left); text sits 32px
    inside the left edge."""
    bx = LX if x is None else x
    bw = LW if w is None else w
    tx = bx + 32
    box(bx, y, bw, h if h is not None else LH)
    text(tx, y + 52, title, size=28, bold=True)
    for i, s in enumerate(subs):
        yy = y + sub_y0 + i * pitch
        if isinstance(s, list):
            rich_text(tx, yy, s, size=sub_size)
        else:
            text(tx, yy, s, size=sub_size, fill=C["muted"])


def rail_box(y, title, subs, fill=None, stroke=None, h=None):
    """A right-rail box. h narrows the box height (v15: the Implement
    tools box is 200 tall for its 5 sublines); the sublines sit at
    y+84 + i*26, so a 5-line box needs 200 (last baseline y+188,
    12px bottom margin — the same margin the 3-line/148 box has)."""
    bh = LH if h is None else h
    box(RX, y, RW, bh, fill=fill, stroke=stroke)
    text(708, y + 52, title, size=28, bold=True)
    for i, s in enumerate(subs):
        yy = y + 84 + i * 26
        if isinstance(s, list):
            rich_text(708, yy, s, size=18)
        else:
            text(708, yy, s, size=18, fill=C["muted"])


# ---------- header ----------
add(f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<title>easy-helix 2.0 — detailed loop</title>
<desc>Three trips through one loop. Trip 1: Preflight -&gt; Gather -&gt;
Gate 1 -&gt; Spec -&gt; Plan -&gt; Gate 2 -&gt; Implement -&gt; Verify; first
time at Verify the case fails and returns to Plan on the right-side
loop. Then Plan -&gt; Gate 2 -&gt; Implement -&gt; Verify -&gt; pass -&gt;
Goal completion -&gt; PR -&gt; the Human Accept / Change request diamond
(first visit); Change request sends the case back to Gather. Trip 2:
Gather -&gt; ... -&gt; Verify -&gt; pass -&gt; Goal completion -&gt; PR -&gt;
diamond (second visit); Accepted ends the run in the green Done
circle; the dot
fades out, pauses 2 seconds, and the loop restarts fresh from
Preflight. Animated with SMIL (no JavaScript)
so the loop plays when embedded in a document. Accent dot: the case
moving through the loop.</desc>
<defs>
  <marker id="arr" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["ink"]}" />
  </marker>
  <marker id="arr-d" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["muted"]}" />
  </marker>
  <marker id="arr-a" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["accent"]}" />
  </marker>
  <marker id="arr-h" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="9" markerHeight="9" orient="auto-start-reverse">
    <path d="M 0 0 L 10 5 L 0 10 z" fill="{C["human_line"]}" />
  </marker>
</defs>
<rect x="0" y="0" width="{W}" height="{H}" fill="{C["paper"]}" />''')

text(48, 56, "easy-helix 2.0 — detailed loop", size=38, bold=True)
text(48, 96, "Detailed view of the 2.0 loop: plan short, build long — human at the two ends",
     size=24, fill=C["muted"])

# ---------- AGENT LOOP container (steps 5-8; Preflight, Gather, Gate 1
# and Spec are outside) ----------
# 918..1758: wraps Plan top (938) to Verify bottom (1754). The top
# edge sits in the 40px Spec–Plan gap (898–938), 20px below Spec and
# 20px above Plan; the badge (30 tall, straddling the edge) fits the
# gap with 5px clear each side. The label names the steps inside.
add(f'<rect x="60" y="918" width="608" height="840" rx="16" fill="none"'
    f' stroke="{C["accent"]}" stroke-width="2" stroke-dasharray="14 8" />')
add(f'<rect x="76" y="903" width="256" height="30" rx="6" fill="{C["badge_fill"]}" />')
text(204, 924, "DETAILED LOOP · STEPS 5–8", size=16, fill="#FFFFFF", bold=True, anchor="middle")

# ---------- pipeline boxes (outside the loop: 1-4; inside: 5-8) ----------
# Preflight is 148 tall: 4 sublines at the tighter pitch (v16, the author
# 2026-12-04) — the easy-helix skill itself (this flow, per the
# easy-helix-first rule) and open-memex (memory, per load-skills-first)
# are loaded here, on top of reading AGENTS.md and the graphify
# default. Same 16px/pitch 21/sub_y0 78 as Spec; box height unchanged.
step_box(STEP_Y[0], "Preflight",
         ["Read AGENTS.md",
          [("graphify", True), (": only if asked", False)],
          [("easy-helix", True), (" — this flow", False)],
          [("open-memex", True), (" — memory", False)]],
         sub_size=16, pitch=21, sub_y0=78)
# Gather is 174 tall: the skill line ("jira skill · todo skill") is a
# third subline, same 26 pitch as the other two, so the box keeps the
# 33px bottom margin the 2-line rail boxes already have.
# Gather is 174 tall: 4 sublines at the default pitch — the
# doc-probe skill (v15, 2026-12-04) is the 4th line. It is
# the "ask until clear" skill: used when requirements are ambiguous
# before acting, or when the user says "ask me first". It lives in
# Gather (the agent reads the ticket and prepares Gate 1's questions
# here), not in the Gate 1 human box (that box is the human's; an
# agent skill there would confuse the two sides).
step_box(STEP_Y[1], "Gather",
         ["Read ticket + repo (agent homework)",
          "change requests restart here",
          [("jira", True), (" / ", False), ("github-issues", True), (" tracker · ", False), ("todo", True), (" skill", False)],
          [("doc-probe", True), (" — ask until clear", False)]],
         h=HEIGHTS[1])
step_box(STEP_Y[2], "Gate 1",
         ["One confirm message · goal restated, sources cited",
          "options + recommendation where you decide",
          "autonomy mode + stop conditions set here",
          "defaults stand unless vetoed"],
         sub_size=16, pitch=21, sub_y0=78)
# Spec carries 4 sublines: the "(only if needed)" parenthetical does
# not fit on one line with "Confirmation Record" at any readable size,
# so the note gets its own line (tighter pitch, box height unchanged —
# the dot path and glow windows do not move).
step_box(STEP_Y[3], "Spec",
         ["specs/<NNN>-<short-name>/ · FR-NNN",
          "≤3 [NEEDS CLARIFICATION] · Assumptions",
          "Graceful Degradation Notes (only if needed)",
          "Confirmation Record"],
         sub_size=16, pitch=21, sub_y0=78)
# Plan is 200 tall: one skill line on top of the three existing ones.
# requesting-code-review runs when the plan touches auth / security /
# data / deployment. The graphify line is GONE in v16 (2026-12-04
# dedup): the Plan -> Tools and Skills "read graph" arrow + the rail
# box's graphify line already cover it, and the "Impact" line above
# already says what the graph is read for.
step_box(STEP_Y[4], "Plan + tasks.md",
         ["Decisions for your review ≤5 · Assumptions",
          "Impact with file:line · FR coverage table",
          "- [ ] T001 [P] [US1] <description> <exact file path>",
          [("requesting-code-review", True), (" (spec/plan, high-risk only)", False)]],
         sub_size=16, h=HEIGHTS[4])
# Gate 2 (v14, 2026-12-04): narrowed by 80px (x=164..600) so
# the Plan -> Implement direct arrow runs straight down the freed
# space on its left. The Options line (audit O1) no longer fits on
# one line at 16px in the narrower box (424.6px vs 388px available),
# so it wraps to two sublines — same words, same size — at the
# tighter pitch (like Spec's 4-line box; box height unchanged).
step_box(STEP_Y[5], "Gate 2 switch",
         ["Conservative: human reviews the plan",
          "Balanced: notify + minor fixes, keep going",
          "Aggressive: off — agent self-improves",
          "Options (not planned): what · why · cost"],
         sub_size=16, pitch=21, sub_y0=78, x=GATE2_X, w=GATE2_W)
# Implement is 174 tall: 4 sublines at the tighter pitch (the graph
# refresh line is GONE in v16 — 2026-12-04 dedup: the Implement
# -> Implement tools "update graph" arrow + the new box's graphify line
# already cover it, and it was the third copy of the same fact). The
# todo skill line stays: "write tasks" is not in the new box (its todo
# line only says "tick TODO.md done").
step_box(STEP_Y[6], "Implement",
         ["Branch from latest PR target · tasks in order",
          "discoveries → queue; keep going, no per-item asks",
          "status stream out; human may correct anytime",
          "Hard stops: push · PR · tracker writes · delete · main"],
         sub_size=16, pitch=21, sub_y0=78, h=HEIGHTS[6])
# Verify is 174 tall: 6 sublines — the verification-before-completion
# skill (v15, 2026-12-04) is the 5th line, and the Doc check
# rule (v15, 2026-12-04) is the 6th. Six lines only fit at
# 14px / pitch 18 / sub_y0 76 (baselines y+76..y+166, 5px clear of
# the divider above and of the box bottom below). The Doc check is a
# check INSIDE the easy-helix skill (PR #15), not a skill of its own —
# so "Doc check" stays plain grey, but the line names the skill: in
# v16 (2026-12-04) "easy-helix" is blue italic inside it
# ("Doc check (easy-helix): docs updated with code"). The box height
# and the dot path do not move.
step_box(STEP_Y[7], "Verify",
         ["verification-report.md · agent evidence self-check",
          "evidence, not claims · FR table · file:line",
          "fail → fix / re-plan · queue drains, loop continues",
          "human judges at acceptance, not every Verify",
          [("verification-before-completion", True),
           (" — evidence first", False)],
          [("Doc check (", False), ("easy-helix", True),
           ("): docs updated with code", False)]],
         sub_size=14, pitch=18, sub_y0=76, h=HEIGHTS[7])

# "Re-entry point" chip on the Gather box (top right)
add(f'<rect x="452" y="360" width="136" height="26" rx="6" fill="{C["accent"]}" />')
text(520, 378, "↺ Re-entry point", size=13, fill="#FFFFFF", bold=True, anchor="middle")
# 2.0 chips: discoveries queue on Implement, status stream on Verify
add(f'<rect x="408" y="{STEP_Y[6] + 14}" width="178" height="26" rx="6" fill="{C["accent"]}" />')
text(497, STEP_Y[6] + 32, "↺ discoveries queue", size=13, fill="#FFFFFF", bold=True, anchor="middle")
add(f'<rect x="428" y="{STEP_Y[7] + 14}" width="158" height="26" rx="6" fill="{C["human_line"]}" />')
text(507, STEP_Y[7] + 32, "status → human", size=13, fill="#FFFFFF", bold=True, anchor="middle")

# ---------- right rail (8 boxes) ----------
# Memory at Gather, Human input at Gate 1, Guardrails at Spec,
# Tools and Skills beside Plan, Human decision at Gate 2, Implement
# tools beside Implement, Goal completion beside Verify, PR below
# Goal completion.
rail_box(STEP_Y[1], "Memory",
         [[("open-memex", True), (" + TODO.md files", False)],
          "read at Gather · written at Retrospective",
          "decisions + lessons survive the session"])
rail_box(STEP_Y[2], "Human input",
         ["Sets the goal at Gate 1 (front end)",
          "answers only what cannot be derived",
          "veto or let defaults stand"], fill=C["human"], stroke=C["human_line"])
rail_box(STEP_Y[3], "Guardrails",
         ["Scope rule · direction is the contract",
          "stop conditions exit Build to the human",
          "irreversible acts always need approval"])
# Tools and Skills (v13, 2026-12-04): the tools / skills the
# agent loop calls, and the code graph they work with. The graph is
# the memory the diagram was missing — Plan reads it (graphify
# affected, Impact evidence) and Implement refreshes it (graphify
# update). Not "Harness": the whole diagram IS a harness, so that
# name would collide. Not "Code graph": that names only one of the
# three lines and says nothing about the tools / skills. Names are
# blue italic like everywhere else; the code graph line is a file
# path, grey like TODO.md, never styled.
rail_box(TOOLS_Y, "Tools and Skills",
         [[("graphify", True), (" · ", False), ("open-memex", True)],
          [("jira", True), (" · ", False), ("todo", True), (" · ", False),
           ("requesting-code-review", True)],
          "code graph: graphify-out/graph.json"])
# Implement tools (v15, 2026-12-04): the tools / skills
# Implement itself calls — a second tools box, beside Implement, so
# the update arrow runs straight from Implement's right edge instead
# of squeezing through the right-side lanes. Contents differ from
# the Tools and Skills rail box: only what Implement uses — graphify
# (update the graph), todo (tick tasks done), ponytail (keep it
# minimal — the lazy-senior-dev skill: smallest change that fully
# solves the task), test-driven-development (test first — its
# description is "before writing implementation code", which is
# exactly this step). Plus the code graph path the graphify update
# writes. Title is not "Tools and Skills" (that is the rail box's
# name). The test-driven-development line drops its "(skill)" tag:
# the full name + tag + descriptor is 46 chars and would overflow
# the 400px text width; the name is still blue italic, so per the
# legend it reads as a skill name.
rail_box(IMPL_TOOLS_Y, "Implement tools",
         [[("graphify", True), (" (tool) — update graph", False)],
          [("todo", True), (" (skill) — tick TODO.md done", False)],
          [("ponytail", True), (" (skill) — keep it minimal", False)],
          [("test-driven-development", True), (" — test first", False)],
          "code graph: graphify-out/graph.json"],
         h=IMPL_TOOLS_H)
rail_box(STEP_Y[5], "Human decision",
         ["Conservative: reviews plan at Gate 2",
          "Balanced: notified, may correct anytime",
          "Aggressive: acceptance at the far end"], fill=C["human"], stroke=C["human_line"])
# Goal completion is only "the work is done and verified" now: the
# PR (code review + open + merge) lives in the PR box below, the
# ticket closes at Done, and the "human Accept / Change request
# next" line went with it.
rail_box(GC_Y, "Goal completion",
         ["queue drained · verified with evidence",
          "ready for acceptance + PR"])
# PR: pre-PR code review first, then open the PR and merge it
# (human approval). The ticket is closed only at Done, not here.
rail_box(PR_Y, "PR",
         [[("requesting-code-review", True), (" (code)", False)],
          "open PR · merge (human approval)"])

# ---------- step glow overlays (SMIL; drawn under text, over box fill) ----------
# One glow per box the dot passes, each synced to the dot: ramps up as
# the dot enters (0.07 s ramp), holds peak while the dot is inside, and
# fades after it leaves — so at any moment the brightest box is the box
# the dot is in. Windows come from WIN above (computed from the dot
# path); Preflight's window starts at 0. The diamond and
# Done glows live with their shapes below (polygon / circle, not rect).
STEP_GLOWS = [
    # (id, x, y, w, h, fill, peak, windows)
    ("glow-preflight", LX, STEP_Y[0], LW, HEIGHTS[0], C["accent"], 0.14, WIN["preflight"]),
    ("glow-gather", LX, STEP_Y[1], LW, HEIGHTS[1], C["accent"], 0.14, WIN["gather"]),
    ("glow-gate1", LX, STEP_Y[2], LW, HEIGHTS[2], C["accent"], 0.14, WIN["gate1"]),
    ("glow-spec", LX, STEP_Y[3], LW, HEIGHTS[3], C["accent"], 0.14, WIN["spec"]),
    ("glow-plan", LX, STEP_Y[4], LW, HEIGHTS[4], C["accent"], 0.14, WIN["plan"]),
    ("glow-gate2", GATE2_X, STEP_Y[5], GATE2_W, HEIGHTS[5], C["accent"], 0.14, WIN["gate2"]),
    ("glow-implement", LX, STEP_Y[6], LW, HEIGHTS[6], C["accent"], 0.14, WIN["implement"]),
    ("glow-verify", LX, STEP_Y[7], LW, HEIGHTS[7], C["accent"], 0.14, WIN["verify"]),
    ("glow-goal", RX, GC_Y, RW, LH, C["accent"], 0.14, WIN["goal"]),
    ("glow-pr", RX, PR_Y, RW, LH, C["accent"], 0.14, WIN["pr"]),
]
for gid, x, y, w, h, fill, peak, windows in STEP_GLOWS:
    values, key_times = glow_for(windows, peak)
    add(f'<rect id="{gid}" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"'
        f' fill="{fill}" opacity="0">'
        f'<animate attributeName="opacity" values="{values}" keyTimes="{key_times}"'
        f' dur="{DUR}" repeatCount="indefinite" /></rect>')

# ---------- rail-box glow overlays (same windows as the target step) ----------
# Each rail box lights exactly when its step lights, so the box, the
# step and the flowing arrow are all live at the same moment. Human
# boxes wash teal #1c6b58 (peak 0.2 — the base fill is already light
# teal, so the wash needs the top of the range to read); Memory and
# Guardrails wash accent #bf4520 (peak 0.14, same as the step glows).
# Memory lights three ways per cycle: its Gather windows (read), its
# Gate 1 windows (update from Human input) and its Gate 2 windows
# (update from Human decision) — the writes the two human
# interactions trigger.
RAIL_GLOWS = [
    # (id, x, y, w, h, fill, peak, windows) — Memory: Gather (read) + Gate 1 (update) + Gate 2 (update)
    ("rail-memory", RX, STEP_Y[1], RW, LH, C["accent"], 0.14,
     sorted(WIN["gather"] + WIN["gate1"] + WIN["gate2"])),
    # Human input -> Gate 1
    ("rail-confirm", RX, STEP_Y[2], RW, LH, C["human_line"], 0.2, WIN["gate1"]),
    # Guardrails -> Spec
    ("rail-guardrails", RX, STEP_Y[3], RW, LH, C["accent"], 0.14, WIN["spec"]),
    # Tools and Skills -> Plan (read) only (v15: the Implement update
    # moved to the Implement tools box, so this box no longer lights
    # on Implement).
    ("rail-tools", RX, TOOLS_Y, RW, LH, C["accent"], 0.14, WIN["plan"]),
    # Implement tools -> Implement (update). The new box lights when
    # the dot is inside Implement (3 visits per cycle).
    ("rail-impl-tools", RX, IMPL_TOOLS_Y, RW, IMPL_TOOLS_H, C["accent"],
     0.14, WIN["implement"]),
    # Human decision -> Gate 2
    ("rail-approval", RX, STEP_Y[5], RW, LH, C["human_line"], 0.2, WIN["gate2"]),
]
for gid, x, y, w, h, fill, peak, windows in RAIL_GLOWS:
    values, key_times = glow_for(windows, peak)
    add(f'<rect id="{gid}" x="{x}" y="{y}" width="{w}" height="{h}" rx="12"'
        f' fill="{fill}" opacity="0">'
        f'<animate attributeName="opacity" values="{values}" keyTimes="{key_times}"'
        f' dur="{DUR}" repeatCount="indefinite" /></rect>')

# ---------- flowing rail arrows (SMIL stroke-dashoffset) ----------
# The 6 rail arrows are dashed at all times; their dashes march toward
# the step (or toward Memory for the two update arrows) only while the
# dot is inside the target box (2 visits for Gather/Gate 1/Spec, 3 for
# Gate 2), and freeze outside those windows.
# Dash "8 6" (period 14); each visit displaces the offset by -28 = 2
# periods, so the cycle restarts seamlessly (-84 total = 6 periods).
# The two update arrows march toward Memory while the dot is inside
# their human step — Gate 1 for the confirm arrow, Gate 2 for the
# approval arrow (same windows as the confirm / approve arrows).
FLOW_READ = flow_anim(WIN["gather"])
FLOW_CONFIRM = flow_anim(WIN["gate1"])
FLOW_LIMITS = flow_anim(WIN["spec"])
FLOW_APPROVE = flow_anim(WIN["gate2"])
FLOW_MEM_CONFIRM = flow_anim(WIN["gate1"])
FLOW_MEM_APPROVE = flow_anim(WIN["gate2"])
FLOW_TOOLS_READ = flow_anim(WIN["plan"])
FLOW_TOOLS_UPDATE = flow_anim(WIN["implement"])


# ---------- arrows ----------
# Inter-step dashed arrows (1->2 ... 7->8) at the pipeline centre,
# one per gap between boxes.
for _i in range(7):
    arrow([(CX, STEP_Y[_i] + HEIGHTS[_i]), (CX, STEP_Y[_i + 1])], dashed=True)
# Plan -> Gate 2 is conditional (2026-12-04): Gate 2 is only
# consulted when there is something to ask a human; otherwise the
# flow goes straight from Plan to Implement on the direct solid arrow
# below. The inter-step arrow above is already dashed (all inter-step
# arrows are); the label is what marks it conditional.
text(352, 1162, "mode switch", size=13, fill=C["muted"], anchor="start")
# (g) Plan -> Implement, direct (2026-12-04, v14: straight
# line now, no left-lane detour): the main path when Gate 2 has
# nothing to ask — solid ink, straight down from Plan's bottom edge
# (124,1138) through the space freed by narrowing Gate 2 (x=84..164)
# into Implement's top edge (124,1366). The arrow runs 40px left of
# the Gate 2 box edge (x=164) and 51px right of the number badges
# (x=39–73), so it reads as its own line. Left-lane spacing (the author's
# v14 follow-up — the left lines must not crowd): change-request x=24
# vs review-loop x=78 is 54px, review-loop x=78 vs this arrow x=124
# is 46px. No crossing: the arrow stays inside the loop box and
# touches no other line.
arrow([(124, 1138), (124, 1366)],
      dashed=False, color=C["ink"], width=2.5)
# The decision diamond: Human Accept / or Change request. Drawn before
# its arrows so the arrowheads land on top of the diamond edge.
add(f'<polygon points="{DIAMOND_PTS}" fill="{C["human"]}"'
    f' stroke="{C["ink"]}" stroke-width="2" />')
text(894, DIA_CY - 6, "Human Accept", size=20, bold=True, anchor="middle")
# "or Change request" only fits the diamond at 16px (147px vs ~165px
# of diamond width at this height); the "Human Accept" line stays 20px.
# The second line sits at DIA_CY+16, not +20: at 16px the font-descent
# box hangs ~5px below the baseline, and at +20 its bottom corners
# would poke ~3px outside the diamond's lower edges (the ink itself
# fits, but the line box must fit too).
text(894, DIA_CY + 16, "or Change request", size=16, bold=True, anchor="middle")
# Diamond glow: teal wash, peak 0.2, on both visits (left vertex out on
# trip 2, bottom vertex out on trip 3). Same polygon, drawn over the
# diamond + its text like the box glows.
_dvals, _dkt = glow_for(WIN["diamond"], 0.2)
add(f'<polygon id="glow-diamond" points="{DIAMOND_PTS}" fill="{C["human_line"]}"'
    f' opacity="0"><animate attributeName="opacity" values="{_dvals}"'
    f' keyTimes="{_dkt}" dur="{DUR}" repeatCount="indefinite" /></polygon>')
# Goal completion -> PR -> diamond (solid ink, down the rail column:
# Goal bottom into the PR top edge, PR bottom into the diamond's
# top vertex).
arrow([(894, GC_Y + LH), (894, PR_Y - 3)], dashed=False, color=C["ink"], width=2.5)
arrow([(894, PR_Y + LH), (894, DIA_TOP - 3)], dashed=False, color=C["ink"], width=2.5)
# (c) Accepted, trip 3: diamond bottom vertex -> down into the Done
# circle. Solid ink, like the old Accept arrow. The change-request
# line runs at y=2008, above this line's start (y=2063), so the two
# never cross. Label sits right of the line, above the Done circle.
arrow([(894, DIA_CY + 55), (894, DONE_CY - DONE_R - 3)], dashed=False, color=C["ink"], width=2.5)
text(910, DONE_CY - 68, "accepted", size=13, fill=C["ink"], anchor="start")
# The green Done circle: the run ends here on trip 3.
add(f'<circle cx="{DONE_CX}" cy="{DONE_CY}" r="{DONE_R}" fill="{C["done"]}"'
    f' stroke="{C["done_dark"]}" stroke-width="2" />')
text(DONE_CX, DONE_CY + 9, "Done", size=24, fill="#FFFFFF", bold=True, anchor="middle")
# The ticket closes here, at Done — not at PR merge. Second line
# inside the circle: the strip below the circle (y=2354) leaves no
# room underneath it.
text(DONE_CX, DONE_CY + 32, "ticket closed", size=12, fill="#FFFFFF", anchor="middle")
# Done glow: green halo around the circle while the dot is inside it,
# fading out with the dot over the 0.5 s fade, dark through the pause.
_dnvals, _dnkt = done_glow_anim()
add(f'<circle id="glow-done" cx="{DONE_CX}" cy="{DONE_CY}" r="{DONE_R + 15}"'
    f' fill="{C["done"]}" opacity="0">'
    f'<animate attributeName="opacity" values="{_dnvals}" keyTimes="{_dnkt}"'
    f' dur="{DUR}" repeatCount="indefinite" /></circle>')
# (b) Change request, trip 2: diamond LEFT vertex -> straight left
# along y=2008 (the diamond's centre height) to x=24 -> up the left
# lane -> Gather. Accent, most prominent. The horizontal runs at
# y=2008, clear of the Accepted line (x=894, y>=2063) and of every
# box. The label is horizontal above the line, centred on the
# stretch (x=394): the phrase is 175px at 13px.
arrow([(764, DIA_CY), (24, DIA_CY), (24, CY[1]), (84, CY[1])],
      dashed=True, color=C["accent"], width=3.5, marker="arr-a", dash="12 8")
text(394, DIA_CY - 14, "change request from human", size=13, fill=C["accent"],
     anchor="middle")
# Outer-loop name, on the return lane itself: the change-request line
# is the helix flow looping — after the PR, further changes or a new
# task walk the whole helix again from Gather. v14 (2026-12-04:
# the left lines were too crowded): the label no longer sits rotated
# beside the left vertical channel — at x=17 it was only ~3px from
# the change-request line (x=24), and no lane on that side has room
# for 40px. It is horizontal now, below the change-request horizontal
# stretch at its left end (x=30..~115, y=2032), 14px under the line,
# clear of the diamond (x>=764) and of the "accepted" line (x=894).
# Not "SDLC LOOP": SDLC is generic, this loop is the helix.
text(30, 2032, "HELIX LOOP", size=14, fill=C["accent"], bold=True, anchor="start")
# Outer-loop strip label below the return lanes (below the Done circle,
# so it overlaps nothing). Pinned to OLD_H: the caption block keeps its
# v9 absolute y.
text(580, OLD_H - 152,
     "↺ Trip 1 verify fails → Plan · Trip 2 change request → Gather · Trip 3 PR → accepted → Done",
     size=18, fill=C["accent"], bold=True, anchor="middle")
# (e) Verify fails -> Plan (right-side dashed loop — the dot's
# first-trip return when the first Verify fails).
# Verify right edge -> up the gap lane -> into Plan's right edge.
arrow([(600, CY[7] - 53), (640, CY[7] - 53), (640, CY[4] + 14), (600, CY[4] + 14)],
      dashed=True, color=C["muted"], width=2.5, marker="arr-d")
_vf_y = (CY[4] + 14 + CY[7] - 53) // 2
add('<text transform="rotate(-90 628 ' + str(_vf_y) + ')" x="628" y="' + str(_vf_y) +
    '" font-family="' + FONT + '" font-size="14" fill="' + C["muted"] +
    '" text-anchor="middle">verify fails → Plan</text>')

# (e2) Verify fails -> Implement (v14, 2026-12-04: short
# direct line, no outside detour): a possible exit — SKILL.md §7 lets
# a failure go back to the plan OR the implementation. The dot does
# not travel it in the three trips; it is a displayed exit, like the
# Plan loop. Short vertical in the 40px gap between the boxes, at
# x=362 — 20px right of the main Implement -> Verify down arrow
# (x=342), opposite direction (up, into Implement's bottom edge), so
# the two read as two arrows, not one line. The label is horizontal
# in the gap, right of the line (x=375..~543, y=1570): a rotated
# label would need ~170px of vertical room the 40px gap does not
# have. Clear of the Verify -> Plan lane (x=640) and the Tools update
# rise (x=610).
arrow([(362, 1580), (362, 1540)],
      dashed=True, color=C["muted"], width=2.5, marker="arr-d")
text(375, 1570, "verify fails → Implement", size=13, fill=C["muted"], anchor="start")
# (e3) Review loop: PR -> Plan (v14, 2026-12-04: retargeted
# from Implement — since Gate 2 can be skipped, a human-requested
# change goes back to Plan and re-plans, then flows straight to
# Implement on the direct arrow). A displayed exit, like the two
# Verify loops — the dot does not travel it in the three trips.
# Route: out of the PR box's left edge at (680,1842), left to x=78,
# up to y=1038, into Plan's left edge. No bottom run (the old y=2320
# detour is gone), no big circle. The x=78 rise stands 6 px left of
# the step boxes and 5 px right of the number badges. ONE crossing
# is geometrically unavoidable: the rise crosses the loop-box bottom
# edge (y=1758) at (78,1758) — Plan is inside the box, PR is outside,
# so any route back must cross its border once. It does NOT cross
# the change-request horizontal (y=2008): the rise stops at y=1842.
# The label is horizontal above the y=1842 run, centred on the
# stretch (x=380): the phrase is ~200px at 13px, clear of the loop
# box (bottom 1758) and the diamond (top 1953).
arrow([(680, PR_CY), (78, PR_CY), (78, CY[4]), (84, CY[4])],
      dashed=True, color=C["muted"], width=2.5, marker="arr-d")
text(380, PR_CY - 14, "human requests changes → Plan", size=13,
     fill=C["muted"], anchor="middle")
# (f) Pass: Verify -> Goal completion (solid ink, short horizontal
# arrow: Goal completion sits beside Verify now). No 'accepted' here:
# the human decision lives at the Accept / Change request diamond.
arrow([(600, CY[7]), (680, CY[7])],
      dashed=False, color=C["ink"], width=2.5)
text(640, CY[7] - 16, "pass", size=13, fill=C["ink"], anchor="middle")
# Human input -> Memory (update): the write the human interaction
# at Gate 1 triggers — the human's corrections and answers are
# recorded. Direct vertical in the gap between Memory (bottom 496)
# and Human input (top 562): out of Human input's top edge, up
# into Memory's bottom edge. Dashes march toward Memory only while
# the dot is inside Gate 1 (2 visits per cycle). The label sits
# right of the arrow, in the gap.
arrow([(894, STEP_Y[2]), (894, STEP_Y[1] + LH)],
      dashed=True, dash="8 6", color=C["muted"], width=2.5, marker="arr-d",
      flow=FLOW_MEM_CONFIRM)
text(910, (STEP_Y[1] + LH + STEP_Y[2]) // 2 + 5, "update", size=13,
     fill=C["muted"], anchor="start")
# Human decision -> Memory (update): the write the human interaction
# at Gate 2 triggers — the approved plan and the chosen TODO tracking
# option are recorded. Around the right margin: out of Human
# approval's right edge, up the x=1130 lane, into Memory's right
# edge at y=435 (the read arrow's height). Dashes march toward
# Memory only while the dot is inside Gate 2 (3 visits per cycle).
# The label is rotated beside the lane, midway down its run.
arrow([(RX + RW, CY[5]), (1130, CY[5]), (1130, CY[1]), (RX + RW, CY[1])],
      dashed=True, dash="8 6", color=C["muted"], width=2.5, marker="arr-d",
      flow=FLOW_MEM_APPROVE)
_mem_appr_y = (CY[1] + CY[5]) // 2
add('<text transform="rotate(-90 1146 ' + str(_mem_appr_y) + ')" x="1146" y="' + str(_mem_appr_y) +
    '" font-family="' + FONT + '" font-size="13" fill="' + C["muted"] +
    '" text-anchor="middle">update</text>')
# Gate 1 confirm: human box -> Gate 1 (dashed teal, pointing left;
# dashes march toward Gate 1 only while the dot is inside it).
# Double-headed: the human also returns input (corrections, answers).
# The label is two stacked lines above the arrow — the single line
# "confirm · input" is ~109px at 13px and the gap is only 80px wide,
# so one line would strike through both box borders.
arrow([(680, CY[2]), (600, CY[2])], dashed=True, dash="8 6",
      color=C["human_line"], width=2.5, marker="arr-h", flow=FLOW_CONFIRM,
      double=True)
text(640, CY[2] - 32, "input", size=13, fill=C["human_line"], anchor="middle")
text(640, CY[2] - 16, "confirm", size=13, fill=C["human_line"], anchor="middle")
# Gate 2 approval: human box -> Gate 2 (dashed teal, pointing left;
# dashes march toward Gate 2 only while the dot is inside it).
# Double-headed, same two-line label as confirm. The arrow crosses the
# dashed agent-gap lane at x=640; the label gets a paper backing rect
# so the lane does not strike through it — one taller rect covers
# both label lines.
arrow([(680, CY[5]), (600, CY[5])], dashed=True, dash="8 6",
      color=C["human_line"], width=2.5, marker="arr-h", flow=FLOW_APPROVE,
      double=True)
add(f'<rect x="614" y="{CY[5] - 47}" width="52" height="36" fill="{C["paper"]}" />')
text(640, CY[5] - 32, "input", size=13, fill=C["human_line"], anchor="middle")
text(640, CY[5] - 16, "mode", size=13, fill=C["human_line"], anchor="middle")
# Memory is read at Gather (dashed, pointing left into Gather; dashes
# march toward Gather only while the dot is inside it)
line_dashed(680, CY[1], 600, CY[1], C["muted"], end_marker="arr-d",
            dash="8 6", flow=FLOW_READ)
text(640, CY[1] - 16, "read", size=13, fill=C["muted"], anchor="middle")
# Guardrails limit Spec (dashed, pointing left into Spec; dashes march
# toward Spec only while the dot is inside it)
line_dashed(680, CY[3], 600, CY[3], C["muted"], end_marker="arr-d",
            dash="8 6", flow=FLOW_LIMITS)
text(640, CY[3] - 16, "limits", size=13, fill=C["muted"], anchor="middle")
# Tools and Skills -> Plan (read graph): the graph is read when the
# plan is drafted (graphify affected, Impact evidence). Information
# flows from the box to the step, like Memory -> Gather — so the arrow
# points left into Plan, dashes march toward Plan while the dot is
# inside it (3 visits). One line fits the 80px gap ("read graph" is
# ~72px at 13px, 4px clear each side); "read graph · Impact" would
# strike through both box borders.
line_dashed(680, CY[4], 600, CY[4], C["muted"], end_marker="arr-d",
            dash="8 6", flow=FLOW_TOOLS_READ)
text(640, CY[4] - 16, "read graph", size=13, fill=C["muted"], anchor="middle")
# Implement -> Implement tools (update graph, v15, the author
# 2026-12-04): Implement refreshes the graph (graphify update) and
# the update flows into the new box. Route: straight from
# Implement's right edge (600,1453) horizontally into the new box's
# left edge (680,1453) — a short 80px line, no detour through the
# right-side lanes (that is why the box exists). Dashes march toward
# the box while the dot is inside Implement (3 visits, same
# FLOW_TOOLS_UPDATE as before — the window is unchanged, only the
# target box moved). The old Implement -> Tools and Skills arrow (up
# the x=610 rise to y=1048) is deleted; the Tools and Skills box
# keeps only its Plan read arrow. ONE crossing is geometrically
# unavoidable: the arrow crosses the Verify -> Plan vertical lane
# (x=640) at (640,1453) — any horizontal from Implement to the rail
# must cross it (the lane spans y=1052..1614, Implement spans
# y=1366..1540). The two lines are perpendicular with different dash
# patterns ("8 6" vs "11 7"), so it reads as a pass-through. The
# label is horizontal above the line, centred at x=640: "update
# graph" is ~77px at 12px, 4px clear each side of the 80px gap
# (at 13px it measured 83px and touched both box borders by 1.6px).
# It sits 23px below the rotated "verify fails -> Plan" label (which
# ends at y=1401), so the two never touch.
arrow([(600, CY[6]), (680, CY[6])],
      dashed=True, color=C["muted"], width=2.5, marker="arr-d", dash="8 6",
      flow=FLOW_TOOLS_UPDATE)
text(640, CY[6] - 16, "update graph", size=12, fill=C["muted"], anchor="middle")

# ---------- number badges (drawn after arrows: badge covers the line) ----------
for n, cy in enumerate(CY, start=1):
    num_badge(56, cy, n)

# ---------- the moving dot (SMIL; cx=0 cy=0, absolute path does positioning) ----------
# One OPEN path, 9304 units at 257.78 u/s = ~36.09 s of travel:
# Preflight -> Gather -> Gate 1 -> Spec -> Plan -> Gate 2 -> Implement
# -> Verify (FAIL) -> right-side loop -> Plan -> Gate 2 -> Implement
# -> Verify (pass) -> Goal completion -> PR -> diamond -> (trip 1)
# Change request -> Gather -> ... -> Verify -> Goal completion -> PR
# -> diamond -> (trip 2) Accepted -> Done.
# The motion spans the full cycle (dur = travel + 2 s pause) but
# keyPoints="0;1;1" with keyTimes="0;TRAVEL/T;1" makes the dot cover
# the whole path during the travel phase and then hold at Done during
# the pause — same 257.78 u/s as before. At Done the dot fades out
# over 0.5 s (opacity 1 -> 0), stays hidden 1.5 s, and the cycle
# restarts with the dot visible again at Preflight — the fade hides
# the jump back to the path start.
_dot_path = "M " + " L ".join(f"{x} {y}" for x, y in WAYPOINTS)
_dot_kp_kt = _kt(TRAVEL / T)
_dot_op_kt = ";".join(_kt(k) for k in [0.0, TRAVEL / T, (TRAVEL + 0.5) / T, 1.0])
add(f'<circle r="10" fill="{C["accent"]}" stroke="#FFFFFF" stroke-width="2.5"'
    f' cx="0" cy="0">'
    f'<animate attributeName="r" values="10;12;10" dur="2s"'
    f' repeatCount="indefinite" />'
    f'<animate attributeName="opacity" values="1;1;0;0"'
    f' keyTimes="{_dot_op_kt}" dur="{DUR}" repeatCount="indefinite" />'
    f'<animateMotion dur="{DUR}" calcMode="linear" keyPoints="0;1;1"'
    f' keyTimes="0;{_dot_kp_kt};1" repeatCount="indefinite"'
    f' path="{_dot_path}" /></circle>')

# ---------- caption + legend (below the Done circle and return lanes) ----------
# Pinned to OLD_H: the caption block keeps its v9 absolute y.
text(48, OLD_H - 108,
     "1 Preflight · 2 Gather · 3 Gate 1 · 4 Spec · 5 Plan · 6 Gate 2 · 7 Implement · 8 Verify",
     size=24)
text(48, OLD_H - 74,
     "Trip 1: verify fails → Plan · Trip 2: Change request → Gather · Trip 3: PR → Accepted → Done · fade, restart at Preflight",
     size=20)
text(48, OLD_H - 28,
     "solid = main path · dashed = notification / optional · accent dot = the case moving through the loop",
     size=20, fill=C["muted"])

# ---------- skill legend (v10, 2026-12-04; v11 adds open-memex
# + (skill)/(tool) tags) ----------
# Below the existing legend: blue italic names are the skills / tools
# the agent calls. Each of the five gets one line: name + (skill) or
# (tool) + what it does. The names here are the same blue-italic style
# as in the boxes, so the reader can match them. 5 lines at 18px,
# pitch 26, y 2518-2622; H grew 2624 -> 2650 to hold the fifth line
# (28px bottom margin kept). The guide line is unchanged.
rich_text(48, 2518,
          [("Blue italic text is a skill / tool name the agent calls — e.g. ", False),
           ("jira", True), (".", False)], size=18)
rich_text(48, 2544,
          [("jira", True), (" / ", False), ("github-issues", True), (" (skills) — read the ticket · ", False),
           ("todo", True), (" (skill) — read / write TODO.md", False)], size=18)
rich_text(48, 2570,
          [("requesting-code-review", True),
           (" (skill) — review spec/plan when high-risk, code before a PR", False)], size=18)
rich_text(48, 2596,
          [("graphify", True),
           (" (tool) — code graph: check impact, refresh the graph", False)], size=18)
rich_text(48, 2622,
          [("open-memex", True),
           (" (tool) — memory: read / write project memory", False)], size=18)

add("</svg>")

svg = "\n".join(S)
os.makedirs(OUT_DIR, exist_ok=True)
with open(SVG_PATH, "w", encoding="utf-8") as f:
    f.write(svg)
print("wrote", SVG_PATH, len(svg), "bytes")
