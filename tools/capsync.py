#!/usr/bin/env python3
"""Real on-screen timing of one timed event from a PCSX2 capture (run.py key:V): when each subtitle appears (text
strip of the video) vs when its line is spoken (Whisper word times on the capture's sound, from tools/subsync.py
-> sync.json next to the video).
  python -X utf8 tools/capsync.py VIDEO.mp4 SCRIPT TRACK
Subtitle k = the k-th different text shown; matched to the event's lines in order.
"""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import voicealign as va  # noqa: E402
import voicetiming as vt  # noqa: E402


def subtitle_starts(video, fps=20):
    W, H = 320, 240
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=%d,scale=%d:%d,format=gray" % (fps, W, H),
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, H, W)[:, 195:235, 30:290] > 150
    out, prev = [], None
    for i, m in enumerate(a):
        n = m.sum()
        if n < 15:
            prev = None
            continue
        if prev is None or (m ^ prev).sum() > 0.35 * max(n, prev.sum()):
            out.append(i / fps)
        prev = m
    return out


def main(video, script, track):
    import csv
    ja = {r[0].lower(): r[5] for r in csv.reader(open(os.path.join(va.ROOT, "script", "ja", "pics.tsv"),
                                                       encoding="utf-8"), delimiter="\t") if len(r) > 5}
    ev = [l for t, l in vt.events(os.path.join(vt.TXT, script + ".txt")) if t == track.lower()][0]
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(video)), "sync.json"), encoding="utf-8"))
    stream = []
    for seg in d["segments"]:
        for w in seg.get("words", []):
            c = va.norm(w["word"])
            for k, ch in enumerate(c):
                stream.append((ch, w["start"] + (w["end"] - w["start"]) * k / max(1, len(c))))
    shown = subtitle_starts(video)
    # line k's capture time: first subtitle start, then script spacing as a guide for the matcher
    t0 = shown[0] - ev[0][0] * 0.01 if shown else 0
    lines = [(m + t0 * 100, v) for m, v in ev]
    spoken = va.align(lines, stream, ja)
    print("line      script  shown   spoken  shown-spoken  Japanese")
    for k, (m, v, sp, q) in enumerate(spoken):
        sh = min(shown, key=lambda s: abs(s - m * 0.01)) if shown else None
        print("%-9s %6.2f  %6.2f  %s  %s  %s" % (v, m * 0.01, sh, "%6.2f" % sp if sp else "     -",
                                                 "%+6.2f" % (sh - sp) if sp else "      ", ja.get(v, "")[:20]))


if __name__ == "__main__":
    main(*sys.argv[1:4])
