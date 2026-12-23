#!/usr/bin/env python3
"""8-bit BMP read/write in the exact layout of the game's pictures (BITMAPINFOHEADER, bottom-up rows, 72 dpi
fields 0x0B12, biClrUsed = palette entries actually stored)."""
import struct


def read(data):
    off = struct.unpack_from("<I", data, 10)[0]
    w, h = struct.unpack_from("<ii", data, 18)
    bpp = struct.unpack_from("<H", data, 28)[0]
    assert bpp == 8, bpp
    n = struct.unpack_from("<I", data, 46)[0] or 256
    pal = [tuple(data[54 + 4 * i:54 + 4 * i + 3][::-1]) for i in range(n)]   # RGB
    stride = (w + 3) & ~3
    rows = [data[off + stride * (h - 1 - y):off + stride * (h - 1 - y) + w] for y in range(h)]
    return w, h, pal, b"".join(rows)


def write(w, h, pal, pixels):
    """pal = list of (r, g, b); pixels = w*h bytes, top row first."""
    n = len(pal)
    stride = (w + 3) & ~3
    off = 54 + 4 * n
    size = off + stride * h + 2   # the originals end with 2 zero bytes, counted in the size
    out = bytearray(b"BM" + struct.pack("<IHHI", size, 0, 0, off))
    out += struct.pack("<IiiHHIIiiII", 40, w, h, 1, 8, 0, 0, 0xB12, 0xB12, n, n)
    for r, g, b in pal:
        out += bytes((b, g, r, 0))
    pad = bytes(stride - w)
    for y in range(h - 1, -1, -1):
        out += pixels[y * w:(y + 1) * w] + pad
    return bytes(out) + b"\0\0"
