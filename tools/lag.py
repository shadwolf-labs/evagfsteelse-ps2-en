#!/usr/bin/env python3
"""When did a voice track really start in a capture? Cross-correlates the capture's sound with the track's own
sound (work/voice/TRACK.wav, 16 kHz mono) - exact to ~10 ms, no speech recognition needed.
  python -X utf8 tools/lag.py CAPTURE.wav TRACK [TRACK ...]   -> start time of each track in the capture
"""
import sys
import wave

import numpy as np

SR = 16000


def load(p):
    with wave.open(p) as f:
        return np.frombuffer(f.readframes(f.getnframes()), np.int16).astype(np.float32) / 32768


def env(x, hop=80):
    """loudness envelope at 5 ms steps (robust to phase / resampling differences)"""
    n = len(x) // hop * hop
    e = np.sqrt((x[:n].reshape(-1, hop) ** 2).mean(1))
    return np.log(e + 1e-4)


def find(cap, trk, hop=80):
    a, b = env(cap, hop), env(trk[: SR * 20], hop)       # first 20 s of the track
    a = a - a.mean()
    b = (b - b.mean()) / (b.std() + 1e-9)
    n = len(a) + len(b)
    m = 1 << int(np.ceil(np.log2(n)))
    c = np.fft.irfft(np.fft.rfft(a, m) * np.conj(np.fft.rfft(b, m)), m)[: len(a) - len(b) + 1]
    # normalise by the capture's local energy
    cs = np.concatenate([[0], np.cumsum(a ** 2)])
    loc = np.sqrt(cs[len(b):] - cs[:-len(b)] + 1e-9)[: len(c)]
    r = c / loc
    k = int(np.argmax(r))
    return k * hop / SR, float(r[k] / np.sqrt(len(b)))


if __name__ == "__main__":
    cap = load(sys.argv[1])
    for t in sys.argv[2:]:
        s, q = find(cap, load("work/voice/%s.wav" % t.lower()))
        print("%-10s starts at %7.2f s in the capture (match %.2f)" % (t, s, q))
