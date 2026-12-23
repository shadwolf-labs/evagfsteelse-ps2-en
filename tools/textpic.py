#!/usr/bin/env python3
"""
Draw an English subtitle into the game's subtitle picture format: 512x256 8-bit BMP, green (0,255,0) = see-through,
white anti-aliased text on a black box, rows 0-19 for line 1 and 20-39 for line 2 (both shown by the game,
tested 2026-12-21; the second line ends at PS2 screen line ~421 of 448, inside the TV-safe area).

Font: Cabin Condensed Bold (SIL OFL, as in the PS1 Girlfriend of Steel), SIZE px. Text wraps at spaces into at
most 2 lines of MAXW px ('|' forces a break). Lines whose Japanese overflowed (overflow width W > 0): the game
draws the main strip plus W px of the overflow strip and centres both, so our text is centred at (512 + W) / 2
and the overflow strip stays empty.

Usage: textpic.py OUT.png "text" [overflow]     (preview)
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bmp8  # noqa: E402

FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")
SYMBOLS = r"C:\Windows\Fonts\seguisym.ttf"   # only for the characters in FALLBACK (drawn as pixels)
FALLBACK = set("♪♥")    # • (T•RIDEN•T) is in Cabin, as on the PS1
SIZE = 17
SS = 4                    # supersampling
W, H = 512, 256
MAXW = 496                # usable width of one line (8 px margin each side)
LINE_H = 20
PAL = [(0, 0, 0), (255, 255, 255), (0, 255, 0)] + [(v, v, v) for v in range(16, 256, 16)][:15]
_font = {}


def font(size=SIZE, sym=False):
    if (size, sym) not in _font:
        _font[(size, sym)] = ImageFont.truetype(SYMBOLS if sym else FONT, size * SS)
    return _font[(size, sym)]


def runs(text):
    """split into [is_symbol, text] runs"""
    out = []
    for c in text:
        s = c in FALLBACK
        if out and out[-1][0] == s:
            out[-1][1] += c
        else:
            out.append([s, c])
    return out


def width(text, size=SIZE):
    return sum(font(size, s).getlength(t) for s, t in runs(text)) / SS


def wrap(text, maxw=MAXW, size=SIZE):
    """Up to 2 lines. Prefers one line; else the most balanced break at a space. Returns (lines, ok)."""
    if "|" in text:
        lines = [t.strip() for t in text.split("|")]
        return lines, len(lines) <= 2 and all(width(l, size) <= maxw for l in lines)
    if width(text, size) <= maxw:
        return [text], True
    words = text.split(" ")
    best = None
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        wa, wb = width(a, size), width(b, size)
        if wa <= maxw and wb <= maxw:
            score = abs(wa - wb) + (0 if a[-1] in ",.!?;:-" else 40)
            if best is None or score < best[0]:
                best = (score, [a, b])
    if best:
        return best[1], True
    return [text], False


def render(text, overflow=0, size=SIZE):
    """-> BMP bytes (8-bit, game layout)."""
    maxw = MAXW - overflow
    lines, ok = wrap(text, maxw, size)
    if not ok:
        raise ValueError(f"does not fit in 2 lines of {maxw}px: {text}")
    cx = (W + overflow) / 2
    big = Image.new("L", (W * SS, (LINE_H * 2) * SS), 0)
    d = ImageDraw.Draw(big)
    boxes = []
    for i, line in enumerate(lines):
        lw = width(line, size)
        x0 = round(cx - lw / 2)
        y = i * LINE_H
        # baseline so that the cap height sits in the middle of the 20-px row
        x = x0 * SS
        for sym, t in runs(line):
            d.text((x, (y + 15) * SS), t, font=font(size, sym), fill=255, anchor="ls")
            x += font(size, sym).getlength(t)
        boxes.append((max(0, x0 - 3), y, min(W - 1, round(x0 + lw) + 3), y + LINE_H - 1))
    small = big.resize((W, LINE_H * 2), Image.LANCZOS)
    px = bytearray([2]) * (W * H)
    sp = small.load()
    for (x0, y0, x1, y1) in boxes:
        if len(boxes) == 2:   # one box covering both lines, as wide as the wider line
            x0 = min(b[0] for b in boxes)
            x1 = max(b[2] for b in boxes)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                a = sp[x, y]
                px[y * W + x] = 0 if a < 12 else 1 if a > 243 else 3 + min(14, max(0, (a - 8) // 16))
    if len(boxes) == 2:   # fill the gap between the two boxes' rows (none: rows 0-19 and 20-39 touch)
        pass
    return bmp8.write(W, H, PAL, bytes(px))


def preview(bmp, out):
    import io
    Image.open(io.BytesIO(bmp)).convert("RGB").crop((0, 0, W, 48)).resize((W * 2, 96), Image.NEAREST).save(out)


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    preview(render(argv[1], int(argv[2]) if len(argv) > 2 else 0), argv[0])
    print(wrap(argv[1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
