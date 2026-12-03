"""Black-and-white figures for report 3.1.10.9 Neural Network Background.

Writes nn_ann.png, nn_cnn.png and nn_vit.png.  Run:  python diagrams/nn_background.py
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent
S = 2
F = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 19 * S)
FS = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 16 * S)
FB = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", 19 * S)


class Canvas:
    def __init__(self, w, h):
        self.img = Image.new("RGB", (w * S, h * S), "white")
        self.d = ImageDraw.Draw(self.img)

    def rect(self, x, y, w, h, width=2, fill="white"):
        self.d.rectangle([x * S, y * S, (x + w) * S, (y + h) * S], outline="black", width=width * S, fill=fill)

    def line(self, pts, width=2):
        self.d.line([(a * S, b * S) for a, b in pts], fill="black", width=max(1, int(width * S)))

    def arrow(self, x1, y1, x2, y2):
        self.line([(x1, y1), (x2, y2)])
        ln = max(((x2 - x1) ** 2 + (y2 - y1) ** 2) ** 0.5, 1)
        ux, uy = (x2 - x1) / ln, (y2 - y1) / ln
        self.d.polygon([(x2 * S, y2 * S), ((x2 - 12 * ux + 6 * uy) * S, (y2 - 12 * uy - 6 * ux) * S),
                        ((x2 - 12 * ux - 6 * uy) * S, (y2 - 12 * uy + 6 * ux) * S)], fill="black")

    def circle(self, x, y, r):
        self.d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], outline="black", width=2 * S, fill="white")

    def text(self, x, y, t, font=F):
        lines = t.split("\n")
        lh = font.size / S * 1.25
        y0 = y - (len(lines) - 1) * lh / 2
        for i, line in enumerate(lines):
            self.d.text((x * S, (y0 + i * lh) * S), line, font=font, fill="black", anchor="mm")

    def save(self, name):
        self.img.save(OUT / name, dpi=(200, 200))
        print(name, self.img.size)


def ann():
    c = Canvas(900, 470)
    layers = [(110, 4, "Input layer"), (340, 5, "Hidden layer 1"), (560, 5, "Hidden layer 2"), (790, 3, "Output layer")]
    pos = []
    for x, n, _ in layers:
        gap = 72
        top = 200 - (n - 1) * gap / 2
        pos.append([(x, top + i * gap) for i in range(n)])
    for a, b in zip(pos, pos[1:]):
        for p in a:
            for q in b:
                c.line([p, q], width=0.6)
    for layer in pos:
        for x, y in layer:
            c.circle(x, y, 20)
    for x, _, name in layers:
        c.text(x, 430, name, FB)
    c.save("nn_ann.png")


def stack(c, x, y, w, h, n, off=9):
    """n feature maps drawn as offset rectangles."""
    for i in range(n - 1, -1, -1):
        c.rect(x + i * off, y - i * off, w, h)


def cnn():
    c = Canvas(1240, 400)
    mid = 190
    c.rect(30, mid - 80, 130, 160)
    c.text(95, mid, "Input\nimage")
    c.arrow(165, mid, 215, mid)
    stack(c, 222, mid - 65, 95, 130, 4)
    c.arrow(355, mid, 405, mid)
    stack(c, 412, mid - 45, 70, 95, 4)
    c.arrow(522, mid, 572, mid)
    stack(c, 580, mid - 35, 55, 75, 6)
    c.arrow(690, mid, 740, mid)
    stack(c, 748, mid - 24, 38, 50, 6)
    c.arrow(840, mid, 890, mid)
    c.rect(897, mid - 105, 40, 210)
    c.arrow(942, mid, 1000, mid)
    c.rect(1008, mid - 70, 200, 140)
    c.text(1108, mid, "Output:\nclass or\nfeature vector")
    for x, t in [(280, "Convolution\n+ ReLU"), (465, "Pooling"), (635, "Convolution\n+ ReLU"), (790, "Pooling"),
                 (917, "Fully\nconnected")]:
        c.text(x, 345, t)
    c.save("nn_cnn.png")


def vit():
    c = Canvas(1240, 430)
    mid = 185
    x0, y0, cell = 30, mid - 75, 50
    for i in range(3):
        for j in range(3):
            c.rect(x0 + i * cell, y0 + j * cell, cell, cell)
    c.text(105, 345, "Image split\ninto patches")
    c.arrow(188, mid, 235, mid)
    for k in range(5):
        c.rect(245, mid - 110 + k * 46, 40, 34)
    c.text(265, mid + 135, "...")
    c.text(265, 370, "Patch\nsequence")
    c.arrow(292, mid, 340, mid)
    c.rect(348, mid - 75, 220, 150)
    c.text(458, mid, "Linear projection\n+\nposition\nembeddings")
    c.arrow(570, mid, 620, mid)
    c.rect(628, mid - 120, 320, 240)
    c.text(788, mid - 95, "Transformer encoder", FB)
    c.rect(658, mid - 62, 260, 62)
    c.text(788, mid - 31, "Self-attention")
    c.rect(658, mid + 22, 260, 62)
    c.text(788, mid + 53, "Feed-forward network")
    c.arrow(788, mid, 788, mid + 22)
    c.text(788, mid + 103, "repeated several times", FS)
    c.arrow(950, mid, 1000, mid)
    c.rect(1008, mid - 60, 200, 120)
    c.text(1108, mid, "Image\nembedding\nvector")
    c.save("nn_vit.png")


if __name__ == "__main__":
    ann()
    cnn()
    vit()
