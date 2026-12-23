#!/usr/bin/env python3
"""
Repaint parts of a game picture (menus, move screen, messages ...) with English.

A Pic is loaded from BIND.AFS (LZSS-packed BMP, 8- or 24-bit), changed with fill() / text() / tag(), and turned back
into the same kind of BMP (same size and bit depth: the game decompresses into a fixed buffer). Green (0,255,0)
is see-through (the game keys on the colour, not on a palette slot); text drawn on green gets a dark edge so it is
never blended with green.

Font: Cabin Condensed Bold, as the subtitles. Text that is too wide is squeezed sideways (down to MINSQ) and then
made smaller.  Usage: uipic.py NAME OUT.png   (shows the original picture, for measuring)
"""
import io
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import afs  # noqa: E402
import bmp8  # noqa: E402
import lz  # noqa: E402
import textpic  # noqa: E402

GREEN = (0, 255, 0)
SS = 4
MINSQ = 0.72
_afs = None


def archive():
    global _afs
    if _afs is None:
        _afs = afs.Afs()
    return _afs


class Pic:
    def __init__(self, name, data=None):
        """name = AFS entry; or data = the (maybe LZ-packed) BMP bytes of a part of a pack (see Pack)"""
        self.name = name
        if data is None:
            a = archive()
            self.index = a.index(name)
            d = a.read(self.index)
        else:
            self.index, d = None, data
        self.packed = lz.is_packed(d)
        self.raw = lz.decode(d) if self.packed else d
        self.bpp = struct.unpack_from("<H", self.raw, 28)[0]
        self.im = Image.open(io.BytesIO(self.raw)).convert("RGB")
        self.w, self.h = self.im.size
        self.px = self.im.load()

    # ---- painting
    def fill(self, rect, colour):
        x, y, w, h = rect
        ImageDraw.Draw(self.im).rectangle((x, y, x + w - 1, y + h - 1), fill=colour)

    def copy(self, src, dst):
        x, y, w, h = src
        self.im.paste(self.im.crop((x, y, x + w, y + h)), dst)

    def text(self, rect, text, fg=(255, 255, 255), size=22, align="c", edge=None, bg=None, dy=0, minsize=12,
             squeeze=MINSQ, lines=None):
        """Draw text in rect (x, y, w, h). bg = colour behind the text (anti-aliasing blends into it; if None, the
        current pixels; on green an edge colour is forced). edge = 1-px outline colour (default: black on green,
        none elsewhere). lines: '|' splits lines (each line gets h / n rows)."""
        parts = text.split("|") if lines is None else lines
        x, y, w, h = rect
        lh = h // len(parts)
        for k, t in enumerate(parts):
            self._line((x, y + k * lh, w, lh), t, fg, size, align, edge, bg, dy, minsize, squeeze)

    def _line(self, rect, text, fg, size, align, edge, bg, dy, minsize, squeeze):
        x, y, w, h = rect
        while True:
            tw = textpic.width(text, size) + 2
            sq = min(1.0, (w - 2) / tw) if tw else 1.0
            if sq >= squeeze or size <= minsize:
                break
            size -= 1
        f = textpic.font(size)
        asc, desc = f.getmetrics()
        big = Image.new("L", (int(tw * SS) + 8 * SS, h * SS), 0)
        # centre the capitals + x-height band: put the baseline a little below the middle
        base = (h * SS + int(size * SS * 0.70)) // 2 + dy * SS
        ImageDraw.Draw(big).text((4 * SS, base - asc), text, font=f, fill=255)
        nw = max(1, round(big.width * sq / SS))
        a = big.resize((nw, h), Image.LANCZOS)
        x0 = {"c": x + (w - nw) // 2, "l": x - 4, "r": x + w - nw + 4}[align]
        if edge is None and bg is None:
            # on green? then outline in black
            if any(self.px[min(self.w - 1, max(0, x + i)), y + j] == GREEN
                   for i in range(0, w, 4) for j in range(0, h, 4)):
                edge = (0, 0, 0)
        e = a.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3)) if edge else None
        for j in range(h):
            Y = y + j
            if not 0 <= Y < self.h:
                continue
            for i in range(nw):
                X = x0 + i
                if not (0 <= X < self.w and x <= X < x + w):
                    continue
                v = a.getpixel((i, j)) / 255.0
                if e is not None and e.getpixel((i, j)):
                    under = edge
                elif bg is not None:
                    under = bg
                else:
                    under = self.px[X, Y]
                    if v > 0 and under == GREEN:
                        under = (0, 0, 0)
                if v <= 0 and (e is None or not e.getpixel((i, j))):
                    continue
                self.px[X, Y] = tuple(round(fg[c] * v + under[c] * (1 - v)) for c in range(3))

    def erase_text(self, rect, keep_saturated=True, to=GREEN):
        """set the text-like pixels in rect (white / grey / black, i.e. not coloured) to green (or to)"""
        x, y, w, h = rect
        for j in range(y, y + h):
            for i in range(x, x + w):
                r, g, b = self.px[i, j]
                if (r, g, b) == GREEN:
                    continue
                if keep_saturated and max(r, g, b) - min(r, g, b) > 60:
                    continue
                self.px[i, j] = to

    def label(self, text, size, fg, edge, maxw, h, minsize=10, squeeze=MINSQ):
        """-> (rgb image, mask image) of the text, at most maxw wide, h high, with a 1-px edge"""
        while True:
            tw = textpic.width(text, size) + 2
            sq = min(1.0, (maxw - 2) / tw)
            if sq >= squeeze or size <= minsize:
                break
            size -= 1
        f = textpic.font(size)
        asc, desc = f.getmetrics()
        big = Image.new("L", (int(tw * SS) + 8 * SS, h * SS), 0)
        base = (h * SS + int(size * SS * 0.70)) // 2
        ImageDraw.Draw(big).text((4 * SS, base - asc), text, font=f, fill=255)
        nw = max(1, round(big.width * sq / SS))
        a = big.resize((nw, h), Image.LANCZOS)
        m = a.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(3))
        rgb = Image.new("RGB", (nw, h), edge)
        rgb.paste(Image.new("RGB", (nw, h), fg), (0, 0), a)
        # trim empty columns
        bb = m.getbbox() or (0, 0, 1, 1)
        return rgb.crop((bb[0], 0, bb[2], h)), m.crop((bb[0], 0, bb[2], h))

    def stamp(self, x, y, rgb, mask):
        self.im.paste(rgb, (x, y), mask)

    def text_v(self, rect, text, fg=(255, 255, 255), size=17, edge=(0, 0, 0), align="t"):
        """vertical text (reads top to bottom) in rect (x, y, w, h); align t = from the top, c = centred"""
        x, y, w, h = rect
        rgb, m = self.label(text, size, fg, edge, h, w)
        rgb, m = rgb.transpose(Image.Transpose.ROTATE_270), m.transpose(Image.Transpose.ROTATE_270)
        yy = y if align == "t" else y + (h - rgb.height) // 2
        self.stamp(x + (w - rgb.width) // 2, yy, rgb, m)
        self.px = self.im.load()

    def text_h(self, rect, text, fg=(255, 255, 255), size=17, edge=(0, 0, 0), align="l"):
        """horizontal text with an edge, stamped (good on green and on busy pictures)"""
        x, y, w, h = rect
        rgb, m = self.label(text, size, fg, edge, w, h)
        xx = {"l": x, "c": x + (w - rgb.width) // 2, "r": x + w - rgb.width}[align]
        self.stamp(xx, y, rgb, m)
        self.px = self.im.load()

    def within(self, cell, border):
        """the inside of a box drawn with a border colour, in cell (x, y, w, h); scans the middle row and the
        column just inside the left border. -> (x, y, w, h)"""
        x, y, w, h = cell
        my = y + h // 2
        xs = [i for i in range(x, x + w) if self.px[i, my] == border]
        l = max(i for i in xs if i < x + w // 2) + 1
        r = min(i for i in xs if i > x + w // 2) - 1
        cx = l + 3
        ys = [j for j in range(y, y + h) if self.px[cx, j] == border]
        t = max([j for j in ys if j < my] or [y - 1]) + 1
        b = min([j for j in ys if j > my] or [y + h]) - 1
        return (l, t, r - l + 1, b - t + 1)

    def inside(self, cell, colour=(0, 0, 0)):
        """the black inside of a framed box in cell (x, y, w, h): scans from the left on the middle row and
        down the first inside column. -> (x, y, w, h)"""
        x, y, w, h = cell
        my = y + h // 2 - 2
        xs = [i for i in range(x, x + w) if self.px[i, my] == colour]
        l, r = xs[0], xs[-1]
        ys = [j for j in range(y, y + h) if self.px[l + 1, j] == colour]
        return (l, ys[0], r - l + 1, ys[-1] - ys[0] + 1)

    # ---- output
    def bmp(self):
        if self.bpp == 24:
            hdr = self.raw[:54]
            rows = []
            data = self.im.tobytes()
            stride = self.w * 3
            pad = (-stride) % 4
            for yy in range(self.h - 1, -1, -1):
                row = bytearray(data[yy * stride:(yy + 1) * stride])
                row[0::3], row[2::3] = row[2::3], row[0::3]       # RGB -> BGR
                rows.append(bytes(row) + b"\0" * pad)
            body = b"".join(rows)
            out = hdr + body
            return out + self.raw[len(out):] if len(self.raw) > len(out) else out
        # 8-bit: green keeps its own palette slot, the rest is quantised to <= 255 colours
        rgb = self.im.copy()
        mask = [p == GREEN for p in rgb.getdata()]
        cols = set(p for p, m in zip(rgb.getdata(), mask) if not m)
        if len(cols) <= 255:
            pal = sorted(cols)
            idx = {c: i for i, c in enumerate(pal)}
            pal.append(GREEN)
            g = len(pal) - 1
            pix = bytes(g if m else idx[p] for p, m in zip(rgb.getdata(), mask))
        else:
            tmp = rgb.copy()
            tmp.putdata([(0, 0, 0) if m else p for p, m in zip(rgb.getdata(), mask)])
            q = tmp.quantize(colors=255, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
            qp = q.getpalette()[:255 * 3]
            pal = [tuple(qp[i:i + 3]) for i in range(0, len(qp), 3)]
            while len(pal) < 255:
                pal.append((0, 0, 0))
            pal.append(GREEN)
            pix = bytes(255 if m else v for v, m in zip(q.getdata(), mask))
        return bmp8.write(self.w, self.h, pal, pix)

    def packed_bytes(self):
        b = self.bmp()
        return lz.encode(b) if self.packed else b

    def save_png(self, path):
        self.im.save(path)


class Pack:
    """An AFS entry that holds several BMPs (e.g. p_title.bmp = the left and right halves of a full-screen card):
    u32 count, then at 0x10 one 16-byte entry per part (offset, size, size rounded up to 4, 0); the parts (LZ-packed
    BMPs) start at 0x800."""

    def __init__(self, name):
        a = archive()
        self.name = name
        self.index = a.index(name)
        self.raw = a.read(self.index)
        n = struct.unpack_from("<I", self.raw, 0)[0]
        self.parts = []
        for k in range(n):
            off, size, _al, _z = struct.unpack_from("<4I", self.raw, 0x10 + 16 * k)
            self.parts.append(Pic("%s[%d]" % (name, k), self.raw[off:off + size]))

    def packed_bytes(self):
        head = bytearray(self.raw[:struct.unpack_from("<I", self.raw, 0x10)[0]])
        body = b""
        off = len(head)
        for k, p in enumerate(self.parts):
            d = p.packed_bytes()
            al = (len(d) + 3) & ~3
            struct.pack_into("<4I", head, 0x10 + 16 * k, off + len(body), len(d), al, 0)
            body += d + b"\0" * (al - len(d))
        return bytes(head) + body

    def save_png(self, path):
        w = sum(p.w for p in self.parts)
        im = Image.new("RGB", (w, max(p.h for p in self.parts)))
        x = 0
        for p in self.parts:
            im.paste(p.im, (x, 0))
            x += p.w
        im.save(path)


if __name__ == "__main__":
    p = Pic(sys.argv[1])
    p.save_png(sys.argv[2])
    print(p.name, p.w, p.h, p.bpp, "bit", "packed" if p.packed else "")
