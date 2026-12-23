r"""Japanese signs in background pictures -> English, as the PS1 Girlfriend of Steel (..\..\Evangelion 1 PSX\
tools/bgsigns.py, docs/DECISIONS.md 14 there): only signs that name a place or are a label the player reads -
赤木博士研究室 "Dr. Akagi's Lab" + 不在 "OUT" (gfront18), 待機用詰所 "Pilot Standby Room" (gfront23), 大浴場
"Baths" (gfront04, the arrow stays), 家庭科室 "Home Ec" (school04), the hospital board title 戦略自衛隊病院
"JSSDF Hospital" (c130 and its copy jibyoin). Street plates, maps, menus and small lists stay as scenery.
The screen shows only picture columns 40-679, so signs cut by that edge get the English in the visible part.
The PS2 backgrounds are the PS1 art redrawn larger (720x360 in a 1024x512 pack of two 512x512 halves, 24-bit).
The game shows the pack p_NAME.bmp; the loose halves p_NAMEa/b.bmp are changed the same way.
mask() and relabel_rgb() are copied from ..\..\Evangelion 1 PSX\tools\menubuttons.py (wipe per row: a line fit
of the plate colour + its grain; English in the colour of the original letters, Cabin Condensed Bold).

  python -X utf8 tools/bgsigns.py      -> work/signs/preview.png (before / after)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from uipic import Pack, Pic  # noqa: E402

ROOT = os.path.dirname(HERE)
FONT = os.path.join(HERE, "fonts", "CabinCondensed-Bold.ttf")
SS = 4

VIS = (40, 680)       # the screen shows picture columns 40-679 (measured in PCSX2 on jibyoin, ava032)
# picture: [(x0, y0, x1, y1, English, size, options)] in the 720x360 picture (x1/y1 exclusive)
SIGNS = {
    "gfront18": [(272, 159, 429, 185, "Dr. Akagi's Lab", 24, {}),          # 赤木博士研究室 door plate
                 (329, 263, 372, 279, "OUT", 18, {})],                    # 不在 tag
    "gfront23": [(302, 143, 459, 171, "Pilot Standby Room", 24, {})],      # 待機用詰所
    "gfront04": [(309, 163, 410, 212, "Baths", 30, {})],                   # 大浴場 (the arrow stays)
    "school04": [(0, 45, 166, 110, "Home Ec", 44, {"light": True, "vis": VIS})],      # 家庭科室
    "c130":     [(526, 131, 720, 162, "JSSDF Hospital", 26, {"vis": (40, 674)})],          # 戦略自衛隊病院 (sign board title)
    "ce011bg":  [(606, 30, 655, 212, "Mess Hall", 40, {"rotate": True})],   # 隊員食堂 plaque (ja002, new in the PS2)
}
SIGNS["jibyoin"] = SIGNS["c130"]


def mask(label, size, w, h, cx, cy, rotate=False):
    """antialiased label (0..1) in a w x h box, centred on (cx, cy); the size shrinks until it fits"""
    while True:
        f = ImageFont.truetype(FONT, int(size * SS))
        bb = ImageDraw.Draw(Image.new("L", (1, 1))).textbbox((0, 0), label, font=f)
        tw, th = (bb[3] - bb[1], bb[2] - bb[0]) if rotate else (bb[2] - bb[0], bb[3] - bb[1])
        if tw <= (w - 2) * SS and th <= (h - 2) * SS:
            break
        size -= 0.5
    m = Image.new("L", (bb[2] - bb[0] + 2 * SS, bb[3] - bb[1] + 2 * SS), 0)
    ImageDraw.Draw(m).text((SS - bb[0], SS - bb[1]), label, font=f, fill=255)
    if rotate:
        m = m.rotate(-90, expand=True)              # reads top to bottom
    big = Image.new("L", (w * SS, h * SS), 0)
    x = int(round(cx * SS - m.width / 2))
    y = int(round(cy * SS - m.height / 2))
    x = min(max(x, 0), w * SS - m.width)
    y = min(max(y, 0), h * SS - m.height)
    big.paste(m, (x, y))
    return np.asarray(big, float).reshape(h, SS, w, SS).mean((1, 3)) / 255, size



def relabel_rgb(rgb, box, rng):
    """rgb (0-255 floats) of the box area -> the same area with the letters wiped and the English drawn"""
    x0, y0, x1, y1, label, size, o = box
    light = o.get("light", False)
    rgb = rgb.astype(float)
    lum = rgb @ [0.3, 0.59, 0.11]
    if light:
        ink = lum > 45
    else:
        # plate brightness per row: the brighter part of the row, taken over nearby rows too (a row can be
        # almost all letter, e.g. a long horizontal stroke)
        p80 = np.percentile(lum, 80, axis=1)
        plate = np.array([p80[max(0, r - 3):r + 4].max() for r in range(len(p80))])
        ink = lum < plate[:, None] - 14

    def grow(m, n):
        for _ in range(n):
            m = m.copy()
            m[1:] |= m[:-1].copy(); m[:-1] |= m[1:].copy(); m[:, 1:] |= m[:, :-1].copy(); m[:, :-1] |= m[:, 1:].copy()
        return m
    g = grow(ink, 2)            # letters + their soft edges: wiped
    far = ~grow(ink, 3)         # plate pixels well away from the letters: the colour samples
    for r in range(far.shape[0]):   # ...but not bits of the frame or highlights caught in the area
        if far[r].sum() >= 3:
            med = np.median(rgb[r, far[r]], 0)
            far[r] &= np.abs(rgb[r] - med).sum(-1) < 40
    ys, xs = np.nonzero(ink)
    cy, cx = (ys.min() + ys.max() + 1) / 2, (xs.min() + xs.max() + 1) / 2
    inkcol = rgb[ink][np.argsort(lum[ink])]
    col = inkcol[-max(1, len(inkcol) // 4):].mean(0) if light else inkcol[:max(1, len(inkcol) // 10)].mean(0)
    # wipe: per row, a line through the plate pixels + that row's grain
    bg = rgb.copy()
    xx = np.arange(x1 - x0)
    hw = x1 - x0
    todo = np.zeros_like(g)                   # letter pixels with no clean plate on their row
    grain = []
    for r in range(y1 - y0):
        ok = far[r]
        if ok.sum() >= max(6, hw // 4):
            if xx[ok].min() < hw / 3 and xx[ok].max() > hw * 2 / 3:    # samples on both sides: a slope
                A = np.stack([xx[ok], np.ones(ok.sum())], 1)
                coef, *_ = np.linalg.lstsq(A, rgb[r, ok], rcond=None)
                fit = np.stack([xx, np.ones(hw)], 1) @ coef
            else:                                                   # one side only: flat
                fit = np.repeat(np.median(rgb[r, ok], 0)[None], hw, 0)
            res = np.clip(rgb[r, ok] - fit[ok], -12, 12) * 0.7
            grain.append(res)
            bg[r, g[r]] = fit[g[r]] + res[rng.integers(0, len(res), g[r].sum())]
        else:
            todo[r] = g[r]
    if todo.any():                             # fill those from all around (smooth), then add grain
        for _ in range(400):
            p = np.pad(bg, ((1, 1), (1, 1), (0, 0)), mode="edge")
            avg = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4
            bg[todo] = avg[todo]
        if grain:
            res = np.concatenate(grain)
            bg[todo] += res[rng.integers(0, len(res), todo.sum())]
    if "vis" in o:     # (PS2) only part of the box is on screen: fit and centre the English in that part
        v0, v1 = max(o["vis"][0], x0) - x0, min(o["vis"][1], x1) - x0
        part, size = mask(label, size, v1 - v0, y1 - y0, (v1 - v0) / 2, cy, o.get("rotate", False))
        a = np.zeros((y1 - y0, x1 - x0))
        a[:, v0:v1] = part
    else:
        a, size = mask(label, size, x1 - x0, y1 - y0, cx, cy, o.get("rotate", False))
    a = np.clip(a * 1.25, 0, 1)                # firmer strokes at this small size (as choicepics.py)
    if "color" in o:
        col = np.array(o["color"], float)
    return bg * (1 - a[..., None]) + col * a[..., None], size




def repaint(img, boxes, seed):
    """img: RGB PIL image of the whole picture -> repainted copy"""
    rng = np.random.default_rng(seed)
    a = np.asarray(img, float).copy()
    for b in boxes:
        x0, y0, x1, y1 = b[:4]
        out, _ = relabel_rgb(a[y0:y1, x0:x1], b, rng)
        a[y0:y1, x0:x1] = out
    return Image.fromarray(np.clip(np.rint(a), 0, 255).astype(np.uint8))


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
    """{AFS name: Pack or Pic} for one background: the pack and its loose halves"""
    if name in _cache:
        return _cache[name]
    seed = sorted(SIGNS).index(name) + 1
    pk = Pack("p_%s.bmp" % name)
    before = _whole(pk.parts)
    _put(pk.parts, repaint(before, SIGNS[name], seed))
    out = {pk.name: pk}
    halves = [Pic("p_%s%s.bmp" % (name, h)) for h in "ab"]
    _put(halves, repaint(_whole(halves), SIGNS[name], seed))
    for p in halves:
        out[p.name] = p
    _cache[name] = (out, before, _whole(pk.parts))
    return _cache[name]


def specs():
    """{AFS name: function -> Pic/Pack} for tools/uispec.py"""
    s = {}
    for n in SIGNS:
        for k in ["p_%s.bmp" % n, "p_%sa.bmp" % n, "p_%sb.bmp" % n]:
            s[k] = (lambda n=n, k=k: build_one(n)[0][k])
    return s


if __name__ == "__main__":
    rows = []
    for n in SIGNS:
        _, before, after = build_one(n)
        rows.append(np.concatenate([np.asarray(before.crop((0, 0, 720, 360))), np.zeros((360, 6, 3), np.uint8),
                                    np.asarray(after.crop((0, 0, 720, 360)))], 1))
    os.makedirs(os.path.join(ROOT, "work", "signs"), exist_ok=True)
    Image.fromarray(np.concatenate(rows, 0)).save(os.path.join(ROOT, "work", "signs", "preview.png"))
    print("ok:", ", ".join(SIGNS))
