#!/usr/bin/env python3
"""Build the easy-helix 2.0 loop diagram as an animated SVG (SMIL).

2.0 story: Plan is a short human+agent loop (Gather -> Gate 1 ->
Spec/Plan -> Gate 2 switch). Build is a long agent-only loop
(Implement -> Verify -> discoveries queue -> next step -> back to
Implement); stage reports do not stop it. Stop conditions exit Build
to human Acceptance; acceptance either ends at Done or redefines the
goal and returns to Plan. Gate 2 is a switch set by autonomy mode:
Conservative on, Balanced notify, Aggressive off.

SMIL rules: the moving dot is cx=0 cy=0 (animateMotion displacement
stacks on cx/cy); negative begin is not needed because there is one
dot starting on the path; verify in a browser, not a static render.
Stdlib only. Regenerates easy-helix-loop-v2.svg beside this script.
"""

import math
from pathlib import Path

W, H = 1200, 850
PAPER = "#f7f5ef"
INK = "#263238"
MUTED = "#66737a"
TEAL = "#17705c"
TEAL_BG = "#dcefe7"
ORANGE = "#c2511f"
ORANGE_BG = "#f7e3d7"
GREEN = "#2e7d32"
DUR = 26.0

# id, x, y, w, h, title, [sublines], kind
BOXES = [
    ("gather", 70, 165, 190, 92, "Gather", ["ticket + repo", "agent homework"], "teal"),
    ("gate1", 305, 165, 225, 92, "Gate 1", ["goal + mode", "stop conditions"], "teal"),
    ("plan", 575, 165, 200, 92, "Spec + Plan", ["direction", "evidence bar"], "teal"),
    ("gate2", 820, 150, 310, 122, "Gate 2 switch", [
        "Conservative: review", "Balanced: notify + minor fixes", "Aggressive: off, self-improves"], "switch"),
    ("implement", 90, 490, 215, 96, "Implement", ["tasks in order", "run what changed"], "orange"),
    ("verify", 375, 490, 215, 96, "Verify", ["evidence, not claims", "fail -> fix / re-plan"], "orange"),
    ("queue", 660, 490, 235, 96, "Discoveries queue", ["problems + improvements", "agent adds, mode decides"], "orange"),
    ("next", 955, 490, 175, 96, "Next step", ["pick from queue", "keep going"], "orange"),
    ("stop", 820, 392, 310, 58, "Stop conditions exit", [
        "permission · irreversible · fork · premise · budget"], "stop"),
]
CENTERS = {b[0]: (b[1] + b[3] / 2, b[2] + b[4] / 2) for b in BOXES}
CENTERS["accept"] = (880, 735)
CENTERS["done"] = (1085, 735)

# Dot route: Plan once, Build twice around, exit, accept, done.
ROUTE = [
    CENTERS["gather"], CENTERS["gate1"], CENTERS["plan"], CENTERS["gate2"],
    (975, 340), (197, 340), CENTERS["implement"], CENTERS["verify"],
    CENTERS["queue"], CENTERS["next"], (1042, 632), (197, 632),
    CENTERS["implement"], CENTERS["verify"], CENTERS["queue"], (778, 421),
    CENTERS["stop"], CENTERS["accept"], CENTERS["done"],
]
GLOW_AT = ["gather", "gate1", "plan", "gate2", "implement", "verify",
           "queue", "next", "implement", "verify", "queue", "stop", "accept"]


def path_d(points):
    return "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in points)


def fractions(points):
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    total = sum(lengths)
    out, acc = [0.0], 0.0
    for length in lengths:
        acc += length
        out.append(acc / total)
    return out


FR = fractions(ROUTE)


def glow_anim(index):
    """Opacity animation glowing near route point `index`."""
    center = FR[index]
    half = 0.016
    lo, hi = max(0.0, center - half), min(1.0, center + half)
    if center == 0.0:
        return (f'<animate attributeName="opacity" dur="{DUR}s" '
                f'repeatCount="indefinite" values="0.35;0;0" '
                f'keyTimes="0;{hi:.3f};1"/>')
    return (f'<animate attributeName="opacity" dur="{DUR}s" '
            f'repeatCount="indefinite" '
            f'values="0;0;0.35;0;0" keyTimes="0;{lo:.3f};{center:.3f};'
            f'{hi:.3f};1"/>')


def box_svg(box, glow_indexes):
    bid, x, y, w, h, title, subs, kind = box
    fill, stroke = {
        "teal": (TEAL_BG, TEAL),
        "orange": (ORANGE_BG, ORANGE),
        "switch": ("#fff7e8", ORANGE),
        "stop": ("#fdecea", "#b3261e"),
    }[kind]
    parts = [f'<g id="{bid}">']
    parts.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="2"/>')
    for idx in glow_indexes:
        parts.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="14" '
            f'fill="{stroke}" opacity="0">{glow_anim(idx)}</rect>')
    ty = y + 26 if h < 70 else (y + 34 if len(subs) < 3 else y + 30)
    parts.append(
        f'<text x="{x + w / 2}" y="{ty}" text-anchor="middle" '
        f'font-size="21" font-weight="700" fill="{INK}">{title}</text>')
    for i, sub in enumerate(subs):
        size = 14.5 if len(sub) > 34 else 15.5
        parts.append(
            f'<text x="{x + w / 2}" y="{ty + 24 + i * 20}" '
            f'text-anchor="middle" font-size="{size}" fill="{MUTED}">'
            f'{sub}</text>')
    parts.append("</g>")
    return "\n".join(parts)


def arrow(x1, y1, x2, y2, color=INK, dashed=False, width=2.2):
    dash = ' stroke-dasharray="7 6"' if dashed else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}"{dash} '
            f'marker-end="url(#arrow)"/>')


def build():
    glow_map = {}
    route_ids = ["gather", "gate1", "plan", "gate2", None, None,
                 "implement", "verify", "queue", "next", None, None,
                 "implement", "verify", "queue", None, "stop", "accept", "done"]
    for idx, bid in enumerate(route_ids):
        if bid in GLOW_AT:
            glow_map.setdefault(bid, []).append(idx)

    s = []
    s.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" '
             f'height="{H}" viewBox="0 0 {W} {H}" role="img" '
             f'aria-label="easy-helix 2.0 autonomy modes loop">')
    s.append("""<defs>
<marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7"
 markerHeight="7" orient="auto-start-reverse">
<path d="M 0 0 L 10 5 L 0 10 z" fill="#263238"/></marker>
</defs>""")
    s.append(f'<rect width="{W}" height="{H}" fill="{PAPER}"/>')
    s.append(f'<text x="48" y="52" font-size="30" font-weight="800" '
             f'fill="{INK}">easy-helix 2.0 — plan short, build long</text>')
    s.append(f'<text x="48" y="80" font-size="16.5" fill="{MUTED}">'
             'Human involvement at the two ends; Gate 2 weight is set '
             'by autonomy mode.</text>')

    # Containers
    s.append(f'<rect x="40" y="105" width="1120" height="205" rx="20" '
             f'fill="none" stroke="{TEAL}" stroke-width="2.4" '
             f'stroke-dasharray="10 7"/>')
    s.append(f'<text x="62" y="134" font-size="16" font-weight="800" '
             f'fill="{TEAL}">PLAN — SHORT LOOP · HUMAN + AGENT</text>')
    s.append(f'<rect x="40" y="360" width="1120" height="300" rx="20" '
             f'fill="none" stroke="{ORANGE}" stroke-width="2.4" '
             f'stroke-dasharray="10 7"/>')
    s.append(f'<text x="62" y="390" font-size="16" font-weight="800" '
             f'fill="{ORANGE}">BUILD — LONG LOOP · AGENT ALONE</text>')
    s.append(f'<text x="62" y="428" font-size="15" fill="{MUTED}">'
             'Stage reports stream out; human may correct anytime — '
             'absence just defers correction to acceptance.</text>')

    # Arrows under boxes
    s.append(arrow(260, 211, 300, 211, TEAL))
    s.append(arrow(530, 211, 570, 211, TEAL))
    s.append(arrow(775, 211, 815, 211, TEAL))
    # Gate2 down and across into Build
    s.append(f'<path d="M 975 272 L 975 340 L 197 340 L 197 485" '
             f'fill="none" stroke="{INK}" stroke-width="2.2" '
             f'marker-end="url(#arrow)"/>')
    s.append(arrow(305, 538, 370, 538, ORANGE))
    s.append(arrow(590, 538, 655, 538, ORANGE))
    s.append(arrow(895, 538, 950, 538, ORANGE))
    # Build return lane
    s.append(f'<path d="M 1042 586 L 1042 632 L 197 632 L 197 590" '
             f'fill="none" stroke="{ORANGE}" stroke-width="2.2" '
             f'stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    s.append(f'<text x="620" y="622" text-anchor="middle" '
             f'font-size="15" fill="{ORANGE}">queue drains, loop '
             f'continues</text>')
    # Queue up to stop exit, stop down to acceptance
    s.append(arrow(850, 490, 900, 455, "#b3261e", dashed=True))
    s.append(f'<path d="M 975 450 L 975 690 L 940 690" fill="none" '
             f'stroke="#b3261e" stroke-width="2.2" '
             f'stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    # Plan is itself a mini loop: iterate until the plan is done
    s.append(f'<path d="M 675 257 L 675 292 L 418 292 L 418 262" '
             f'fill="none" stroke="{TEAL}" stroke-width="2.2" '
             f'stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    s.append(f'<text x="420" y="284" text-anchor="middle" '
             f'font-size="15" fill="{TEAL}">plan loop: iterate until '
             f'the plan is done</text>')
    # Human on call during Build: status out, correction in, anytime
    s.append(f'<rect x="70" y="695" width="330" height="72" rx="14" '
             f'fill="{TEAL_BG}" stroke="{TEAL}" stroke-width="2"/>')
    s.append(f'<text x="235" y="724" text-anchor="middle" '
             f'font-size="18" font-weight="700" fill="{INK}">'
             'Human on call</text>')
    s.append(f'<text x="235" y="748" text-anchor="middle" '
             f'font-size="14.5" fill="{MUTED}">reads status, may '
             'inject correction anytime</text>')
    s.append(f'<path d="M 300 660 L 300 690" fill="none" '
             f'stroke="{ORANGE}" stroke-width="2.2" '
             f'marker-end="url(#arrow)"/>')
    s.append(f'<text x="312" y="682" font-size="14" '
             f'fill="{ORANGE}">status</text>')
    s.append(f'<path d="M 170 695 L 170 592" fill="none" '
             f'stroke="{TEAL}" stroke-width="2.2" '
             f'stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    s.append(f'<text x="120" y="682" font-size="14" '
             f'fill="{TEAL}">correction</text>')
    # Acceptance diamond + Done
    ax, ay = CENTERS["accept"]
    s.append(f'<polygon points="{ax},{ay - 52} {ax + 105},{ay} '
             f'{ax},{ay + 52} {ax - 105},{ay}" fill="{TEAL_BG}" '
             f'stroke="{TEAL}" stroke-width="2.4"/>')
    s.append(f'<text x="{ax}" y="{ay - 4}" text-anchor="middle" '
             f'font-size="19" font-weight="700" fill="{INK}">'
             'Acceptance</text>')
    s.append(f'<text x="{ax}" y="{ay + 20}" text-anchor="middle" '
             f'font-size="14" fill="{MUTED}">human judges</text>')
    s.append(arrow(ax + 105, ay, 1042, ay, GREEN))
    s.append(f'<circle cx="1085" cy="{ay}" r="40" fill="#e2f0e4" '
             f'stroke="{GREEN}" stroke-width="2.4"/>')
    s.append(f'<text x="1085" y="{ay + 6}" text-anchor="middle" '
             f'font-size="18" font-weight="800" fill="{GREEN}">Done</text>')
    # Redefine-goal return
    s.append(f'<path d="M {ax - 105} {ay} L 470 {ay} L 470 800 L 90 800 L 90 262" '
             f'fill="none" stroke="{TEAL}" stroke-width="2.2" '
             f'stroke-dasharray="7 6" marker-end="url(#arrow)"/>')
    s.append(f'<text x="560" y="{ay - 12}" text-anchor="middle" '
             f'font-size="15" fill="{TEAL}">redefine goal → next '
             f'Plan</text>')
    s.append(f'<text x="48" y="825" font-size="14.5" fill="{MUTED}">'
             'Gate 1 and irreversible-act approval never shrink. '
             'Reducing Gate 2 is earned by maturity.</text>')

    for box in BOXES:
        s.append(box_svg(box, glow_map.get(box[0], [])))

    # Moving dot (cx=0 cy=0: animateMotion adds displacement)
    s.append(f'<circle cx="0" cy="0" r="10" fill="{ORANGE}" '
             f'stroke="#ffffff" stroke-width="3">'
             f'<animateMotion dur="{DUR}s" repeatCount="indefinite" '
             f'calcMode="paced" path="{path_d(ROUTE)}"/></circle>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "easy-helix-loop-v2.svg"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out} ({out.stat().st_size} bytes)")
