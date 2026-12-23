#!/usr/bin/env python3
"""
Subtitle timing fix (program patch, SLPM_663.36). See NOTES.md "Script clock and voice start".

The scene scripts time each line from %timer.start, which runs right after %sound.play asks for the voice.
The game's clock (0x321468, 1/100 s * 0x321500/10 units) starts counting at once, but the voice only starts
once its first data is read from the disc. When music or pictures are loading at the same moment
(classroom, rooftop ...) the voice starts up to ~1.5 s late, so every line of the event shows early.

Fix: each frame the script runner adds the frame time to the clock (0x1a27f4-0x1a280c). We call a small
routine instead that adds nothing while the voice stream (CRI ADXT handle, channel 0) is still in
"reading header" or "preparing" (ADXT status 1 or 2), so the clock starts when the voice really plays.
When the voice starts the clock gets a 0.2 s head start: every line first loads its subtitle picture from the
disc (~0.2 s in PCSX2), so lines then show as they are spoken (measured: classroom, rooftop, game01).
Safety: it holds for at most HOLD_MAX frames in a row, so a stalled voice can never freeze a scene.
The routine lives in ADXT_GetHdrInfo (0x148028, 348 bytes), a sound-library function the game never calls.

Part 2, scene scripts: the developers had moved the rest of some voiced events earlier or later by hand
(";時間補正" = time correction) to make up for the late voice. With the clock fixed those moves put the lines off
the voice (checked with Whisper word times, tools/voicealign.py: without them the lines after the move sit like
the lines before it, +0.1..0.3 s), so they are switched off with same-size edits (SCRIPT_EDITS, script_entries()
-> BIND.AFS, used by tools/build.py).

  python -X utf8 -I tools/timerfix.py [test_j.iso]      patch the program on that disc in place (default
                                                       test_j.iso); safe to run again. build.py does this too.
Reverse: tools/timerfix.py --undo (original program back), and empty SCRIPT_EDITS, then build.py.
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ps2"))
from mipsasm import assemble  # noqa: E402

ROOT = os.path.dirname(HERE)
ELF_LBA, ELF_SIZE = 311, 1359792          # /SLPM_663.36 on the disc (2048-byte sectors)
SEG_VADDR, SEG_OFF = 0x100000, 0x80       # its one program segment

HOOK = 0x1a27f4                           # clock += frame time, 7 instructions
HOOK_ORIG = [0x3c020032, 0x8c431468, 0x3c020032, 0x8c421458, 0x00621821, 0x3c020032, 0xac431468]
CAVE, CAVE_SIZE = 0x148028, 348           # ADXT_GetHdrInfo, never called
HOLD_MAX = 180                            # frames (3 s at 60 fps)

CAVE_SRC = """
clock:                      # returns v1 = clock (the code after the hook compares v1)
    lui v0, 0x25
    lw v0, 0x60e0(v0)       # sound channels
    beq v0, zero, run
    nop
    lw v0, 8(v0)            # channel 0 = voice: ADXT handle
    beq v0, zero, run
    nop
    lbu v0, 1(v0)           # ADXT status: 1 header, 2 preparing, 3 playing ...
    addiu v0, v0, -1
    sltiu v0, v0, 2
    beq v0, zero, run
    nop
    la t0, held
    lw t1, 0(t0)
    sltiu v0, t1, HOLD_MAX
    beq v0, zero, go        # held long enough: let the clock run
    addiu t1, t1, 1
    sw t1, 0(t0)
    lui v0, 0x32
    jr ra
    lw v1, 0x1468(v0)       # clock unchanged this frame
run:
    la t0, held
    lw t1, 0(t0)
    sw zero, 0(t0)
    beq t1, zero, go        # not holding before: plain frame
    nop
    lui v0, 0x32            # the voice has just started: give the clock a head start of 0.2 s, the time a
    lw t1, 0x1500(v0)       # line's subtitle picture takes to load (clock units per 0.1 s)
    lw v1, 0x1468(v0)
    sll t1, t1, 1
    addu v1, v1, t1
    sw v1, 0x1468(v0)
go:
    lui v0, 0x32
    lw v1, 0x1468(v0)
    lw t0, 0x1458(v0)       # frame time
    addu v1, v1, t0
    jr ra
    sw v1, 0x1468(v0)
held:
    .word 0
"""


# (script, original bytes, new bytes): each original occurs once in its script; same length
SCRIPT_EDITS = [
    ("ava021b", b"%timer.start=250", b";timer.start=250"),       # rooftop 023x024: +1.0 s from 3.5 s on
    ("ava031", b"%timer.start=2000", b";timer.start=2000"),      # 178: -0.76 s from 19.24 s on
    ("ava035", b"%timer.start=2669", b";timer.start=2669"),      # 216: -0.69 s from 26.0 s on
    ("ja003", b"%timer.start=170", b";timer.start=170"),         # sc001: +0.31 s from 2.01 s on
    ("ja003", b"%timer.start=7532", b";timer.start=7532"),       # sc004: -1.0 s from 74.32 s on
    ("ja003", b"%timer.start=950", b";timer.start=950"),         # sc010: +0.51 s from 10.01 s on
    ("ja003", b";%timer.start\r\n%timer.start=80", b"%timer.start\r\n;%timer.start=80"),   # sc008: -0.8 s
]


def script_entries():
    """{BIND.AFS index: new script bytes} for the scripts in SCRIPT_EDITS."""
    sys.path.insert(0, HERE)
    import afs
    a = afs.Afs("bind")
    out = {}
    for name in dict.fromkeys(sc for sc, _, _ in SCRIPT_EDITS):
        i = a.index(name + ".txt")
        b = out.get(i) or a.read(i)
        for sc, old, new in SCRIPT_EDITS:
            if sc == name:
                assert len(old) == len(new) and b.count(old) == 1, (sc, old)
                b = b.replace(old, new)
        out[i] = b
    return out


def held_addr():
    return assemble(CAVE_SRC, origin=CAVE, extern={"HOLD_MAX": HOLD_MAX}, ee=True)[1]["held"]


def off(vaddr):
    return vaddr - SEG_VADDR + SEG_OFF


def patches():
    cave, _ = assemble(CAVE_SRC, origin=CAVE, extern={"HOLD_MAX": HOLD_MAX}, ee=True)
    assert len(cave) <= CAVE_SIZE, len(cave)
    hook, _ = assemble("jal 0x%x\nnop\nnop\nnop\nnop\nnop\nnop\n" % CAVE, origin=HOOK, ee=True)
    assert len(hook) == 4 * len(HOOK_ORIG)
    return [(HOOK, hook), (CAVE, cave)]


def patch_elf(elf, undo=False, orig=None):
    """elf: bytearray of SLPM_663.36, changed in place. orig: the original program (for --undo)."""
    for vaddr, new in patches():
        o = off(vaddr)
        if undo:
            elf[o:o + len(new)] = orig[o:o + len(new)]
            continue
        cur = bytes(elf[o:o + len(new)])
        if cur == new:
            continue
        if orig is not None:                  # an earlier version of the fix: start from the original
            cur = orig[o:o + len(new)]
        if vaddr == HOOK:
            assert list(struct.unpack("<7I", cur)) == HOOK_ORIG, "hook site is not the original code"
        elif vaddr == CAVE:
            assert struct.unpack_from("<I", cur)[0] == 0x27bdff60, "cave not ADXT_GetHdrInfo"
        elf[o:o + len(new)] = new
    return elf


def apply(disc, undo=False):
    sys.path.insert(0, HERE)
    import afs  # tools/afs.py knows where the original image is
    with open(afs.ISO, "rb") as f:
        f.seek(ELF_LBA * 2048)
        orig = f.read(ELF_SIZE)
    with open(disc, "r+b") as f:
        f.seek(ELF_LBA * 2048)
        elf = bytearray(f.read(ELF_SIZE))
        assert elf[:4] == b"\x7fELF"
        patch_elf(elf, undo, orig)
        f.seek(ELF_LBA * 2048)
        f.write(elf)


def main(argv):
    undo = "--undo" in argv
    argv = [a for a in argv if a != "--undo"]
    disc = argv[0] if argv else os.path.join(ROOT, "test_j.iso")
    apply(disc, undo)
    print(disc + ":", "timing fix removed" if undo else "timing fix applied (hook 0x%x, routine 0x%x)" % (HOOK, CAVE))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
