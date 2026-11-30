"""Sequence diagram 1: Found Item Registration (photos first, then the locker check).

Writes sequence_1_found_item_registration.png (report) and .drawio (editable).
Run:  python diagrams/sequence_1_found_item_registration.py
"""
from __future__ import annotations

import html
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
NAME = "sequence_1_found_item_registration"
S = 2
COLW, TOP, HEADH, ROW = 235, 30, 50, 34
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 15 * S)
FONT_B = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 16 * S)
FONT_S = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 14 * S)

PARTS = ["Finder", "Mobile App", "Smart Station", "Backend Server", "Database", "Smart Locker (ESP32)"]
F, A, ST, B, D, L = range(6)

EV = [
    ("msg", F, A, "Submit found-item report"),
    ("msg", A, B, "Create found report (category, place, date, description)"),
    ("msg", B, D, "Save report (registered)"),
    ("ret", B, A, "Report number"),
    ("ret", A, F, "Report number, station steps"),
    ("msg", ST, B, "Request new session"),
    ("msg", B, D, "Save session token"),
    ("ret", B, ST, "Session QR code"),
    ("msg", ST, F, "Display session QR code"),
    ("msg", F, A, "Scan station QR code"),
    ("msg", A, B, "Link session to report"),
    ("msg", B, ST, "Start capture"),
    ("frame", "loop", "[for each angle]", F, B),
    ("msg", ST, F, "Show angle instructions"),
    ("msg", F, ST, "Place item, press capture button"),
    ("self", ST, "Capture photo, show preview"),
    ("msg", F, ST, "Press again during preview = retake"),
    ("end",),
    ("msg", F, A, "Tap Done"),
    ("msg", A, B, "Capture done"),
    ("msg", ST, B, "Upload photos (HTTPS)"),
    ("msg", B, D, "Save photos (captured)"),
    ("self", B, "Extract attributes (vision-language model)"),
    ("ret", B, A, "Extracted facts (category questions if extraction fails)"),
    ("msg", F, A, "Confirm, correct or add facts"),
    ("msg", A, B, "Confirmed facts"),
    ("msg", B, D, "Save confirmed facts (answer key)"),
    ("msg", B, D, "Check free lockers"),
    ("ret", D, B, "Result"),
    ("frame", "alt", "[free locker available]", F, L),
    ("msg", B, D, "Reserve a free locker"),
    ("msg", B, ST, "Show locker number"),
    ("msg", B, A, "Locker number"),
    ("msg", B, L, "unlock(locker, T)"),
    ("msg", F, L, "Deposit item, close door (slam latch relocks)"),
    ("msg", B, D, "Update status (in locker)"),
    ("else", "[no free locker]"),
    ("msg", B, ST, "Show only on station: hand the item to the office"),
    ("msg", B, D, "Update status (at office)"),
    ("end",),
    ("self", B, "Start AI matching"),
]


def px(i):
    return 40 + COLW / 2 + i * COLW


def layout():
    """Give every event a y position; frames get their top/bottom."""
    y = TOP + HEADH + 30
    items, stack = [], []
    for ev in EV:
        k = ev[0]
        if k == "frame":
            stack.append({"kind": ev[1], "guard": ev[2], "a": ev[3], "b": ev[4], "y0": y, "elses": []})
            y += 46
        elif k == "else":
            stack[-1]["elses"].append((y, ev[1]))
            y += 46
        elif k == "end":
            fr = stack.pop()
            fr["y1"] = y
            items.append(("frame", fr))
            y += 34
        elif k == "self":
            items.append(("self", ev[1], ev[2], y))
            y += ROW + 18
        else:
            items.append((k, ev[1], ev[2], ev[3], y))
            y += ROW
    return items, y + 20


def draw():
    items, bottom = layout()
    width = int(px(len(PARTS) - 1) + COLW / 2 + 40)
    height = int(bottom + HEADH + 20)
    img = Image.new("RGB", (width * S, height * S), "white")
    d = ImageDraw.Draw(img)
    sc = lambda *p: [(a * S, b * S) for a, b in p]  # noqa: E731

    def label(x, y, text, anchor, font=FONT):
        l, t, r, b = d.textbbox((x * S, y * S), text, font=font, anchor=anchor)
        d.rectangle((l - 4 * S, t - 2 * S, r + 4 * S, b + 2 * S), fill="white")
        d.text((x * S, y * S), text, font=font, fill="black", anchor=anchor)

    def box(i, y):
        x = px(i)
        d.rectangle(sc((x - COLW / 2 + 12, y), (x + COLW / 2 - 12, y + HEADH)), fill="white", outline="black", width=2 * S)
        d.text((x * S, (y + HEADH / 2) * S), PARTS[i], font=FONT_B, fill="black", anchor="mm")

    for i in range(len(PARTS)):
        x = px(i)
        y = TOP + HEADH
        while y < bottom:
            d.line(sc((x, y), (x, min(y + 6, bottom))), fill="black", width=1 * S)
            y += 11
        box(i, TOP)
        box(i, bottom)

    def arrow(x1, x2, y, dashed):
        if dashed:
            step = 9 if x2 > x1 else -9
            x = x1
            while (x2 - x) * step > 0:
                nx = x + step * 0.6
                if (x2 - nx) * step < 0:
                    nx = x2
                d.line(sc((x, y), (nx, y)), fill="black", width=2 * S)
                x += step
        else:
            d.line(sc((x1, y), (x2, y)), fill="black", width=2 * S)
        u = 1 if x2 > x1 else -1
        d.polygon(sc((x2, y), (x2 - 11 * u, y - 5), (x2 - 11 * u, y + 5)), fill="black")

    for it in items:
        if it[0] == "frame":
            fr = it[1]
            x0 = px(fr["a"]) - COLW / 2 + 4
            x1 = px(fr["b"]) + COLW / 2 - 4
            d.rectangle(sc((x0, fr["y0"]), (x1, fr["y1"])), outline="black", width=2 * S)
            tw = FONT_S.getlength(fr["kind"]) / S + 16
            d.polygon(sc((x0, fr["y0"]), (x0 + tw + 8, fr["y0"]), (x0 + tw + 8, fr["y0"] + 14),
                         (x0 + tw, fr["y0"] + 22), (x0, fr["y0"] + 22)), fill="white", outline="black", width=2 * S)
            d.text(((x0 + 6) * S, (fr["y0"] + 11) * S), fr["kind"], font=FONT_S, fill="black", anchor="lm")
            label(x0 + tw + 16, fr["y0"] + 11, fr["guard"], "lm")
            for ey, guard in fr["elses"]:
                x = x0
                while x < x1:
                    d.line(sc((x, ey), (min(x + 8, x1), ey)), fill="black", width=1 * S)
                    x += 14
                label(x0 + 10, ey + 13, guard, "lm")
        elif it[0] == "self":
            _, i, text, y = it
            x = px(i)
            d.line(sc((x, y), (x + 40, y), (x + 40, y + 18), (x, y + 18)), fill="black", width=2 * S)
            d.polygon(sc((x, y + 18), (x + 11, y + 13), (x + 11, y + 23)), fill="black")
            label(x + 48, y + 9, text, "lm")
        else:
            k, a, b, text, y = it
            xa, xb = px(a), px(b)
            arrow(xa, xb, y, k == "ret")
            label((xa + xb) / 2, y - 5, text, "mb")
    img.save(OUT / f"{NAME}.png", dpi=(200, 200))
    return items, width, height, bottom


def drawio(items, width, height, bottom):
    cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
    n = 0

    def cid():
        nonlocal n
        n += 1
        return f"c{n}"

    for i, p in enumerate(PARTS):
        x = px(i)
        cells.append(f'<mxCell id="{cid()}" value="{html.escape(p)}" style="shape=umlLifeline;perimeter=lifelinePerimeter;'
                     f'whiteSpace=wrap;html=1;container=0;collapsible=0;size={HEADH};fontStyle=1;fontFamily=Arial;'
                     f'fillColor=#FFFFFF;strokeColor=#000000;" vertex="1" parent="1"><mxGeometry x="{x - COLW / 2 + 12:.0f}" '
                     f'y="{TOP}" width="{COLW - 24}" height="{bottom - TOP:.0f}" as="geometry"/></mxCell>')
    for it in items:
        if it[0] == "frame":
            fr = it[1]
            x0, x1 = px(fr["a"]) - COLW / 2 + 4, px(fr["b"]) + COLW / 2 - 4
            cells.append(f'<mxCell id="{cid()}" value="{fr["kind"]}" style="shape=umlFrame;whiteSpace=wrap;html=1;'
                         f'fontFamily=Arial;fontStyle=1;" vertex="1" parent="1"><mxGeometry x="{x0:.0f}" y="{fr["y0"]:.0f}" '
                         f'width="{x1 - x0:.0f}" height="{fr["y1"] - fr["y0"]:.0f}" as="geometry"/></mxCell>')
            for gy, g in [(fr["y0"] + 4, fr["guard"])] + [(ey + 2, gg) for ey, gg in fr["elses"]]:
                cells.append(f'<mxCell id="{cid()}" value="{html.escape(g)}" style="text;html=1;fontFamily=Arial;" '
                             f'vertex="1" parent="1"><mxGeometry x="{x0 + 70:.0f}" y="{gy:.0f}" width="220" height="20" '
                             f'as="geometry"/></mxCell>')
        elif it[0] == "self":
            _, i, text, y = it
            x = px(i)
            cells.append(f'<mxCell id="{cid()}" value="{html.escape(text)}" style="edgeStyle=orthogonalEdgeStyle;html=1;'
                         f'endArrow=block;endFill=1;align=left;fontFamily=Arial;" edge="1" parent="1"><mxGeometry relative="1" '
                         f'as="geometry"><mxPoint x="{x:.0f}" y="{y:.0f}" as="sourcePoint"/><mxPoint x="{x:.0f}" '
                         f'y="{y + 18:.0f}" as="targetPoint"/><Array as="points"><mxPoint x="{x + 40:.0f}" y="{y:.0f}"/>'
                         f'<mxPoint x="{x + 40:.0f}" y="{y + 18:.0f}"/></Array></mxGeometry></mxCell>')
        else:
            k, a, b, text, y = it
            dash = "dashed=1;" if k == "ret" else ""
            cells.append(f'<mxCell id="{cid()}" value="{html.escape(text)}" style="html=1;endArrow=block;endFill=1;{dash}'
                         f'verticalAlign=bottom;fontFamily=Arial;" edge="1" parent="1"><mxGeometry relative="1" as="geometry">'
                         f'<mxPoint x="{px(a):.0f}" y="{y:.0f}" as="sourcePoint"/><mxPoint x="{px(b):.0f}" y="{y:.0f}" '
                         f'as="targetPoint"/></mxGeometry></mxCell>')
    xml = (f'<mxfile host="app.diagrams.net"><diagram id="{NAME}" name="Found Item Registration">'
           f'<mxGraphModel dx="1400" dy="1000" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
           f'fold="1" page="1" pageScale="1" pageWidth="{width}" pageHeight="{height}" math="0" shadow="0"><root>'
           f'{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')
    (OUT / f"{NAME}.drawio").write_text(xml, encoding="utf-8")


if __name__ == "__main__":
    items, w, h, bottom = draw()
    drawio(items, w, h, bottom)
    print(f"{NAME}: {w}x{h}")
