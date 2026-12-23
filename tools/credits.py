#!/usr/bin/env python3
"""
Redraw the staff credits of the ending (p_staf*.bmp, see tools/creditblocks.py) in English from
script/en/credits.tsv: each listed block is erased to the see-through green and the English is written in its
place in white Times New Roman Bold with a black edge (the look of the original lettering).
build() -> {AFS name: Pic}. Usage: credits.py  (writes work/credits/en_GROUP.png previews)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from creditblocks import GROUPS, Strip, blocks  # noqa: E402

ROOT = os.path.dirname(HERE)
FONT = r"C:\Windows\Fonts\timesbd.ttf"
SS = 4
SIZE = 21            # px; the Japanese glyphs are about 25 px
RIGHT = 490          # the strip is drawn at screen x 104: picture x 490 = screen 594, inside the TV-safe area


def items():
    out = []
    for line in open(os.path.join(ROOT, "script", "en", "credits.tsv"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        f = line.rstrip("\n").split("\t")
        out.append((f[0], [int(b) for b in f[1].split(",")], f[2], f[4]))
    return out


def label(text, size, maxw):
    """-> (L mask of the letters, L mask of the edge), at most maxw wide (squeezed, then smaller)"""
    while True:
        f = ImageFont.truetype(FONT, size * SS)
        w = int(f.getlength(text)) // SS + 4
        sq = min(1.0, maxw / w)
        if sq >= 0.8 or size <= 14:
            break
        size -= 1
    asc, desc = f.getmetrics()
    big = Image.new("L", (w * SS + 8 * SS, (asc + desc) + 4 * SS), 0)
    ImageDraw.Draw(big).text((4 * SS, 2 * SS), text, font=f, fill=255)
    a = big.resize((max(1, round(big.width * sq / SS)), big.height // SS), Image.LANCZOS)
    bb = a.getbbox() or (0, 0, 1, 1)
    a = a.crop((bb[0] - 2, 0, bb[2] + 2, a.height))
    a = a.point(lambda v: (v + 8) // 17 * 17)          # 16 levels: the 8-bit palette stays exact
    # the black edge covers every pixel the letters touch (no letter pixel may be blended with the green)
    e = a.point(lambda v: 255 if v > 0 else 0).filter(ImageFilter.MaxFilter(3))
    cap = int(size * 0.66)                  # cap height: used to centre the line on the Japanese line
    base = 2 + asc // SS                    # baseline row in a
    return a, e, base, cap


def draw_group(g):
    st = Strip(g)
    bl = blocks(st)
    for grp, nums, align, en in items():
        if grp != g:
            continue
        size = int(align[1:]) if align[1:].isdigit() else SIZE       # e.g. l18 = left-aligned, 18 px
        align = align[:1]
        rs = [bl[n] for n in nums]
        x0 = min(r[0] for r in rs)
        y0 = min(r[1] for r in rs)
        x1 = max(r[0] + r[2] for r in rs)
        y1 = max(r[1] + r[3] for r in rs)
        for x, y, w, h in rs:
            ImageDraw.Draw(st.im).rectangle((x - 1, y - 1, x + w, y + h), fill=st.green)
        lines = en.split("|")
        lh = max(22.0, (y1 - y0) / len(lines))
        ytop = (y0 + y1) / 2 - lh * len(lines) / 2
        cx = (x0 + x1) / 2
        left_col = cx < 240 and align != "^"
        # the name column on the same rows: a role must stay left of it
        xr = min([bx for bx, by, bw, bh in bl if bx > x1 and by < y1 + 4 and by + bh > y0 - 4] + [RIGHT])
        # the role on the same rows (for a name): a long name may start further left, but stays clear of it
        xl = max([bx + bw for bx, by, bw, bh in bl if bx + bw < x0 and by < y1 + 4 and by + bh > y0 - 4] + [x0 - 56])
        room = max(0, x0 - (xl + 24))
        for k, t in enumerate(lines):
            if align == "^":
                maxw, mode = 470, "c"
                ax = 248
            elif align == "c":
                maxw, mode, ax = 504 - x0 if x0 > 200 else 500, "c", cx
                maxw = min(maxw, 2 * min(cx - 4, RIGHT - cx))
            elif align == "l" or not left_col:
                maxw, mode, ax = RIGHT - x0 + (0 if align == "l" else room), "l", x0
            elif g == "cast":
                maxw, mode, ax = x1 - 4, "r", x1
            else:
                maxw, mode, ax = xr - 14, "c", cx
            a, e, base, cap = label(t, size, maxw)
            if mode == "c" and left_col and align != "c":
                # centred on the Japanese, moved left if it would reach the name column
                ax = min(cx, xr - 12 - a.width / 2)
                ax = max(ax, 4 + a.width / 2)
            mid = ytop + lh * k + lh / 2
            top = round(mid + cap / 2) - base
            left = {"l": ax, "r": ax - a.width, "c": ax - a.width / 2}[mode]
            left = int(round(left))
            if mode == "l" and left + a.width > RIGHT and align != "l":
                left = max(ax - room, RIGHT - a.width)     # a long name starts a little further left
            st.im.paste((0, 0, 0), (left, top), e)
            st.im.paste((255, 255, 255), (left, top), a)
    st.px = st.im.load()
    st.put_back()
    return st


def build():
    out = {}
    for g in GROUPS:
        st = draw_group(g)
        for n, p in zip(GROUPS[g], st.pics):
            out["p_staf%s.bmp" % n] = p
    return out


if __name__ == "__main__":
    d = os.path.join(ROOT, "work", "credits")
    for g in GROUPS:
        st = draw_group(g)
        st.im.save(os.path.join(d, "en_%s.png" % g))
        print(g)
