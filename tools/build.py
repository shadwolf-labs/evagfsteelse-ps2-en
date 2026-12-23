#!/usr/bin/env python3
"""
Build the English test disc (test_j.iso) from the original image (never changed).

Also the subtitle timing fix (tools/timerfix.py: program patch + scene-script edits).

Now: every subtitle picture that has English in script/en/pics.tsv is redrawn (tools/textpic.py), LZSS-packed and
put back into BIND.AFS; pictures without English stay Japanese. More parts (menus, system text) are added here as
they are done.

  build.py [--out FILE.iso] [--only PREFIX,...] (only pictures whose name starts with a prefix, for quick tests)
           [--no-subs] [--no-ui]

Packed pictures are cached in work/cache (key = text + overflow + renderer version), so rebuilds are quick.
"""
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import afs  # noqa: E402
import lz  # noqa: E402
import testdisc  # noqa: E402
import textpic  # noqa: E402
import timerfix  # noqa: E402

RENDER_VERSION = "1"   # bump when textpic.py changes how pictures look


def read_tsv(path):
    with open(path, encoding="utf-8") as f:
        rows = [l.rstrip("\n").split("\t") for l in f if l.strip() and not l.startswith("#")]
    return rows[1:]


def subtitle_entries(only=None):
    ja = {r[0]: r for r in read_tsv(os.path.join(ROOT, "script", "ja", "pics.tsv"))}
    cache = os.path.join(ROOT, "work", "cache")
    os.makedirs(cache, exist_ok=True)
    out = {}
    for r in read_tsv(os.path.join(ROOT, "script", "en", "pics.tsv")):
        pic, en = r[0], r[1] if len(r) > 1 else ""
        if not en or (only and not pic.startswith(tuple(only))):
            continue
        idx, ov = int(ja[pic][1]), int(ja[pic][2])
        key = hashlib.sha1(f"{RENDER_VERSION}|{ov}|{en}".encode("utf-8")).hexdigest()
        cp = os.path.join(cache, key + ".prs")
        if os.path.exists(cp):
            data = open(cp, "rb").read()
        else:
            data = lz.encode(textpic.render(en, ov))
            with open(cp, "wb") as f:
                f.write(data)
        out[idx] = data
    return out


def label_entries():
    """move / choice label atlases (tools/labels.py)"""
    import labels
    a = afs.Afs()
    out = {}
    for name, bmp in labels.build().items():
        out[a.index(name)] = lz.encode(bmp)
    import uispec
    out.update(uispec.build())
    return out


def main(argv):
    out = os.path.join(ROOT, "test_j.iso")
    only = None
    if "--out" in argv:
        out = argv[argv.index("--out") + 1]
    if "--only" in argv:
        only = argv[argv.index("--only") + 1].split(",")
    replace = {}
    if "--no-subs" not in argv:
        subs = subtitle_entries(only)
        print(len(subs), "subtitle pictures in English")
        replace.update(subs)
    if "--no-ui" not in argv:
        ui = label_entries()
        print(len(ui), "label pictures in English")
        replace.update(ui)
    scripts = timerfix.script_entries()
    print(len(scripts), "scene scripts with the timing corrections switched off (timerfix.py)")
    replace.update(scripts)
    testdisc.write_disc(replace, out)
    timerfix.apply(out)
    print("program: subtitle clock waits for the voice (timerfix.py)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
