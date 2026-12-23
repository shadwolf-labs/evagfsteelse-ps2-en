#!/usr/bin/env python3
"""Measure subtitle vs voice timing in a PCSX2 video capture (mp4 with sound, run.py key:V ... key:V).
  python -X utf8 tools/subsync.py VIDEO.mp4
Prints when the subtitle strip changes (picture: the text band under the image) and when speech starts (Whisper
word times on the capture's own sound, large-v3, one model).
"""
import json
import os
import subprocess
import sys

import numpy as np

EXE = r"D:\Claude\SubtitleEdit-Windows-x64\SpeechToText\Purfview-Faster-Whisper-XXL\faster-whisper-xxl.exe"


def frames(video, fps=30):
    """subtitle band of every frame (grey, small) -> list of arrays"""
    w, h = 320, 240
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vf", "fps=%d,scale=%d:%d,format=gray" % (fps, w, h),
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, h, w)
    return a[:, int(h * 0.80):int(h * 0.95), 20:300].astype(np.int16)


def changes(band, fps=30):
    """times where the text band starts showing different text (or goes blank)"""
    lit = (band > 120).sum((1, 2))
    out, prev = [], None
    for i in range(1, len(band)):
        d = np.abs(band[i] - band[i - 1]).mean()
        if d > 4 and (prev is None or i - prev > 6):
            out.append((i / fps, int(lit[i + 2] if i + 2 < len(lit) else lit[i])))
            prev = i
    return out


def words(video):
    d = os.path.dirname(os.path.abspath(video))
    wav = os.path.join(d, "sync.wav")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ac", "1", "-ar", "16000", wav], check=True)
    subprocess.run([EXE, wav, "--model", "large-v3", "--language", "Japanese", "--vad_filter", "True",
                    "--word_timestamps", "True", "--output_format", "json", "--output_dir", d, "--beep_off",
                    "--compute_type", "float32"], capture_output=True)
    return json.load(open(os.path.join(d, "sync.json"), encoding="utf-8"))["segments"]


if __name__ == "__main__":
    v = sys.argv[1]
    print("subtitle band changes (s, lit pixels after):")
    for t, n in changes(frames(v)):
        print("  %7.2f  %s" % (t, "blank" if n < 30 else "text %d" % n))
    print("speech:")
    for s in words(v):
        print("  %7.2f-%6.2f  %s" % (s["start"], s["end"], s["text"]))
        print("           " + " ".join("%s@%.2f" % (w["word"], w["start"]) for w in s.get("words", [])))
