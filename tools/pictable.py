#!/usr/bin/env python3
"""
The story text is pictures: every voiced line has a 512x256 8-bit BMP (LZSS-packed .prs in BIND.AFS) named after
its voice id ($a21002 -> a21002.prs). Text in rows 0-19 (white on black, green 0,255,0 = see-through);
a line too wide for 512 px continues in rows 72-91 from x 0 ("overflow"), which the game draws to the right of
the main strip (its width comes from elsewhere, not from the picture: tested 2026-12-21).

Writes script/ja/pics.tsv: pic, afs index, overflow width (0 = none), source, speaker, japanese
  source: script = active script line, comment = only in a commented-out line, read = not in any script
          (Japanese typed in by eye from the picture, script/ja/pics_read.tsv).
Usage: pictable.py
"""
import glob
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import afs  # noqa: E402
import bmp8  # noqa: E402
import lz  # noqa: E402

GREEN = (0, 255, 0)


def overflow_width(px, pal, w=512):
    g = pal.index(GREEN)
    xs = [x for y in range(72, 92) for x in range(w) if px[y * w + x] != g]
    return max(xs) + 1 if xs else 0


def subtitle_pics(a):
    """Yields (index, name, w, h, pal, px) for every 512x256 8-bit .prs picture."""
    for i, nm in enumerate(a.names):
        if not nm.lower().endswith(".prs"):
            continue
        d = a.read(i)
        o = lz.decode(d) if lz.is_packed(d) else d
        if o[:2] != b"BM" or o[28] != 8:
            continue
        w, h, pal, px = bmp8.read(o)
        if (w, h) == (512, 256):
            yield i, nm, w, h, pal, px


def script_texts():
    active, comment = {}, {}
    rx = re.compile(r"^(;*)\s*(?P<sp>[^「;%\s][^「]*?)「\$(?P<v>[A-Za-z0-9_]+)\s?(?P<body>.*?)(」.*)?$")
    for f in sorted(glob.glob(os.path.join(ROOT, "work", "text", "*.txt"))):
        for line in open(f, encoding="cp932").read().splitlines():
            m = rx.match(line.strip().replace("\u3000", " ").strip())
            if not m:
                continue
            k = m.group("v").lower()
            tgt = comment if m.group(1) else active
            tgt.setdefault(k, (m.group("sp").strip(), m.group("body").strip()))
    return active, comment


def main(argv):
    a = afs.Afs("bind")
    active, comment = script_texts()
    read = {}
    rp = os.path.join(ROOT, "script", "ja", "pics_read.tsv")
    if os.path.exists(rp):
        for l in open(rp, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                k, sp, ja = (l.rstrip("\n").split("\t") + ["", ""])[:3]
                read[k.lower()] = (sp, ja)
    rows = []
    for i, nm, w, h, pal, px in subtitle_pics(a):
        k = nm[:-4].lower()
        ov = overflow_width(px, pal)
        if k in read:    # typed in by eye: wins (script line missing or empty)
            src, (sp, ja) = "read", read[k]
        elif k in active:
            src, (sp, ja) = "script", active[k]
        elif k in comment:
            src, (sp, ja) = "comment", comment[k]
        else:
            src, sp, ja = "read", "", ""
        rows.append((nm[:-4], i, ov, src, sp, ja))
    out = os.path.join(ROOT, "script", "ja", "pics.tsv")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write("pic\tafs\toverflow\tsource\tspeaker\tjapanese\n")
        for r in rows:
            f.write("\t".join(map(str, r)) + "\n")
    from collections import Counter
    print(len(rows), "pictures", Counter(r[3] for r in rows), "overflow", sum(1 for r in rows if r[2]),
          "no text yet", sum(1 for r in rows if not r[5]), "->", out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
