#!/usr/bin/env python3
"""
Find the text blocks in the staff-credit pictures (p_staf*.bmp used by ava041): rows of text, split into
clusters by wide gaps. Writes work/credits/blocks.tsv (pic, k, x, y, w, h) and a zoomed contact image per picture
with the block numbers, for transcribing. Usage: creditblocks.py
"""
import os
import sys

from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from uipic import Pic  # noqa: E402

ROOT = os.path.dirname(HERE)
# the ending (ava041) stacks these pictures into strips (setCell x 104, y one after the other)
GROUPS = {"cast": ["cast1", "cast2", "cast3"], "art": ["art"],
          "ps2": ["ps21", "ps22", "ps23", "ps24", "ps25", "ps26"],
          "prod": ["prod1", "prod2", "prod3", "prod4"], "pro2": ["pro2"], "cg": ["cg1", "cg2"],
          "sond": ["sond1", "sond2"], "prip": ["prip"], "anno": ["anno"], "take": ["take"], "hasi": ["hasi"],
          "copy": ["copy"]}


class Strip:
    """the pictures of a group, one under the other"""

    def __init__(self, group):
        self.pics = [Pic("p_staf%s.bmp" % n) for n in GROUPS[group]]
        self.w = max(p.w for p in self.pics)
        self.h = sum(p.h for p in self.pics)
        self.green = max(self.pics[0].im.getcolors(1 << 20))[1]
        self.im = Image.new("RGB", (self.w, self.h), self.green)
        self.tops = []
        y = 0
        for p in self.pics:
            self.im.paste(p.im, (0, y))
            self.tops.append(y)
            y += p.h
        self.px = self.im.load()

    def put_back(self):
        for y, p in zip(self.tops, self.pics):
            p.im.paste(self.im.crop((0, y, p.w, y + p.h)), (0, 0))
            p.px = p.im.load()


def blocks(p, gap=14):
    g = p.green
    ink = [[p.px[x, y] != g for x in range(p.w)] for y in range(p.h)]
    rows = [any(r) for r in ink]
    bands, y = [], 0
    while y < p.h:
        if rows[y]:
            y0 = y
            while y < p.h and (rows[y] or (y + 1 < p.h and rows[y + 1]) or (y + 2 < p.h and rows[y + 2])):
                y += 1
            bands.append((y0, y))
        y += 1
    out = []
    for y0, y1 in bands:
        cols = [any(ink[y][x] for y in range(y0, y1)) for x in range(p.w)]
        x = 0
        while x < p.w:
            if cols[x]:
                x0 = x
                run = 0
                while x < p.w and run < gap:
                    run = 0 if cols[x] else run + 1
                    x += 1
                out.append((x0, y0, x - run - x0, y1 - y0))
            x += 1
    return out


def main():
    d = os.path.join(ROOT, "work", "credits")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "blocks.tsv"), "w", encoding="utf-8") as f:
        f.write("pic\tk\tx\ty\tw\th\n")
        for n in GROUPS:
            p = Strip(n)
            bl = blocks(p)
            im = p.im.copy()
            dr = ImageDraw.Draw(im)
            for k, (x, y, w, h) in enumerate(bl):
                f.write("%s\t%d\t%d\t%d\t%d\t%d\n" % (n, k, x, y, w, h))
                dr.rectangle((x - 1, y - 1, x + w, y + h), outline=(255, 0, 255))
                dr.text((max(0, x - 16), y), str(k), fill=(255, 0, 0))
            # contact sheets: the strip cut into pieces of 400 rows, 2x zoom, only rows with text
            ys = sorted(set(y for _x, y, _w, _h in bl))
            k = 0
            y0 = 0
            while y0 < p.h:
                piece = im.crop((0, y0, 512, min(p.h, y0 + 400)))
                if any(y0 <= y < y0 + 400 for y in ys):
                    piece.resize((1024, piece.height * 2), Image.NEAREST).save(os.path.join(d, "%s_%d.png" % (n, k)))
                    k += 1
                y0 += 380
            print(n, len(bl), k)


if __name__ == "__main__":
    main()
