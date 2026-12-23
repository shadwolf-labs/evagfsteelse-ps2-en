"""Text cards that are full-screen background pictures (packs p_NAME.bmp + loose halves p_NAMEa/b.bmp, 24-bit):
  p_c106   time card  そして、日曜日の朝            -> "And then," / "Sunday morning" (as the PS1 project's AVA026_3)
  p_c143t  caption    新兵器・垂直式使徒キャッチャー  -> "New Weapon: Vertical Angel Catcher", drawn on p_c143
           (the same picture without the caption), so no Japanese is left under it.
Same Times New Roman Bold look as our other cards (uispec.py CARDS). The screen shows picture columns 40-679.
  python -X utf8 tools/piccards.py   -> work/signs/cards_preview.png
"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from uipic import Pack, Pic  # noqa: E402

ROOT = os.path.dirname(HERE)
SERIF_B = r"C:\Windows\Fonts\timesbd.ttf"
K = 4


def glyphs(s, size, sx=1.0):
    """white-on-black L image of s, drawn at 4x and scaled down (sx < 1 squeezes)"""
    f = ImageFont.truetype(SERIF_B, size * K)
    asc, desc = f.getmetrics()
    t = Image.new("L", (int(f.getlength(s)) + 8 * K, asc + desc), 0)
    ImageDraw.Draw(t).text((0, 0), s, font=f, fill=255)
    t = t.crop(t.getbbox())
    return t.resize((max(1, int(t.width * sx / K)), max(1, t.height // K)), Image.LANCZOS)


def put(img, a, x, y, edge=0):
    """paint white letters a at (x, y); edge > 0 adds a dark outline that wide"""
    if edge:
        pad = edge + 1
        big = Image.new("L", (a.width + 2 * pad, a.height + 2 * pad), 0)
        big.paste(a, (pad, pad))
        e = big.filter(ImageFilter.MaxFilter(2 * edge + 1)).filter(ImageFilter.GaussianBlur(0.6))
        img.paste((16, 16, 24), (x - pad, y - pad), e)
    img.paste((255, 255, 255), (x, y), a)


def c106(base):
    img = Image.new("RGB", base.size, (0, 0, 0))
    put(img, glyphs("And then,", 40), 84, 92)
    b = glyphs("Sunday morning", 62)
    put(img, b, 630 - b.width, 196)          # right edge inside the TV-safe area
    return img


def c143t(base):
    img = _whole(Pack("p_c143.bmp").parts)
    a = glyphs("New Weapon: Vertical Angel Catcher", 44, sx=0.86)
    if a.width > 560:                                   # x 80-640: inside the TV-safe area
        a = a.resize((560, a.height), Image.LANCZOS)
    put(img, a, 360 - a.width // 2, 303, edge=3)
    return img


CARDS = {"c106": c106, "c143t": c143t}


def _whole(parts):
    im = Image.new("RGB", (sum(p.w for p in parts), max(p.h for p in parts)))
    x = 0
    for p in parts:
        im.paste(p.im, (x, 0))
        x += p.w
    return im


def _put(parts, im):
    x = 0
    for p in parts:
        p.im = im.crop((x, 0, x + p.w, p.h))
        p.px = p.im.load()
        x += p.w


_cache = {}


def build_one(name):
    if name not in _cache:
        pk = Pack("p_%s.bmp" % name)
        before = _whole(pk.parts)
        after = CARDS[name](before)
        _put(pk.parts, after)
        out = {pk.name: pk}
        halves = [Pic("p_%s%s.bmp" % (name, h)) for h in "ab"]
        _put(halves, after)
        for p in halves:
            out[p.name] = p
        _cache[name] = (out, before, after)
    return _cache[name]


def specs():
    s = {}
    for n in CARDS:
        for k in ["p_%s.bmp" % n, "p_%sa.bmp" % n, "p_%sb.bmp" % n]:
            s[k] = (lambda n=n, k=k: build_one(n)[0][k])
    return s


if __name__ == "__main__":
    rows = []
    for n in CARDS:
        _, b, a = build_one(n)
        rows.append(np.concatenate([np.asarray(b.crop((0, 0, 720, 360))), np.zeros((360, 6, 3), np.uint8),
                                    np.asarray(a.crop((0, 0, 720, 360)))], 1))
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(ROOT, "work", "signs", "cards_preview.png"))
    print("ok:", ", ".join(CARDS))
