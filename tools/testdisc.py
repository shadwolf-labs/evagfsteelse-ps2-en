#!/usr/bin/env python3
"""
Build the test disc test_j.iso: the original image with BIND.AFS entries replaced.

  testdisc.py NAME=LOCALFILE ... [--out test_j.iso]

If the new BIND.AFS has the original size, test_j.iso is a copy of the original (made once, kept) with the
archive rewritten in its place: fast, and nothing else on the disc moves. Otherwise the archive is written
to work/BIND.AFS and tools/ps2/isopatch.py builds the image (slow).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import afs  # noqa: E402

ROOT = os.path.dirname(HERE)


def write_disc(replace, out):
    a = afs.Afs("bind")
    size, table, md5 = afs.build(a, replace, None)
    if size == a.disc_size:
        if not os.path.exists(out) or os.path.getsize(out) != os.path.getsize(afs.ISO):
            print("copying the original image to", out)
            shutil.copyfile(afs.ISO, out)
        with open(out, "r+b") as w:
            w.seek(a.base)
            afs.build(a, replace, _Seq(w))
        print(f"{out}: BIND.AFS rewritten in place ({len(replace)} entries replaced), md5 {md5}")
    else:
        import isopatch
        tmp = os.path.join(ROOT, "work", "BIND.AFS")
        afs.build(a, replace, tmp)
        isopatch.build(afs.ISO, out, {"BIND.AFS": open(tmp, "rb").read()})
        os.remove(tmp)
        print(f"{out}: built with isopatch (BIND.AFS {size:,} bytes, original {a.disc_size:,})")


class _Seq:
    """File-like wrapper so afs.build can write into an open image at the current position."""
    def __init__(self, f):
        self.f = f

    def __enter__(self):
        return self.f

    def __exit__(self, *a):
        return False


def main(argv):
    out = os.path.join(ROOT, "test_j.iso")
    if "--out" in argv:
        i = argv.index("--out")
        out = argv[i + 1]
        argv = argv[:i] + argv[i + 2:]
    a = afs.Afs("bind")
    rep = {}
    for arg in argv:
        name, _, local = arg.partition("=")
        rep[a.index(name)] = open(local, "rb").read()
    a.f.close()
    write_disc(rep, out)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
