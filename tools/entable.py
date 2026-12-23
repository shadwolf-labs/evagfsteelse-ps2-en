#!/usr/bin/env python3
"""
Build script/en/pics.tsv (the English of every subtitle picture): pic <TAB> english <TAB> origin
  origin ps1  = same Japanese as the PS1 game: its English (..\\..\\Evangelion 1 PSX), via script/ja/pics_ps1match.tsv
         new  = from script/en/new/*.tsv (pic <TAB> english; lines translated for this game or adapted from a near
                PS1 line). A pic in new/ always wins over the PS1 English.
Lines with no English yet are listed with an empty english column (the build leaves those pictures Japanese).
Usage: entable.py
"""
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def main(argv):
    m = [l.rstrip("\n").split("\t") for l in open(os.path.join(ROOT, "script", "ja", "pics_ps1match.tsv"),
                                                     encoding="utf-8")][1:]
    new = {}
    for f in sorted(glob.glob(os.path.join(ROOT, "script", "en", "new", "*.tsv"))):
        for l in open(f, encoding="utf-8"):
            if l.strip() and not l.startswith("#"):
                k, e = l.rstrip("\n").split("\t")[:2]
                new[k] = e.strip()
    out = os.path.join(ROOT, "script", "en", "pics.tsv")
    n = {"ps1": 0, "new": 0, "": 0}
    with open(out, "w", encoding="utf-8", newline="\n") as w:
        w.write("pic\tenglish\torigin\n")
        for r in m:
            pic, match, ps1en = r[0], r[2], r[6]
            if pic in new:
                e, o = new[pic], "new"
            elif match == "same" and ps1en:
                e, o = ps1en, "ps1"
            elif match == "same" and set(r[7]) <= set("・…！？"):   # punctuation only, as the PS1 did
                e, o = {"！": "!", "？": "?"}.get(r[7], "..."), "ps1"
            else:
                e, o = "", ""
            n[o] += 1
            w.write(f"{pic}\t{e}\t{o}\n")
    print(n, "->", out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
