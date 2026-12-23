#!/usr/bin/env python3
"""Where each timed line is really spoken: match the script's lines (script/ja/pics.tsv text) to Whisper's words
with times (work/voice/wj/TRACK.json: faster-whisper-xxl --word_timestamps True --output_format json) of the
track the event plays, in order: the line starts where the run of spoken characters best matching it starts.

  python -X utf8 tools/voicealign.py [--unit 0.01] [SCRIPT ...]  -> work/voice/align.tsv + summary per script
Columns: script, track, line, shown (mark x unit), spoken (start of the matched phrase), late = shown - spoken,
match score (0-1), Japanese.
"""
import csv
import difflib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import voicetiming as vt  # noqa: E402

WJ = os.path.join(ROOT, "work", "voice", "wj")
KEEP = re.compile(r"[\u3040-\u30ff\u4e00-\u9fffA-Za-z0-9]")


def norm(s):
    return "".join(KEEP.findall(s))


def chars(track):
    """[(char, time)] of everything Whisper heard in the track (each character timed inside its word)"""
    import json
    p = os.path.join(WJ, track + ".json")
    if not os.path.exists(p):
        return []
    out = []
    for seg in json.load(open(p, encoding="utf-8"))["segments"]:
        for w in seg.get("words", []):
            c = norm(w["word"])
            for k, ch in enumerate(c):
                out.append((ch, w["start"] + (w["end"] - w["start"]) * k / max(1, len(c))))
    return out


def score(a, b):
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


UNIT = 0.01


def align(lines, stream, ja):
    """in order: each line starts at the stream position (at or after the previous line's) that best matches it"""
    text = "".join(c for c, _ in stream)
    res, pos = [], 0
    for mark, vid in lines:
        t = norm(ja.get(vid, ""))
        best = (0.0, None)
        if t:
            n = len(t)
            for i in range(pos, len(text)):
                if text[i] not in t[:4] and i > pos:      # a line starts with one of its first characters
                    continue
                # kana/kanji spellings differ (ちがう / 違う): prefer a start near the scripted time when scores are close
                sc = score(t, text[i:i + n]) - 0.03 * min(abs(stream[i][1] - mark * UNIT), 10)
                if sc > best[0] + 0.02:
                    best = (sc, i)
        if best[1] is not None and best[0] >= 0.3:
            res.append((mark, vid, stream[best[1]][1], best[0]))
            pos = best[1] + 1
        else:
            res.append((mark, vid, None, best[0]))
    return res


def main(argv):
    unit = 0.01
    if "--unit" in argv:
        unit = float(argv[argv.index("--unit") + 1])
        del argv[argv.index("--unit"):argv.index("--unit") + 2]
    ja = {r[0].lower(): r[5] for r in csv.reader(open(os.path.join(ROOT, "script", "ja", "pics.tsv"),
                                                       encoding="utf-8"), delimiter="\t") if len(r) > 5}
    scripts = argv or sorted(f[:-4] for f in os.listdir(vt.TXT) if f.endswith(".txt"))
    rows = []
    for sc in scripts:
        for track, lines in vt.events(os.path.join(vt.TXT, sc + ".txt")):
            for mark, vid, spoken, q in align(lines, chars(track), ja):
                rows.append((sc, track, vid, mark * unit, spoken, q, ja.get(vid, "")))
    with open(os.path.join(ROOT, "work", "voice", "align.tsv"), "w", encoding="utf-8") as f:
        f.write("script\ttrack\tline\tshown\tspoken\tlate\tscore\tjapanese\n")
        for sc, tr, vid, sh, sp, q, j in rows:
            f.write("%s\t%s\t%s\t%.2f\t%s\t%s\t%.2f\t%s\n" % (sc, tr, vid, sh, "" if sp is None else "%.2f" % sp,
                                                            "" if sp is None else "%+.2f" % (sh - sp), q, j))
    by = {}
    for sc, tr, vid, sh, sp, q, j in rows:
        if sp is not None:
            by.setdefault(sc, []).append(sh - sp)
    print("script     matched  median late   >1 s early  >1 s late   (late = subtitle after the voice)")
    for sc in scripts:
        v = sorted(by.get(sc, []))
        n = sum(1 for r in rows if r[0] == sc)
        if not n:
            continue
        med = v[len(v) // 2] if v else 0
        print("%-10s %3d/%-3d  %+6.2f      %3d         %3d" % (sc, len(v), n, med, sum(x < -1 for x in v),
                                                              sum(x > 1 for x in v)))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
