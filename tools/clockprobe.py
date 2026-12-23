#!/usr/bin/env python3
"""Test tool: log the script clock and the voice stream's status while a scene plays (hidden PCSX2, PINE).
  python -X utf8 tools/clockprobe.py IMAGE SLOT SCENE SECONDS OUT.tsv [--record] [--skip=S] [--every=S]
Loads save-state SLOT (the title screen), starts SCENE (test jump, as run.py scene:), presses Start, Circle and
logs every ~20 ms: time, clock (0x321468), wait target (0x321460), voice ADXT status (channel 0), hold counter.
--record also records a video (hotkey V) into captures/pcsx2/videos. --skip=S: start logging/recording S seconds
after Circle; --every=S: time between samples (default 0.02).
"""
import os
import struct
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ps2"))
sys.path.insert(0, HERE)
import pcsx2_ctl  # noqa: E402
import timerfix  # noqa: E402


def main(argv):
    record = "--record" in argv
    opt = dict(a[2:].split("=") for a in argv if a.startswith("--") and "=" in a)
    skip, every = float(opt.get("skip", 0)), float(opt.get("every", 0.02))
    argv = [a for a in argv if not a.startswith("--")]
    image, slot, scene, secs, out = argv[0], int(argv[1]), argv[2], float(argv[3]), argv[4]
    p = pcsx2_ctl.Pcsx2(image)
    try:
        p.wait_ready()
        time.sleep(3)
        p.load_state(slot)
        time.sleep(2)
        hook = [p.pine.read32(timerfix.HOOK + 4 * i) for i in range(2)]
        print("hook in RAM:", " ".join("%08x" % w for w in hook))
        b = (scene + ".txt").encode() + b"\0"
        for i, c in enumerate(b):
            p.pine.write8(0x246F08 + i, c)
        p.press("Start")
        time.sleep(2)
        p.press("Circle")
        time.sleep(skip)
        if record:
            p.key("V")
        t0 = time.time()
        held = timerfix.held_addr()
        with open(out, "w") as f:
            f.write("t\tclock\twait\tstat\theld\n")
            while time.time() - t0 < secs:
                chans = p.pine.read32(0x2560E0)
                h = p.pine.read32(chans + 8) if chans else 0
                st = p.pine.read8(h + 1) if h else -1
                clock, wait, hc = p.pine.read32_many([0x321468, 0x321460, held])
                f.write("%.3f\t%d\t%d\t%d\t%d\n" % (time.time() - t0, struct.unpack("<i", struct.pack("<I", clock))[0],
                                                    wait, st, hc))
                time.sleep(every)
        if record:
            p.key("V")
            time.sleep(3)
    finally:
        p.stop()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
