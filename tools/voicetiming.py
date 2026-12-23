#!/usr/bin/env python3
"""Subtitle timing check: when the script shows each line vs when the voice track actually speaks.

In timed parts the script does  %sound.play=TRACK  %timer.start  then  %timer.wait=N  (wait until the timer
reaches N) before each line  Speaker「$id ...」 - so the line's picture appears at mark N of the track.
This tool decodes every TRACK (BINDADX.AFS, ffmpeg) to work/voice/TRACK.wav, finds the speech segments (frame
loudness), and lists for every line: mark, nearest speech start, difference.

  python -X utf8 tools/voicetiming.py [--unit SECONDS] [SCRIPT ...]   -> work/voice/timing.tsv + a summary
"""
import os
import re
import struct
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import afs  # noqa: E402

TXT = os.path.join(ROOT, "work", "text_utf8")
OUT = os.path.join(ROOT, "work", "voice")
SR = 16000


def events(path, shifts=True):
    """[(track, [(mark, id), ...])] for every %sound.play + %timer.start block (comments skipped).
    mark = when the line is due, in 1/100 s from the start of the voice track. A %timer.start inside an event
    (after a %timer.wait) restarts the clock there: "%timer.start" = later waits count from that moment,
    "%timer.start=N" = from N (the developers' way to move the rest of the event later or earlier).
    shifts=False: ignore that move (treat %timer.start=N inside an event as if N were the last wait)."""
    ev, cur, track = [], None, None
    shift, last = 0, 0                              # track time = clock + shift; last = last wait (clock)
    for raw in open(path, encoding="utf-8", errors="replace"):
        s = raw.strip().replace("\u3000", " ").strip()
        if not s or s.startswith(";"):
            continue
        m = re.match(r"%sound\.play=([^\s;,]+)", s)
        if m:
            track = m.group(1).lower()
            continue
        if s.startswith("%timer.start"):
            m = re.match(r"%timer\.start=(\d+)", s)
            n = int(m.group(1)) if m else 0          # the timer starts at this value (1/100 s)
            if track:
                cur = (track, [])
                ev.append(cur)
                shift, last = -n, n
                track = None
            elif cur:
                if m and not shifts:
                    n = last
                shift, last = last + shift - n, n
            continue
        m = re.match(r"%timer\.wait=(\d+)", s)
        if m and cur:
            last = int(m.group(1))
            continue
        m = re.search(r"「\s*\$([A-Za-z0-9]+)", s)
        if m and cur:
            cur[1].append((last + shift, m.group(1).lower()))
            continue
        if s.startswith("goto") or s.startswith("%cmnd.wait"):     # (scene headings ○ don't end a timed event)
            cur = None
    return [e for e in ev if e[1]]


_index = None


def wav(track):
    global _index
    os.makedirs(OUT, exist_ok=True)
    w = os.path.join(OUT, track + ".wav")
    if not os.path.exists(w):
        if _index is None:
            _index = afs.Afs("adx")
        name = track if track.endswith(".adx") else track + ".adx"
        low = [n.lower() for n in _index.names]
        if name not in low:
            return None
        a = os.path.join(OUT, name)
        with open(a, "wb") as f:
            f.write(_index.read(low.index(name)))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a, "-ac", "1", "-ar", str(SR), w], check=True)
        os.remove(a)
    with wave.open(w) as f:
        x = np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768
    return x


def speech(x, hop=0.02):
    """speech segments [(start, end)] in seconds: loud frames, gaps < 0.35 s joined, pieces < 0.15 s dropped"""
    n = int(SR * hop)
    fr = x[: len(x) // n * n].reshape(-1, n)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-9)
    thr = max(np.percentile(db, 95) - 25, -50)
    on = db > thr
    segs, i = [], 0
    while i < len(on):
        if on[i]:
            j = i
            while j < len(on) and on[j]:
                j += 1
            segs.append([i * hop, j * hop])
            i = j
        else:
            i += 1
    out = []
    for s in segs:
        if out and s[0] - out[-1][1] < 0.35:
            out[-1][1] = s[1]
        else:
            out.append(s)
    return [s for s in out if s[1] - s[0] >= 0.15]


def main(argv):
    unit = 0.01
    if "--unit" in argv:
        unit = float(argv[argv.index("--unit") + 1])
        del argv[argv.index("--unit"):argv.index("--unit") + 2]
    scripts = argv or sorted(f[:-4] for f in os.listdir(TXT) if f.endswith(".txt"))
    rows = []
    for sc in scripts:
        for track, lines in events(os.path.join(TXT, sc + ".txt")):
            x = wav(track)
            if x is None:
                continue
            segs = speech(x)
            starts = np.array([s[0] for s in segs]) if segs else np.array([0.0])
            for mark, vid in lines:
                t = mark * unit
                k = int(np.argmin(np.abs(starts - t)))
                rows.append((sc, track, vid, t, starts[k], starts[k] - t, len(x) / SR))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "timing.tsv"), "w", encoding="utf-8") as f:
        f.write("script\ttrack\tline\tshown_s\tspeech_s\tspeech_minus_shown\ttrack_len\n")
        for r in rows:
            f.write("%s\t%s\t%s\t%.2f\t%.2f\t%+.2f\t%.1f\n" % r)
    d = np.array([r[5] for r in rows])
    print("%d lines; |speech - shown|: median %.2f s, within 0.5 s %d%%, over 1 s %d%%"
          % (len(d), np.median(np.abs(d)), 100 * np.mean(np.abs(d) <= 0.5), 100 * np.mean(np.abs(d) > 1)))
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(abs(r[5]))
    for sc, v in sorted(by.items()):
        v = np.array(v)
        print("  %-10s %4d lines  median %.2f  over 1 s: %3d" % (sc, len(v), np.median(v), (v > 1).sum()))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
