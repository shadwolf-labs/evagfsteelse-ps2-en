#!/usr/bin/env python3
"""
Match our script lines (script/ja/lines.tsv) against the finished PS1 translation (..\\..\\Evangelion 1 PSX):
story lines (script/ja/lines.tsv + script/en/lines.tsv) and choice-list rows (script/en/choices.tsv).
Read-only on the PS1 project.

The PS1 Japanese was typed in by eye from pictures, so comparison ignores line breaks, spaces, punctuation and
width (NFKC); near matches are scored with difflib.

Output script/ja/ps1match.tsv: id, kind, match (same | near | partial | new), score, ps1 id(s), ps1 japanese,
ps1 english, our japanese.  Prints a summary.
  same    = identical after normalising
  near    = similarity >= NEAR (small wording or reading differences: check by hand)
  partial = our line = several PS1 pictures joined, or one PS1 picture contains our line
  new     = nothing usable

Usage: ps1match.py [IN.tsv (default script/ja/lines.tsv; script/ja/pics.tsv for the pictures)] [NEAR=0.80]
"""
import collections
import csv
import difflib
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PS1 = os.path.normpath(os.path.join(ROOT, "..", "..", "Evangelion 1 PSX", "script"))
PUNCT = re.compile(r"[\s/、。，．,.!?！？・…‥〜～ー－―\-「」『』（）()〔〕?♪♥☆★…:：;；\"'“”]")


def norm(s):
    s = s.replace("〔?〕", "").replace("〔？〕", "")
    s = unicodedata.normalize("NFKC", s)
    return PUNCT.sub("", s)


def punct_end(s):
    """'?', '!', '...' or '' - how a line ends (ignoring line-break marks)"""
    s = unicodedata.normalize("NFKC", s.replace(" / ", "")).rstrip("、。,. ")
    if s.endswith(("?", "!?", "?!")):
        return "?"
    if s.endswith("!"):
        return "!"
    if s.endswith(("・", "…", "‥")):
        return "..."
    return ""


def read_tsv(path):
    with open(path, encoding="utf-8") as f:
        return [l.rstrip("\n").split("\t") for l in f if l.strip() and not l.startswith("#")]


def main(argv):
    src = argv[0] if argv else os.path.join(ROOT, "script", "ja", "lines.tsv")
    near = float(argv[1]) if len(argv) > 1 else 0.80
    ours = read_tsv(src)
    head, ours = ours[0], ours[1:]
    col = {h: i for i, h in enumerate(head)}
    ja1 = {r[0]: r[1] for r in read_tsv(os.path.join(PS1, "ja", "lines.tsv"))[1:]}
    en1 = {r[0]: r[1] for r in read_tsv(os.path.join(PS1, "en", "lines.tsv"))}
    ps1 = {}  # normalised -> (id, ja, en)
    allv = collections.defaultdict(list)  # normalised -> [(id, ja, en, neighbour norms)] (all PS1 occurrences)
    order = list(ja1)
    norms1 = [norm(ja1[k]) for k in order]
    for i, (pid, ja) in enumerate(ja1.items()):
        n = norm(ja)
        if n and pid in en1:
            ps1.setdefault(n, (pid, ja, en1[pid]))
            allv[n].append((pid, ja, en1[pid], set(norms1[max(0, i - 4):i] + norms1[i + 1:i + 5])))
    for r in read_tsv(os.path.join(PS1, "en", "choices.tsv")):
        for j, e in zip(r[1].split("|"), r[2].split("|")):
            n = norm(j)
            if n:
                ps1.setdefault(n, ("choice:" + r[0], j, e))
    keys = list(ps1)
    by_char = collections.defaultdict(set)
    for k in keys:
        for ch in set(k):
            by_char[ch].add(k)
    cache = {}
    out = []
    stats = collections.Counter()
    chars = collections.Counter()
    ournorms = [norm(r[col["japanese"]]) for r in ours]
    for ri, r in enumerate(ours):
        rid = r[col["id"] if "id" in col else col["pic"]]
        kind = r[col["kind"]] if "kind" in col else r[col["source"]]
        ja = r[col["japanese"]]
        fname = r[col["file"]] if "file" in col else rid
        n = norm(ja)
        if n in allv and len({c[2] for c in allv[n]}) > 1:
            # the same Japanese has different English in the PS1 game (by context, e.g. はい "Yes." / "Yes, ma'am."):
            # take the occurrence whose neighbouring lines (4 before, 4 after) match ours best
            mine = set(ournorms[max(0, ri - 4):ri] + ournorms[ri + 1:ri + 5])
            common = collections.Counter(c[2] for c in allv[n])
            pe = punct_end(ja)
            p = max(allv[n], key=lambda c: (min(len(c[3] & mine), 2), punct_end(c[1]) == pe, len(c[3] & mine),
                                            common[c[2]]))
            res = ("same", 1.0, p[0], p[1], p[2])
        elif n in cache:
            res = cache[n]
        elif not n:
            res = ("same", 1.0, "", ja, "")  # punctuation only ("・・・") - trivial
        elif n in ps1:
            p = ps1[n]
            res = ("same", 1.0, p[0], p[1], p[2])
        else:
            # candidates sharing many characters
            cnt = collections.Counter()
            for ch in set(n):
                if len(by_char[ch]) < 1500:
                    for k in by_char[ch]:
                        cnt[k] += 1
            best, bs = None, 0.0
            for k, _ in cnt.most_common(60):
                s = difflib.SequenceMatcher(None, n, k, autojunk=False).ratio()
                if s > bs:
                    best, bs = k, s
            if best and bs >= near:
                p = ps1[best]
                res = ("near", round(bs, 3), p[0], p[1], p[2])
            else:
                part = None
                if len(n) >= 6:
                    for k in (best,) if best else ():
                        if n in k or (len(k) >= 6 and k in n):
                            part = k
                if part:
                    p = ps1[part]
                    res = ("partial", round(bs, 3), p[0], p[1], p[2])
                else:
                    res = ("new", round(bs, 3), ps1[best][0] if best else "", ps1[best][1] if best else "",
                           ps1[best][2] if best else "")
            cache[n] = res
        cache[n] = res
        stats[(fname[:2] if fname[:2] in ("ja", "jb", "jc") else fname[:3], res[0])] += 1
        stats[("ALL", res[0])] += 1
        chars[res[0]] += len(n)
        out.append([rid, kind, res[0], str(res[1]), res[2], res[3], res[4], ja])
    path = os.path.join(ROOT, "script", "ja", os.path.basename(src)[:-4] + "_ps1match.tsv")
    with open(path, "w", encoding="utf-8", newline="\n") as w:
        w.write("id\tkind\tmatch\tscore\tps1_id\tps1_japanese\tps1_english\tjapanese\n")
        for o in out:
            w.write("\t".join(o) + "\n")
    groups = sorted({g for g, _ in stats})
    print(f"{'group':8} {'same':>6} {'near':>6} {'partial':>7} {'new':>6}")
    for g in groups:
        print(f"{g:8} {stats[(g, 'same')]:6} {stats[(g, 'near')]:6} {stats[(g, 'partial')]:7} {stats[(g, 'new')]:6}")
    print("characters:", dict(chars))
    print("->", path)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
