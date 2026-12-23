#!/usr/bin/env python3
"""
CRI AFS archives of this game (BIND.AFS, BINDADX.AFS), read straight from the disc image (no 900 MB copy on C:).

Layout (checked 2026-12-21): "AFS\\0", u32 count, count x (u32 offset, u32 size), then (u32 offset, u32 size) of
the name directory; entries start at 2048-byte boundaries with zero padding; the directory (48-byte records:
32-byte name, 16 more bytes kept as they are) follows the last entry at the next 2048 boundary; the file is
padded with zeros to a multiple of 2048 (BIND.AFS has extra zero sectors at the end: kept, see SIZE_PAD).

Usage:
  afs.py list   [bind|adx]                 index, offset, size, name
  afs.py check  [bind|adx]                 rebuild from the original entries, compare with the disc (md5)
  afs.py get    NAME|INDEX ... OUTDIR      copy entries out (raw, still LZSS-packed where they are)
  afs.py texts  OUTDIR                     every .txt entry, unpacked if LZSS-packed (+ index.tsv)
"""
import hashlib
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ISO = os.path.join(ROOT, "Shin Seiki Evangelion - Koutetsu no Girlfriend Tokubetsu-hen (Japan).iso")
ARCH = {  # name: (LBA on the original disc, file size on disc, .ALS name list)
    "bind": (1841, 885393408, "BIND.ALS"),
    "adx": (434208, 643504128, "BINDADX.ALS"),
}
SECTOR = 2048


class Afs:
    def __init__(self, which="bind", iso=ISO):
        self.which = which
        lba, self.disc_size, _ = ARCH[which]
        self.base = lba * SECTOR
        self.f = open(iso, "rb")
        self.f.seek(self.base)
        head = self.f.read(8)
        assert head[:4] == b"AFS\0", head
        n = struct.unpack("<I", head[4:])[0]
        raw = self.f.read(8 * n + 8)
        self.entries = [struct.unpack_from("<II", raw, 8 * i) for i in range(n)]
        self.dir_off, self.dir_size = struct.unpack_from("<II", raw, 8 * n)
        self.f.seek(self.base + self.dir_off)
        self.dirblob = self.f.read(self.dir_size)
        self.names = [self.dirblob[48 * i:48 * i + 32].split(b"\0")[0].decode("ascii") for i in range(n)]
        self.first = self.entries[0][0]

    def read(self, i):
        o, s = self.entries[i]
        self.f.seek(self.base + o)
        return self.f.read(s)

    def index(self, key):
        if isinstance(key, int) or key.isdigit():
            return int(key)
        hits = [i for i, nm in enumerate(self.names) if nm.lower() == key.lower()]
        if len(hits) != 1:
            raise KeyError(f"{key}: {len(hits)} entries with that name")
        return hits[0]


def pad(n, a=SECTOR):
    return (n + a - 1) // a * a


def build(afs, replace, out):
    """Write a new AFS: afs = original Afs, replace = {index: bytes}. Returns (file size, new entry table).
    Entries keep their order; offsets are recomputed (2048-aligned). The name directory is copied, with the
    size field of replaced entries left alone (the game reads sizes from the table; checked later in game)."""
    n = len(afs.entries)
    table = []
    pos = afs.first
    for i in range(n):
        size = len(replace[i]) if i in replace else afs.entries[i][1]
        table.append((pos, size))
        pos = pad(pos + size)
    dir_off = pos
    end = pad(dir_off + afs.dir_size)
    extra = afs.disc_size - pad(afs.dir_off + afs.dir_size)  # trailing zero sectors of the original
    total = end + max(extra, 0)
    h = hashlib.md5()
    with (open(out, "wb") if isinstance(out, str) else out if out is not None else _Null()) as w:
        def put(b):
            h.update(b)
            w.write(b)
        hdr = b"AFS\0" + struct.pack("<I", n) + b"".join(struct.pack("<II", o, s) for o, s in table)
        hdr += struct.pack("<II", dir_off, afs.dir_size)
        put(hdr + b"\0" * (afs.first - len(hdr)))
        for i in range(n):
            d = replace[i] if i in replace else afs.read(i)
            put(d + b"\0" * (pad(len(d)) - len(d)))
        put(afs.dirblob + b"\0" * (pad(afs.dir_size) - afs.dir_size))
        put(b"\0" * (total - end))
    return total, table, h.hexdigest()


class _Null:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def write(self, b):
        pass


def disc_md5(afs):
    h = hashlib.md5()
    afs.f.seek(afs.base)
    left = afs.disc_size
    while left:
        b = afs.f.read(min(left, 1 << 24))
        h.update(b)
        left -= len(b)
    return h.hexdigest()


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd = argv[0]
    if cmd == "list":
        a = Afs(argv[1] if len(argv) > 1 else "bind")
        for i, ((o, s), nm) in enumerate(zip(a.entries, a.names)):
            print(f"{i}\t{o}\t{s}\t{nm}")
    elif cmd == "check":
        a = Afs(argv[1] if len(argv) > 1 else "bind")
        size, _, md5 = build(a, {}, None)
        orig = disc_md5(a)
        print(f"{a.which}: rebuilt {size:,} bytes md5 {md5}; disc {a.disc_size:,} bytes md5 {orig}")
        print("IDENTICAL" if (size, md5) == (a.disc_size, orig) else "DIFFERENT")
        return 0 if md5 == orig else 1
    elif cmd == "get":
        a = Afs("bind")
        out = argv[-1]
        os.makedirs(out, exist_ok=True)
        for k in argv[1:-1]:
            i = a.index(k)
            with open(os.path.join(out, a.names[i]), "wb") as w:
                w.write(a.read(i))
    elif cmd == "texts":
        sys.path.insert(0, HERE)
        import lz
        a = Afs("bind")
        out = argv[1]
        os.makedirs(out, exist_ok=True)
        rows = []
        for i, nm in enumerate(a.names):
            if not nm.lower().endswith(".txt"):
                continue
            d = a.read(i)
            packed = lz.is_packed(d)
            t = lz.decode(d) if packed else d
            with open(os.path.join(out, nm), "wb") as w:
                w.write(t)
            rows.append(f"{i}\t{nm}\t{len(d)}\t{'lzss' if packed else 'plain'}\t{len(t)}")
        with open(os.path.join(out, "index.tsv"), "w", encoding="utf-8") as w:
            w.write("index\tname\tstored\tform\tsize\n" + "\n".join(rows) + "\n")
        print(len(rows), "text entries ->", out)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
