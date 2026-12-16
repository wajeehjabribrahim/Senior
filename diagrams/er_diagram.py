"""Entity Relationship Diagram (report 3.1.9). Writes er_diagram.png and er_diagram.drawio.

Run:  python diagrams/er_diagram.py
Straight relationship lines (Chen-style verb + 1/M), like the earlier ERD.
The script prints any line that passes through a box and any two lines that cross,
so the layout can be adjusted until both lists are empty.
"""
from __future__ import annotations

import html
from itertools import combinations
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
S = 2
W, HEAD, LINE = 165, 24, 15
F_T = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 13 * S)
F_A = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 11 * S)
F_L = ImageFont.truetype("C:/Windows/Fonts/ariali.ttf", 11 * S)
F_C = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 11 * S)

PK, FK = " \u00abPK\u00bb", " \u00abFK\u00bb"
E = {  # name: (x, y, attributes)
    "LostAnswer": (295, 290, ["id" + PK, "report_id" + FK, "question_id" + FK, "answer"]),
    "CategoryQuestion": (845, 20, ["id" + PK, "category_id" + FK, "code", "text_en", "text_ar", "answer_type",
                                   "options", "position"]),
    "FoundImage": (1670, 560, ["id" + PK, "report_id" + FK, "path", "embedding", "created_at"]),
    "Station": (1395, 1100, ["id" + PK, "code", "name", "location", "api_key_hash", "last_seen_at"]),
    "LostImage": (20, 290, ["id" + PK, "report_id" + FK, "path", "embedding", "created_at"]),
    "LostReport": (20, 560, ["id" + PK, "owner_id" + FK, "category_id" + FK, "place_id" + FK,
                              "location", "lost_on", "status", "created_at"]),
    "Category": (1395, 20, ["id" + PK, "code", "name_en", "name_ar"]),
    "FoundReport": (1395, 560, ["id" + PK, "finder_id" + FK, "category_id" + FK, "place_id" + FK, "locker_id" + FK,
                               "location", "found_on", "status", "deposited_at", "collected_at",
                               "created_at"]),
    "FoundFact": (845, 560, ["id" + PK, "found_report_id" + FK, "question_id" + FK, "suggested_value",
                             "confidence", "value", "source", "created_at"]),
    "StationSession": (1670, 830, ["id" + PK, "station_id" + FK, "found_report_id" + FK, "qr_token", "status",
                                   "expires_at", "created_at"]),
    "Place": (1120, 290, ["id" + PK, "code", "name_en", "name_ar", "position"]),
    "Locker": (1120, 1100, ["id" + PK, "station_id" + FK, "code", "is_occupied", "api_key_hash", "last_seen_at"]),
    "Match": (20, 830, ["id" + PK, "lost_report_id" + FK, "found_report_id" + FK, "attribute_score",
                         "image_score", "level", "method", "created_at"]),
    "LockerEvent": (845, 1100, ["id" + PK, "locker_id" + FK, "user_id" + FK, "found_report_id" + FK, "action",
                                "allowed", "detail", "created_at"]),
    "User": (570, 1100, ["id" + PK, "email", "full_name", "password_hash", "role", "is_active", "created_at"]),
    "Claim": (20, 1100, ["id" + PK, "match_id" + FK, "claimant_id" + FK, "reviewed_by_id" + FK, "status",
                         "review_note", "created_at", "decided_at"]),
    "ClaimAnswer": (570, 560, ["id" + PK, "claim_id" + FK, "fact_id" + FK, "answer", "verdict"]),
    "Notification": (570, 830, ["id" + PK, "user_id" + FK, "found_report_id" + FK, "kind", "title_en", "title_ar",
                                 "body_en", "body_ar", "is_read", "created_at"]),
}
# (one side, many side, verb, optional bend points)
R = [
    ("User", "LostReport", "owns", []),
    ("User", "FoundReport", "finds", []),
    ("User", "Claim", "submits", []),
    ("User", "Claim", "reviews", []),
    ("User", "Notification", "receives", []),
    ("User", "LockerEvent", "triggers", []),
    ("Category", "LostReport", "classifies", []),
    ("Category", "FoundReport", "classifies", []),
    ("Category", "CategoryQuestion", "has", []),
    ("Place", "LostReport", "location of", []),
    ("Place", "FoundReport", "location of", []),
    ("CategoryQuestion", "LostAnswer", "answered by", []),
    ("CategoryQuestion", "FoundFact", "answered in", []),
    ("LostReport", "LostAnswer", "has", []),
    ("LostReport", "LostImage", "has", []),
    ("LostReport", "Match", "matched in", []),
    ("FoundReport", "Match", "matched in", []),
    ("FoundReport", "FoundImage", "has", []),
    ("FoundReport", "FoundFact", "has", []),
    ("FoundReport", "StationSession", "registered in", []),
    ("FoundReport", "LockerEvent", "refers to", []),
    ("FoundReport", "Notification", "refers to", []),
    ("Locker", "FoundReport", "stores", []),
    ("Locker", "LockerEvent", "logs", []),
    ("Station", "StationSession", "opens", []),
    ("Station", "Locker", "has", []),
    ("Match", "Claim", "leads to", []),
    ("Claim", "ClaimAnswer", "contains", []),
    ("FoundFact", "ClaimAnswer", "checked by", []),
]

# Labels moved off the middle where two lines cross near their midpoints.
LABEL_AT = {("User", "LostReport"): 0.3, ("Claim", "ClaimAnswer"): 0.3}


# Box heights kept where the straight relationship lines need them to stay clear of each other.
MIN_LINES = {"LostReport": 10, "FoundReport": 12, "LostImage": 6, "FoundImage": 6, "FoundFact": 9, "ClaimAnswer": 6}


def box(name):
    x, y, attrs = E[name]
    return x, y, W, HEAD + LINE * max(len(attrs), MIN_LINES.get(name, 0)) + 8


def center(name):
    x, y, w, h = box(name)
    return x + w / 2, y + h / 2


def clip(name, toward):
    """Point where the line from the box centre toward `toward` leaves the box."""
    x, y, w, h = box(name)
    cx, cy = x + w / 2, y + h / 2
    dx, dy = toward[0] - cx, toward[1] - cy
    t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


def paths():
    """Each relationship as a polyline; parallel pairs (User-Claim) get offsets."""
    out, seen = [], {}
    for a, b, verb, bends in R:
        k = tuple(sorted((a, b)))
        n = seen.get(k, 0)
        seen[k] = n + 1
        off = (n * 2 - 1) * 14 if sum(1 for r in R if tuple(sorted(r[:2])) == k) > 1 else 0
        ca, cb = center(a), center(b)
        first = bends[0] if bends else cb
        last = bends[-1] if bends else ca
        pa = clip(a, (first[0], first[1] + off))
        pb = clip(b, (last[0], last[1] + off))
        pts = [(pa[0], pa[1] + off)] + list(bends) + [(pb[0], pb[1] + off)]
        out.append((a, b, verb, pts))
    return out


def seg_cross(p1, p2, p3, p4):
    def ccw(a, b, c):
        return (c[1] - a[1]) * (b[0] - a[0]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = ccw(p3, p4, p1), ccw(p3, p4, p2), ccw(p1, p2, p3), ccw(p1, p2, p4)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def seg_hits_box(p, q, name):
    x, y, w, h = box(name)
    x, y, w, h = x + 2, y + 2, w - 4, h - 4
    corners = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
    if any(seg_cross(p, q, corners[i], corners[(i + 1) % 4]) for i in range(4)):
        return True
    mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
    return x < mid[0] < x + w and y < mid[1] < y + h


def check(ps):
    problems = []
    for a, b, verb, pts in ps:
        for p, q in zip(pts, pts[1:]):
            for n in E:
                if n not in (a, b) and seg_hits_box(p, q, n):
                    problems.append(f"line {a}-{b} passes through {n}")
    for (a1, b1, v1, p1), (a2, b2, v2, p2) in combinations(ps, 2):
        if {a1, b1} & {a2, b2}:
            continue
        if any(seg_cross(s, t, u, v) for s, t in zip(p1, p1[1:]) for u, v in zip(p2, p2[1:])):
            problems.append(f"cross: {a1}-{b1} x {a2}-{b2}")
    return problems


def render(ps):
    width = max(x + W for x, _, _ in E.values()) + 40
    height = max(box(n)[1] + box(n)[3] for n in E) + 30
    img = Image.new("RGB", (width * S, height * S), "white")
    d = ImageDraw.Draw(img)
    sc = lambda pts: [(a * S, b * S) for a, b in pts]  # noqa: E731

    def tag(x, y, text, font):
        l, t, r, b = d.textbbox((x * S, y * S), text, font=font, anchor="mm")
        d.rectangle((l - 3 * S, t - 1 * S, r + 3 * S, b + 1 * S), fill="white")
        d.text((x * S, y * S), text, font=font, fill="black", anchor="mm")

    for a, b, verb, pts in ps:
        d.line(sc(pts), fill="black", width=int(1.5 * S))
    for a, b, verb, pts in ps:
        # verb at the middle of the longest segment; 1 near the one side, M near the many side
        segs = list(zip(pts, pts[1:]))
        p, q = max(segs, key=lambda s: (s[0][0] - s[1][0]) ** 2 + (s[0][1] - s[1][1]) ** 2)
        t = LABEL_AT.get((a, b), 0.5)  # where along the segment, from the one side
        tag(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, verb, F_L)
        for (s, t), mark in [((pts[0], pts[1]), "1"), ((pts[-1], pts[-2]), "M")]:
            dx, dy = t[0] - s[0], t[1] - s[1]
            ln = max((dx * dx + dy * dy) ** 0.5, 1)
            tag(s[0] + dx / ln * 14 - dy / ln * 9, s[1] + dy / ln * 14 + dx / ln * 9, mark, F_C)
    for n, (x, y, attrs) in E.items():
        _, _, w, h = box(n)
        d.rectangle(sc([(x, y), (x + w, y + h)]), fill="white", outline="black", width=int(1.5 * S))
        d.rectangle(sc([(x, y), (x + w, y + HEAD)]), fill="#D9D9D9", outline="black", width=int(1.5 * S))
        d.text(((x + w / 2) * S, (y + HEAD / 2) * S), n, font=F_T, fill="black", anchor="mm")
        for i, a in enumerate(attrs):
            d.text(((x + 7) * S, (y + HEAD + 4 + i * LINE) * S), a, font=F_A, fill="black", anchor="lt")
    img.save(OUT / "er_diagram.png", dpi=(200, 200))
    return width, height


def drawio(ps, width, height):
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="1"/>'.replace('parent="1"', 'parent="0"')]
    ids = {}
    for i, (n, (x, y, attrs)) in enumerate(E.items()):
        _, _, w, h = box(n)
        ids[n] = f"e{i}"
        cells.append(f'<mxCell id="e{i}" value="{n}" style="swimlane;fontStyle=1;startSize={HEAD};fillColor=#D9D9D9;'
                     f'swimlaneFillColor=#FFFFFF;html=1;fontSize=11;collapsible=0;strokeColor=#000000;" vertex="1" '
                     f'parent="1"><mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        val = "&lt;br&gt;".join(html.escape(a) for a in attrs)
        cells.append(f'<mxCell id="e{i}a" value="{val}" style="text;html=1;align=left;verticalAlign=top;spacingLeft=6;'
                     f'fontSize=10;whiteSpace=nowrap;" vertex="1" parent="e{i}"><mxGeometry y="{HEAD}" width="{w}" '
                     f'height="{h - HEAD}" as="geometry"/></mxCell>')
    for j, (a, b, verb, pts) in enumerate(ps):
        arr = "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts[1:-1])
        arr = f'<Array as="points">{arr}</Array>' if arr else ""
        cells.append(f'<mxCell id="r{j}" value="{verb}" style="edgeStyle=none;html=1;endArrow=none;fontSize=10;'
                     f'fontStyle=2;labelBackgroundColor=#FFFFFF;strokeColor=#000000;" edge="1" parent="1" '
                     f'source="{ids[a]}" target="{ids[b]}"><mxGeometry relative="1" as="geometry">{arr}</mxGeometry></mxCell>')
        for k, (pos, mark) in enumerate([(-0.85, "1"), (0.85, "M")]):
            cells.append(f'<mxCell id="r{j}c{k}" value="{mark}" style="edgeLabel;html=1;fontSize=10;fontStyle=1;'
                         f'labelBackgroundColor=#FFFFFF;" vertex="1" connectable="0" parent="r{j}">'
                         f'<mxGeometry x="{pos}" relative="1" as="geometry"><mxPoint as="offset"/></mxGeometry></mxCell>')
    xml = (f'<mxfile host="app.diagrams.net"><diagram id="lfms-erd" name="ERD"><mxGraphModel dx="1400" dy="1000" '
           f'grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" '
           f'pageWidth="{width}" pageHeight="{height}" math="0" shadow="0"><root>{"".join(cells)}</root>'
           f'</mxGraphModel></diagram></mxfile>')
    (OUT / "er_diagram.drawio").write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    ps = paths()
    probs = check(ps)
    print("\n".join(probs) if probs else "layout OK: no line through a box, no crossings")
    w, h = render(ps)
    drawio(ps, w, h)
    print(f"er_diagram: {w}x{h}, {len(E)} entities, {len(R)} relationships")
