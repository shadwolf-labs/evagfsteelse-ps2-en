r"""QA sheets of a playthrough: the subtitle band of every screenshot whose band changed, stacked into sheets.

  python -X utf8 tools/substrips.py captures/qa_ja001 work/test/qa_ja001     -> qa_ja001_00.png, _01.png ...

Band: screen rows 484-568 of the 800x600 capture (the black area under the picture where the game draws the
subtitle). Consecutive identical bands are kept once. Each sheet: 2 columns x 12 rows, numbered.
"""
import glob
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

BAND = (0, 484, 800, 568)
COLS, ROWS = 2, 12


def main(src, out):
    files = sorted(glob.glob(os.path.join(src, "*.png")))
    bands, last = [], None
    for f in files:
        b = Image.open(f).convert("RGB").crop(BAND)
        a = np.asarray(b, np.int16)
        if a.max() < 40:                       # empty band
            continue
        if last is not None and np.abs(a - last).mean() < 2:
            continue
        last = a
        bands.append((os.path.basename(f)[:3], b))
    w, h = BAND[2] - BAND[0], BAND[3] - BAND[1]
    per = COLS * ROWS
    for s in range(0, len(bands), per):
        sheet = Image.new("RGB", (w * COLS, h * ROWS), (40, 40, 40))
        d = ImageDraw.Draw(sheet)
        for k, (name, b) in enumerate(bands[s:s + per]):
            x, y = (k % COLS) * w, (k // COLS) * h
            sheet.paste(b, (x, y))
            d.rectangle((x, y, x + w - 1, y + h - 1), outline=(90, 90, 90))
            d.text((x + 4, y + 2), name, fill=(255, 255, 0))
        sheet.save("%s_%02d.png" % (out, s // per))
    print(len(bands), "subtitle bands ->", (len(bands) + per - 1) // per, "sheets", out + "_NN.png")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
