#!/usr/bin/env python3
"""
LZSS used by BIND.AFS entries: u32 unpacked size (little-endian), then classic Okumura LZSS: a flag byte read
LSB first (1 = literal byte, 0 = 2-byte reference), reference: ring position = b0 | (b1 & 0xF0) << 4,
length = (b1 & 0x0F) + 3; 4096-byte ring buffer, writing starts at 0xFEE.

The encoder only refers back to bytes it has already written, so the ring's starting fill does not matter.

Usage: lz.py d IN OUT | lz.py e IN OUT | lz.py test FILE...   (test = encode, decode, compare)
"""
import struct
import sys

N, F, THRESHOLD, R0 = 4096, 18, 2, 0xFEE


def decode(data, fill=0):
    size = struct.unpack_from("<I", data)[0]
    win = bytearray([fill]) * N
    r = R0
    out = bytearray()
    i, n = 4, len(data)
    while len(out) < size and i < n:
        flags = data[i]
        i += 1
        for b in range(8):
            if len(out) >= size or i >= n:
                break
            if flags & (1 << b):
                c = data[i]
                i += 1
                out.append(c)
                win[r] = c
                r = (r + 1) & 0xFFF
            else:
                if i + 1 >= n:
                    i = n
                    break
                p = data[i] | ((data[i + 1] & 0xF0) << 4)
                ln = (data[i + 1] & 0x0F) + 3
                i += 2
                for k in range(ln):
                    c = win[(p + k) & 0xFFF]
                    out.append(c)
                    win[r] = c
                    r = (r + 1) & 0xFFF
    return bytes(out[:size])


def is_packed(data):
    """True if the entry looks LZSS-packed: plausible size header that decodes to exactly that many bytes."""
    if len(data) < 5:
        return False
    size = struct.unpack_from("<I", data)[0]
    if not (len(data) - 4 <= size * 9 // 8 + 16 and 0 < size <= 32 * len(data) and size < 64 << 20):
        return False
    try:
        return len(decode(data)) == size
    except Exception:
        return False


def encode(src):
    src = bytes(src)
    n = len(src)
    out = bytearray(struct.pack("<I", n))
    heads = {}  # 3-byte key -> list of positions (most recent last)
    i = 0
    flagpos = None
    bit = 8
    maxdist = N - F

    def put_flag(literal):
        nonlocal flagpos, bit
        if bit == 8:
            flagpos = len(out)
            out.append(0)
            bit = 0
        if literal:
            out[flagpos] |= 1 << bit
        bit += 1

    def add(pos):
        if pos + 3 <= n:
            heads.setdefault(src[pos:pos + 3], []).append(pos)

    while i < n:
        best_len, best_pos = 0, 0
        if i + 3 <= n:
            cands = heads.get(src[i:i + 3])
            if cands:
                lim = min(F, n - i)
                for j in reversed(cands[-64:]):
                    if i - j > maxdist:
                        break
                    ln = 3
                    while ln < lim and src[j + ln] == src[i + ln]:
                        ln += 1
                    if ln > best_len:
                        best_len, best_pos = ln, j
                        if ln == lim:
                            break
        if best_len >= THRESHOLD + 1:
            put_flag(False)
            p = (R0 + best_pos) & 0xFFF
            out.append(p & 0xFF)
            out.append(((p >> 4) & 0xF0) | (best_len - 3))
            for k in range(best_len):
                add(i + k)
            i += best_len
        else:
            put_flag(True)
            out.append(src[i])
            add(i)
            i += 1
    return bytes(out)


def main(argv):
    if len(argv) >= 3 and argv[0] in ("d", "e"):
        d = open(argv[1], "rb").read()
        open(argv[2], "wb").write(decode(d) if argv[0] == "d" else encode(d))
    elif argv and argv[0] == "test":
        for p in argv[1:]:
            d = open(p, "rb").read()
            e = encode(d)
            print(p, len(d), "->", len(e), "OK" if decode(e) == d else "FAIL")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
