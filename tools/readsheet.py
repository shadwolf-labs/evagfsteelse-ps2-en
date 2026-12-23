#!/usr/bin/env python3
"""Reading sheets for subtitle pictures: readsheet.py OUTPREFIX PIC... -> OUTPREFIX_NN.png (20 per sheet, text strip
rows 0-19 plus the overflow strip, 2x, with the picture name). Used to type in the Japanese of pictures that no
script line holds (script/ja/pics_read.tsv)."""
import io
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import afs, lz  # noqa: E402
from PIL import Image, ImageDraw


def strip(a, name):
    d = a.read(a.index(name + ".prs"))
    im = Image.open(io.BytesIO(lz.decode(d) if lz.is_packed(d) else d)).convert("RGB")
    s = Image.new("RGB", (512 + 140, 42), (0, 90, 0))
    s.paste(im.crop((0, 0, 512, 42)), (0, 0))
    s.paste(im.crop((0, 72, 140, 114)), (512, 0))
    return s


def main(argv):
    out, names = argv[0], argv[1:]
    a = afs.Afs()
    for k in range(0, len(names), 20):
        part = names[k:k + 20]
        sheet = Image.new("RGB", (2 * 652 + 120, 90 * len(part)), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        for j, nm in enumerate(part):
            sheet.paste(strip(a, nm).resize((1304, 84)), (120, 90 * j + 3))
            d.text((4, 90 * j + 30), nm, fill=(255, 255, 0))
        sheet.save(f"{out}_{k // 20:02d}.png")
    print(len(names), "pictures")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
