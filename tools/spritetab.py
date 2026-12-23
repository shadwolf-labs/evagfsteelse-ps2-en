#!/usr/bin/env python3
"""List the program's sprite-rectangle records that name a label: 8 x int32 = pointer to a Shift-JIS label (in the
program), flag, 0, 0, x, y, w, h (found 2026-12-21; the label pictures txt_sel / txt_move / move_p0 ... are atlases and
the game picks the rectangle by label). Usage: spritetab.py [OUT.tsv]"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ELF = os.path.join(ROOT, "work", "disc", "SLPM_663.36")
BASE_VA, BASE_OFF = 0x100000, 0x80


def cstr(d, va):
    o = va - BASE_VA + BASE_OFF
    if not (BASE_OFF <= o < len(d)):
        return None
    e = d.find(b"\0", o)
    if e < 0 or e - o > 80 or e == o:
        return None
    try:
        s = d[o:e].decode("cp932")
    except UnicodeDecodeError:
        return None
    if not any(ord(c) > 0x3000 for c in s):
        return None
    return s


def scan(d):
    out = []
    for o in range(BASE_OFF, len(d) - 32, 4):
        p, _f, _a, _b, x, y, w, h = struct.unpack_from("<8i", d, o)
        if 0 <= x < 1024 and 0 <= y < 1024 and 0 < w <= 512 and 0 < h <= 128:
            s = cstr(d, p)
            if s:
                out.append((o, x, y, w, h, s))
    return out


def main(argv):
    d = open(ELF, "rb").read()
    rows = scan(d)
    out = argv[0] if argv else os.path.join(ROOT, "work", "spritetab.tsv")
    with open(out, "w", encoding="utf-8") as f:
        for r in rows:
            f.write("%x\t%d\t%d\t%d\t%d\t%s\n" % r)
    print(len(rows), "records ->", out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
