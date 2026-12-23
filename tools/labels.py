#!/usr/bin/env python3
"""
Redraw the label atlases txt_move.bmp / txt_sel.bmp (move destinations, choices) in English.
Each label keeps the rectangle the program gives it (tools/spritetab.py); the English is drawn left-aligned in it,
white with a dark edge on green (see-through), like the Japanese; too-wide text is squeezed sideways (at least
MINSQ) and then made smaller.  Text: script/en/labels.tsv.
Usage: labels.py [preview-dir]       -> returns {name: bmp bytes} via build()
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import bmp8  # noqa: E402
import spritetab  # noqa: E402
import textpic  # noqa: E402

SIZE = 23
SS = 4
MINSQ = 0.78
LEFT = 6
ATLAS = {"txt_move.bmp": (0x130830, 0x130ed0), "txt_sel.bmp": (0x130ef0, 0x131190)}   # record offsets (first, last), checked against the Japanese pictures
PAL = [(0, 0, 0), (255, 255, 255), (0, 255, 0)] + [(v, v, v) for v in range(16, 256, 16)][:15]


def table():
    d = {}
    for line in open(os.path.join(ROOT, "script", "en", "labels.tsv"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        ja, en = line.rstrip("\n").split("\t")
        d[ja] = en
    return d


def draw_label(text, w, h):
    """-> list of rows of palette indexes (h x w)"""
    size = SIZE
    while True:
        tw = textpic.width(text, size)
        sq = min(1.0, (w - 6) / tw) if tw else 1.0
        if sq >= MINSQ or size <= 14:
            break
        size -= 1
    f = textpic.font(size)
    big = Image.new("L", (int(tw * SS) + 8 * SS, h * SS), 0)
    asc, desc = f.getmetrics()
    y = (h * SS - (asc + desc)) // 2 + SS
    ImageDraw.Draw(big).text((4 * SS, y), text, font=f, fill=255)
    nw = max(1, round(big.width * sq / SS))
    a = big.resize((nw, h), Image.LANCZOS)
    edge = a.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3))
    out = [[2] * w for _ in range(h)]
    x0 = max(0, min(LEFT - 4, w - nw))   # left-aligned like the Japanese (text starts ~6 px in)
    for yy in range(h):
        for xx in range(nw):
            X = x0 + xx
            if not 0 <= X < w:
                continue
            if edge.getpixel((xx, yy)):
                v = a.getpixel((xx, yy))
                out[yy][X] = 0 if v < 8 else (1 if v > 247 else 3 + min(14, v // 17))
    return out, sq, size


def build(preview=None):
    en = table()
    d = open(spritetab.ELF, "rb").read()
    recs = spritetab.scan(d)
    res = {}
    for name, (lo, hi) in ATLAS.items():
        px = [[2] * 512 for _ in range(512)]
        done = set()
        for o, x, y, w, h, ja in recs:
            if not lo <= o <= hi or (x, y) in done:
                continue
            done.add((x, y))
            t = en[ja.strip("　 ")]
            rows, sq, size = draw_label(t, w, h)
            if sq < 0.9 or size < SIZE:
                print("  %s %-34s w=%d squeeze=%.2f size=%d" % (name, t, w, sq, size))
            for yy in range(h):
                px[y + yy][x:x + w] = rows[yy]
        res[name] = bmp8.write(512, 512, PAL, bytes(i for r in px for i in r))
        if preview:
            im = Image.new("RGB", (512, 512))
            im.putdata([PAL[i] for r in px for i in r])
            im.save(os.path.join(preview, name[:-4] + ".png"))
    return res


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "work", "labels")
    os.makedirs(out, exist_ok=True)
    build(out)
