#!/usr/bin/env python3
"""Check English subtitle files (pic <TAB> English): allowed characters, fits the picture (2 lines, see textpic.py),
every pic known. Usage: fitcheck.py FILE.tsv ...   (default: script/en/pics.tsv)"""
import os
import sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import textpic  # noqa: E402

ALLOWED = set(" .,!?'\"-:;()&/~*+%#|♪♥•") | set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789")


def main(argv):
    files = argv or [os.path.join(ROOT, "script", "en", "pics.tsv")]
    ov = {l.split("\t")[0]: int(l.split("\t")[2]) for l in open(os.path.join(ROOT, "script", "ja", "pics.tsv"),
                                                                  encoding="utf-8") if not l.startswith("pic\t")}
    bad = 0
    n = 0
    for f in files:
        for no, l in enumerate(open(f, encoding="utf-8"), 1):
            if not l.strip() or l.startswith("#") or l.startswith("pic\t"):
                continue
            parts = l.rstrip("\n").split("\t")
            pic, en = parts[0], parts[1] if len(parts) > 1 else ""
            if not en:
                continue
            n += 1
            probs = []
            if pic not in ov:
                probs.append("unknown pic")
            odd = sorted(set(en) - ALLOWED)
            if odd:
                probs.append("characters " + "".join(odd))
            if "•" in en and "T•RIDEN•T" not in en:
                probs.append("• outside T•RIDEN•T")
            lines, ok = textpic.wrap(en, textpic.MAXW - ov.get(pic, 0))
            if not ok:
                probs.append("too long for 2 lines")
            if probs:
                bad += 1
                print(f"{os.path.basename(f)}:{no} {pic}: {'; '.join(probs)}: {en}")
    print(n, "lines checked,", bad, "problems")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
