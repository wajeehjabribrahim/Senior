"""Algorithm flowcharts for report section 3.1.10.

One description per chart produces both:
  <name>.png     for the report (drawn with Pillow)
  <name>.drawio  editable in draw.io / app.diagrams.net (edges auto-routed there)

Run:  python diagrams/algorithms/flowcharts.py
Nodes sit on a grid: (column, row). Kinds: term (start/end), proc, dec (decision), io.
Edge modes:
  v     bottom of source -> top of target (elbow halfway if columns differ)
  h     side of source -> across to the target's column -> into its top (or bottom)
  side  side of source -> side of target on the same row
  vjoin bottom of source -> down to the target's row -> into its side
  loop  side of source -> out to a lane (column units) -> up/down -> into the target's side
"""
from __future__ import annotations

import html
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
S = 2  # draw at 2x for a sharp image in Word
COL, ROW, W = 400, 150, 330
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 20 * S)
FONT_B = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 20 * S)
FONT_L = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 18 * S)
FILL = {"term": "#FFFFFF", "proc": "#FFFFFF", "dec": "#FFFFFF", "io": "#FFFFFF"}  # black and white for the report


def wrap(text, width, font):
    words, lines, line = text.split(), [], ""
    for w in words:
        test = (line + " " + w).strip()
        if font.getlength(test) <= width or not line:
            line = test
        else:
            lines.append(line)
            line = w
    lines.append(line)
    return lines


class Chart:
    def __init__(self, name, title):
        self.name, self.title, self.nodes, self.edges = name, title, {}, []

    def n(self, key, kind, col, row, text):
        self.nodes[key] = dict(kind=kind, col=col, row=row, text=text)

    def e(self, a, b, mode="v", label="", side=None, lane=None):
        self.edges.append(dict(a=a, b=b, mode=mode, label=label, side=side, lane=lane))

    # ---------------------------------------------------------- geometry
    def layout(self):
        for nd in self.nodes.values():
            kind = nd["kind"]
            inner = W * (0.62 if kind == "dec" else 0.88)
            nd["lines"] = wrap(nd["text"], inner * S, FONT_B if kind == "term" else FONT)
            lh = 25
            h = len(nd["lines"]) * lh + 26
            nd["w"] = W if kind != "term" else max(170, min(W, 40 + max(FONT_B.getlength(l) / S for l in nd["lines"])))
            nd["h"] = max(110, len(nd["lines"]) * lh + 64) if kind == "dec" else max(56, h)
        cols = [nd["col"] for nd in self.nodes.values()]
        lanes = [e["lane"] for e in self.edges if e["lane"] is not None]
        self.c0 = min(cols + lanes)
        self.c1 = max(cols + lanes)
        rows = max(nd["row"] for nd in self.nodes.values())
        self.width = int((self.c1 - self.c0) * COL + W + 80)
        self.height = int(rows * ROW + 140)
        for nd in self.nodes.values():
            nd["x"] = 40 + W / 2 + (nd["col"] - self.c0) * COL
            nd["y"] = 50 + nd["row"] * ROW

    def anchor(self, nd, where):
        x, y, w, h = nd["x"], nd["y"], nd["w"], nd["h"]
        return {"top": (x, y - h / 2), "bottom": (x, y + h / 2), "left": (x - w / 2, y), "right": (x + w / 2, y)}[where]

    def lane_x(self, lane):
        return 40 + W / 2 + (lane - self.c0) * COL

    def route(self, e):
        a, b = self.nodes[e["a"]], self.nodes[e["b"]]
        m = e["mode"]
        if m == "v":
            p, q = self.anchor(a, "bottom"), self.anchor(b, "top")
            if abs(p[0] - q[0]) < 1:
                return [p, q]
            mid = (p[1] + q[1]) / 2
            return [p, (p[0], mid), (q[0], mid), q]
        if m == "h":
            right = b["x"] > a["x"]
            p = self.anchor(a, "right" if right else "left")
            q = self.anchor(b, "top" if b["y"] > a["y"] else "bottom")
            return [p, (q[0], p[1]), q]
        if m == "side":
            right = b["x"] > a["x"]
            p = self.anchor(a, "right" if right else "left")
            q = self.anchor(b, "left" if right else "right")
            if abs(p[1] - q[1]) < 1:
                return [p, q]
            mx = (p[0] + q[0]) / 2
            return [p, (mx, p[1]), (mx, q[1]), q]
        if m == "vjoin":
            p = self.anchor(a, "bottom")
            q = self.anchor(b, "left" if b["x"] > a["x"] else "right")
            return [p, (p[0], q[1]), q]
        if m == "loop":
            side = e["side"] or "right"
            p, q = self.anchor(a, side), self.anchor(b, side)
            lx = self.lane_x(e["lane"])
            return [p, (lx, p[1]), (lx, q[1]), q]
        raise ValueError(m)

    # ---------------------------------------------------------- PNG
    def png(self):
        self.layout()
        img = Image.new("RGB", (self.width * S, self.height * S), "white")
        d = ImageDraw.Draw(img)
        sc = lambda pts: [(x * S, y * S) for x, y in pts]  # noqa: E731
        for e in self.edges:
            pts = self.route(e)
            d.line(sc(pts), fill="black", width=2 * S, joint="curve")
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            ux, uy = (x2 - x1), (y2 - y1)
            ln = max((ux * ux + uy * uy) ** 0.5, 1)
            ux, uy = ux / ln, uy / ln
            tip = (x2, y2)
            left = (x2 - 13 * ux + 6 * uy, y2 - 13 * uy - 6 * ux)
            right = (x2 - 13 * ux - 6 * uy, y2 - 13 * uy + 6 * ux)
            d.polygon(sc([tip, left, right]), fill="black")
            if e["label"]:
                (px, py), (nx, ny) = pts[0], pts[1]
                if abs(nx - px) > abs(ny - py):  # horizontal first segment: label above it
                    lx, ly = px + (14 if nx > px else -14), py - 26
                    anchor = "ls" if nx > px else "rs"
                    ly += 20
                else:  # vertical: label to the right
                    lx, ly, anchor = px + 8, py + 18, "lm"
                tw = FONT_L.getlength(e["label"]) / S
                bx = lx if anchor[0] == "l" else lx - tw
                d.rectangle(sc([(bx - 3, ly - 22 if anchor != "lm" else ly - 12),
                                (bx + tw + 3, ly + 2 if anchor != "lm" else ly + 12)]), fill="white")
                d.text((lx * S, ly * S), e["label"], font=FONT_L, fill="black", anchor=anchor)
        for nd in self.nodes.values():
            x, y, w, h, k = nd["x"], nd["y"], nd["w"], nd["h"], nd["kind"]
            box = sc([(x - w / 2, y - h / 2), (x + w / 2, y + h / 2)])
            if k == "term":
                d.rounded_rectangle(box, radius=int(h / 2 * S), fill=FILL[k], outline="black", width=2 * S)
            elif k == "dec":
                d.polygon(sc([(x, y - h / 2), (x + w / 2, y), (x, y + h / 2), (x - w / 2, y)]),
                          fill=FILL[k], outline="black", width=2 * S)
            elif k == "io":
                o = 18
                d.polygon(sc([(x - w / 2 + o, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2 - o, y + h / 2),
                              (x - w / 2, y + h / 2)]), fill=FILL[k], outline="black", width=2 * S)
            else:
                d.rectangle(box, fill=FILL[k], outline="black", width=2 * S)
            lines, lh = nd["lines"], 25
            y0 = y - (len(lines) - 1) * lh / 2
            for i, line in enumerate(lines):
                d.text((x * S, (y0 + i * lh) * S), line, font=FONT_B if k == "term" else FONT, fill="black",
                       anchor="mm")
        img.save(OUT / f"{self.name}.png", dpi=(200, 200))

    # ---------------------------------------------------------- draw.io
    def drawio(self):
        cells = ['<mxCell id="0"/>', '<mxCell id="1" parent="0"/>']
        style = {"term": "rounded=1;arcSize=50;", "proc": "rounded=0;", "dec": "rhombus;",
                 "io": "shape=parallelogram;perimeter=parallelogramPerimeter;size=0.08;"}
        for key, nd in self.nodes.items():
            st = (f"{style[nd['kind']]}whiteSpace=wrap;html=1;fillColor={FILL[nd['kind']]};strokeColor=#000000;"
                  f"fontFamily=Arial;fontSize=13;{'fontStyle=1;' if nd['kind'] == 'term' else ''}")
            cells.append(f'<mxCell id="{key}" value="{html.escape(nd["text"])}" style="{st}" vertex="1" parent="1">'
                         f'<mxGeometry x="{nd["x"] - nd["w"] / 2:.0f}" y="{nd["y"] - nd["h"] / 2:.0f}" '
                         f'width="{nd["w"]:.0f}" height="{nd["h"]:.0f}" as="geometry"/></mxCell>')
        for i, e in enumerate(self.edges):
            pts = self.route(e)[1:-1]
            arr = "".join(f'<mxPoint x="{x:.0f}" y="{y:.0f}"/>' for x, y in pts)
            geo = (f'<mxGeometry relative="1" as="geometry"><Array as="points">{arr}</Array></mxGeometry>' if arr
                   else '<mxGeometry relative="1" as="geometry"/>')
            cells.append(f'<mxCell id="e{i}" value="{html.escape(e["label"])}" style="edgeStyle=orthogonalEdgeStyle;'
                         f'rounded=0;html=1;endArrow=block;endFill=1;fontFamily=Arial;fontSize=12;" edge="1" '
                         f'parent="1" source="{e["a"]}" target="{e["b"]}">{geo}</mxCell>')
        xml = (f'<mxfile host="app.diagrams.net"><diagram id="{self.name}" name="{html.escape(self.title)}">'
               f'<mxGraphModel dx="1200" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" '
               f'arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.width}" pageHeight="{self.height}" '
               f'math="0" shadow="0"><root>{"".join(cells)}</root></mxGraphModel></diagram></mxfile>')
        (OUT / f"{self.name}.drawio").write_text(xml, encoding="utf-8")


CHARTS = []


def chart(name, title):
    c = Chart(name, title)
    CHARTS.append(c)
    return c


# ============================================================ 1. Application
c = chart("alg_1_application", "Application Algorithm")
c.n("s", "term", 1, 0, "Start")
c.n("open", "proc", 1, 1, "User opens the LFMS mobile application")
c.n("login", "io", 1, 2, "Sign in with the AAUP university email and password")
c.n("valid", "dec", 1, 3, "Valid university account?")
c.n("err", "proc", 2.1, 3, "Show an error message")
c.n("role", "dec", 1, 4, "User role?")
c.n("stu", "proc", 0, 5, "Student home screen")
c.n("sact", "proc", 0, 6, "Report a lost item, report a found item, view my reports, or read notifications")
c.n("ssub", "proc", 0, 7, "Backend validates the request and stores it under the student's account")
c.n("adm", "proc", 2, 5, "Admin dashboard")
c.n("aact", "proc", 2, 6, "View statistics, manage found and lost reports, change a status, or open a locker by its QR")
c.n("asub", "proc", 2, 7, "Backend checks the admin role and logs the action")
c.n("note", "proc", 1, 8, "Send in-app notifications about every status change")
c.n("end", "term", 1, 9, "End")
c.e("s", "open"); c.e("open", "login"); c.e("login", "valid")
c.e("valid", "err", "side", "No"); c.e("err", "login", "loop", side="right", lane=2.75)
c.e("valid", "role", "v", "Yes")
c.e("role", "stu", "h", "Student"); c.e("role", "adm", "h", "Admin")
c.e("stu", "sact"); c.e("sact", "ssub"); c.e("ssub", "note")
c.e("adm", "aact"); c.e("aact", "asub"); c.e("asub", "note")
c.e("note", "end")

# ============================================================ 2. Registration + station
c = chart("alg_2_station", "Found Item Registration and Station Algorithm")
c.n("s", "term", 1, 0, "Start")
c.n("rep", "io", 1, 1, "Finder submits a found report in the app: category, place, date and a short description")
c.n("go", "proc", 1, 2, "Finder goes to the Smart Station")
c.n("qr", "proc", 1, 3, "Station screen shows a new QR code for this session only")
c.n("scan", "io", 1, 4, "Finder scans the station QR with the app")
c.n("ok", "dec", 1, 5, "Valid session and an open found report?")
c.n("first", "proc", 2.1, 5, "App asks the finder to register the found item first")
c.n("place", "proc", 1, 6, "Station screen shows the next angle to photograph")
c.n("cap", "io", 1, 7, "Finder places the item and presses the capture button; the camera takes the photo")
c.n("good", "dec", 1, 8, "Pressed again during the preview?")
c.n("more", "dec", 1, 9, "More angles to capture?")
c.n("up", "proc", 1, 10, "Finder taps Done in the app; station uploads the photos over HTTPS")
c.n("attr", "proc", 1, 11, "Attribute extraction and finder confirmation (Section 3.1.10.3)")
c.n("free", "dec", 1, 12, "Free locker available?")
c.n("office", "proc", 2.1, 12, "Station screen only: hand the item to the office. Status: at office")
c.n("dep", "proc", 1, 13, "Backend unlocks a free locker; finder puts the item inside. Status: in locker")
c.n("ai", "proc", 1, 14, "Start AI matching (Section 3.1.10.4)")
c.n("end", "term", 1, 15, "End")
c.e("s", "rep"); c.e("rep", "go"); c.e("go", "qr"); c.e("qr", "scan"); c.e("scan", "ok")
c.e("ok", "first", "side", "No"); c.e("first", "rep", "loop", side="right", lane=2.75)
c.e("ok", "place", "v", "Yes"); c.e("place", "cap"); c.e("cap", "good")
c.e("good", "cap", "loop", "Yes: retake", side="left", lane=0.2)
c.e("good", "more", "v", "No")
c.e("more", "place", "loop", "Yes: next angle", side="left", lane=-0.15)
c.e("more", "up", "v", "No"); c.e("up", "attr"); c.e("attr", "free")
c.e("free", "office", "side", "No"); c.e("office", "ai", "vjoin")
c.e("free", "dep", "v", "Yes"); c.e("dep", "ai"); c.e("ai", "end")

# ============================================================ 3. Attribute extraction
c = chart("alg_3_attributes", "Attribute Extraction and Finder Confirmation Algorithm")
c.n("s", "term", 1, 0, "Start")
c.n("in", "io", 1, 1, "Station photos of the found item and its category")
c.n("vlm", "proc", 1, 2, "Vision-language model reads the photos and returns brand, model, colours, printed text and distinctive marks")
c.n("ok", "dec", 1, 3, "Valid result within [ ] seconds?")
c.n("flag", "io", 2.1, 3, "Fallback: finder answers the fixed questions of the item's category in the app")
c.n("show", "proc", 1, 4, "App shows each extracted fact to the finder")
c.n("mark", "io", 1, 5, "Finder marks each fact: correct, wrong, or edit")
c.n("add", "io", 1, 6, "Finder may add other distinctive marks as free text")
c.n("keep", "proc", 1, 7, "Keep only the confirmed, edited and added facts")
c.n("store", "proc", 1, 8, "Store the confirmed facts (the answer key for verification); keep the finder's corrections for model improvement")
c.n("end", "term", 1, 9, "End")
c.e("s", "in"); c.e("in", "vlm"); c.e("vlm", "ok")
c.e("ok", "flag", "side", "No"); c.e("flag", "store", "vjoin")
c.e("ok", "show", "v", "Yes"); c.e("show", "mark"); c.e("mark", "add"); c.e("add", "keep"); c.e("keep", "store")
c.e("store", "end")

# ============================================================ 4. Matching
c = chart("alg_4_matching", "AI Matching Algorithm")
c.n("s", "term", 1, 0, "Start: new lost report, or new station photos of a found item")
c.n("emb", "proc", 1, 1, "Compute embeddings: description (multilingual CLIP text), owner photos (DINOv2), station photos (CLIP and DINOv2)")
c.n("cand", "proc", 1, 2, "Select candidates: same category, item in a locker or at the office")
c.n("any", "dec", 1, 3, "Any candidates?")
c.n("wait", "proc", 2.1, 3, "Keep the lost report open; retry when new items arrive")
c.n("score", "proc", 1, 4, "For each candidate: text score and image score by cosine similarity (best photo pair)")
c.n("thr", "dec", 1, 5, "Score above its threshold [ ]?")
c.n("drop", "proc", 2.1, 5, "Discard the candidate")
c.n("save", "proc", 1, 6, "Save a Match with its score and method: text, image or both")
c.n("rank", "proc", 1, 7, "Rank the matches and keep the top [ ]")
c.n("tell", "proc", 1, 8, "Set the lost report to possible match; notify the owner without showing any photo")
c.n("end", "term", 1, 9, "End")
c.e("s", "emb"); c.e("emb", "cand"); c.e("cand", "any")
c.n("end2", "term", 2.1, 4, "End")
c.e("any", "wait", "side", "No"); c.e("wait", "end2")
c.e("any", "score", "v", "Yes"); c.e("score", "thr")
c.e("thr", "drop", "side", "No"); c.e("drop", "rank", "vjoin")
c.e("thr", "save", "v", "Yes"); c.e("save", "rank"); c.e("rank", "tell"); c.e("tell", "end")

# ============================================================ 5. Verification
c = chart("alg_5_verification", "Ownership Verification Algorithm")
c.n("s", "term", 1, 0, "Start: owner continues to verification")
c.n("q", "proc", 1, 1, "Build open questions from templates, using only the finder-confirmed facts")
c.n("ans", "io", 1, 2, "Owner answers: free text, or choices for colour and location")
c.n("norm", "proc", 1, 3, "Normalise the text: Arabic forms, dialect dictionary, Arabizi conversion")
c.n("rules", "proc", 1, 4, "Rules extract facts: colour, part, brand, mark, location")
c.n("found", "dec", 1, 5, "Facts found?")
c.n("llm", "proc", 2.1, 5, "Language model extracts the facts from the answer")
c.n("cmp", "proc", 1, 6, "Fixed rules compare them with the confirmed facts: match, mismatch or unclear")
c.n("contra", "dec", 1, 7, "Contradiction on a key fact?")
c.n("rej", "proc", 2.1, 7, "Reject the claim; log the attempt; notify the owner")
c.n("end2", "term", 2.1, 8, "End")
c.n("enough", "dec", 1, 8, "At least [ ] answers match?")
c.n("ok", "proc", 0, 9, "Approve the claim; the owner may collect the item (Section 3.1.10.6)")
c.n("left", "dec", 1, 9.15, "Questions left?")
c.n("more", "proc", 2.1, 9.15, "Ask another question")
c.n("adm", "proc", 1, 10.3, "Send the claim to an admin for review")
c.n("end", "term", 1, 11.3, "End")
c.e("s", "q"); c.e("q", "ans"); c.e("ans", "norm"); c.e("norm", "rules"); c.e("rules", "found")
c.e("found", "llm", "side", "No"); c.e("llm", "cmp", "vjoin")
c.e("found", "cmp", "v", "Yes"); c.e("cmp", "contra")
c.e("contra", "rej", "side", "Yes"); c.e("rej", "end2")
c.e("contra", "enough", "v", "No")
c.e("enough", "ok", "h", "Yes"); c.e("ok", "end", "vjoin")
c.e("enough", "left", "v", "No")
c.e("left", "more", "side", "Yes"); c.e("more", "ans", "loop", side="right", lane=2.65)
c.e("left", "adm", "v", "No"); c.e("adm", "end")

# ============================================================ 6. Locker unlock
c = chart("alg_6_unlock", "Locker Unlock and Pickup Algorithm")
c.n("s", "term", 1, 0, "Start")
c.n("scan", "io", 1, 1, "Approved owner, or admin, scans the fixed QR on the locker door")
c.n("req", "proc", 1, 2, "App sends the locker code and the user's token to the backend over HTTPS")
c.n("auth", "dec", 1, 3, "User authorised for this locker?")
c.n("deny", "proc", 2.1, 3, "Refuse and log a denied LockerEvent")
c.n("pub", "proc", 1, 4, "Backend publishes an unlock command to the locker's MQTT topic (TLS and token)")
c.n("tok", "dec", 1, 5, "ESP32: command token valid?")
c.n("ign", "proc", 2.1, 5, "Ignore the command and report an error")
c.n("pulse", "proc", 1, 6, "ESP32 sets GPIO26 high: the MOSFET powers the lock for [ ] seconds, then turns it off")
c.n("ack", "dec", 1, 7, "Acknowledgement within [ ] seconds?")
c.n("nc", "proc", 2.1, 7, "App shows: locker not connected; log the event")
c.n("take", "proc", 1, 8, "Owner takes the item and pushes the door shut; the slam latch relocks")
c.n("done", "proc", 1, 9, "Mark the item collected: free the locker, close the report, thank the finder")
c.n("end", "term", 1, 10, "End")
c.e("s", "scan"); c.e("scan", "req"); c.e("req", "auth")
c.e("auth", "deny", "side", "No"); c.e("deny", "end", "loop", side="right", lane=2.85)
c.e("auth", "pub", "v", "Yes"); c.e("pub", "tok")
c.e("tok", "ign", "side", "No"); c.e("ign", "end", "loop", side="right", lane=2.85)
c.e("tok", "pulse", "v", "Yes"); c.e("pulse", "ack")
c.e("ack", "nc", "side", "No"); c.e("nc", "end", "loop", side="right", lane=2.85)
c.e("ack", "take", "v", "Yes"); c.e("take", "done"); c.e("done", "end")

# ============================================================ 7. Communication
c = chart("alg_7_communication", "Communication Protocol Algorithm")
c.n("s", "term", 1, 0, "Start: device powers on")
c.n("type", "dec", 1, 1, "Device type?")
c.n("pw", "proc", 0, 2, "Station (Raspberry Pi): connect to Wi-Fi")
c.n("pa", "proc", 0, 3, "Authenticate to the backend over HTTPS with the station key")
c.n("px", "proc", 0, 4, "Exchange data: session QR, photos, heartbeat")
c.n("pl", "dec", 0, 5, "Connection lost?")
c.n("ew", "proc", 2, 2, "Locker (ESP32): connect to Wi-Fi")
c.n("em", "proc", 2, 3, "Connect to the MQTT broker over TLS with the device token")
c.n("es", "proc", 2, 4, "Subscribe to its own command topic; publish a heartbeat")
c.n("el", "dec", 2, 5, "Connection lost?")
c.n("ec", "dec", 2, 6, "Unlock command received?")
c.n("ex", "proc", 2, 7, "Check the token, run the command, publish an acknowledgement")
c.e("s", "type")
c.e("type", "pw", "h", "Station"); c.e("type", "ew", "h", "Locker")
c.e("pw", "pa"); c.e("pa", "px"); c.e("px", "pl")
c.e("pl", "px", "loop", "No", side="right", lane=0.75)
c.e("pl", "pw", "loop", "Yes: retry", side="left", lane=-0.75)
c.e("ew", "em"); c.e("em", "es"); c.e("es", "el")
c.e("el", "ew", "loop", "Yes: retry", side="right", lane=2.75)
c.e("el", "ec", "v", "No")
c.e("ec", "ex", "v", "Yes"); c.e("ec", "es", "loop", "No", side="left", lane=1.25)
c.e("ex", "es", "loop", side="left", lane=1.25)

# ============================================================ 8. Unclaimed items
c = chart("alg_8_unclaimed", "Unclaimed Item Algorithm")
c.n("s", "term", 1, 0, "Start: daily scheduled check on the backend")
c.n("sel", "proc", 1, 1, "Select found items that are in a locker or at the office")
c.n("age", "proc", 1, 2, "For each item: count the days since it was deposited")
c.n("old", "dec", 1, 3, "Older than [ ] days and not reserved?")
c.n("keep", "proc", 2.1, 3, "Keep the item as it is")
c.n("arch", "proc", 1, 4, "Change the status to archived; notify the admins")
c.n("tell", "proc", 1, 5, "Notify the finder, and the matched owner if there is one")
c.n("inl", "dec", 1, 6, "Is the item in a locker?")
c.n("move", "proc", 0, 7, "Admin opens the locker by scanning its QR and moves the item to the office archive")
c.n("end", "term", 1, 8, "End")
c.e("s", "sel"); c.e("sel", "age"); c.e("age", "old")
c.e("old", "keep", "side", "No"); c.e("keep", "end", "vjoin")
c.e("old", "arch", "v", "Yes"); c.e("arch", "tell"); c.e("tell", "inl")
c.e("inl", "move", "h", "Yes"); c.e("move", "end", "vjoin")
c.e("inl", "end", "v", "No")

if __name__ == "__main__":
    for ch in CHARTS:
        ch.png()
        ch.drawio()
        print(f"{ch.name}: {ch.width}x{ch.height}")
