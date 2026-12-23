#!/usr/bin/env python3
"""
Dump every player-visible text line of the game scripts (work/text/*.txt, from afs.py texts) to
script/ja/lines.tsv:  id, file, line_no, kind, speaker, voice, japanese

kind: dialog  = Speaker「$voice text」N   (the text inside the brackets, without the $voice id)
      select  = %select.set=label,TEXT    (choice text; label-only choices are skipped)
      move    = %cmnd.move.N=label,TEXT   (only where a second field exists)
      talk    = %cmnd.talk.call.N=label,TEXT
Comment text (after ;) and developer files are left out. Ids: FILE:LINE (stable as long as the Japanese
file does not change; we never edit the Japanese files, the build writes new ones).

Usage: dump_script.py [TEXTDIR] [OUT.tsv]
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# Files the game can play (story, walk-around, film scenes, endings, AI/variables). Developer/test files out.
GAME_FILES = re.compile(r"^(ava0\d\d\w*|game\d\d\w*|ja00\d\w*|c\d\w*|cending|cgfront|cstaff|kako\d|ai\d\d|staff)\.txt$",
                        re.I)
DIALOG = re.compile(r"^(?P<sp>[^「;%\s][^「]*?)「(?P<body>.*?)(」(?P<tail>[^」]*))?$")  # a few lines lack the 」
VOICE = re.compile(r"^\$(?P<v>[A-Za-z0-9_]+)\s?")
JP = re.compile(r"[\u3000-\u30ff\u4e00-\u9fff\uff00-\uffef]")


def strip_comment(line):
    # ';' starts a comment, but not inside 「」 (dialogue may contain a full-width ；, never ASCII ;)
    depth = 0
    for i, ch in enumerate(line):
        if ch == "「":
            depth += 1
        elif ch == "」":
            depth -= 1
        elif ch == ";" and depth <= 0:
            return line[:i]
    return line


def parse(path):
    name = os.path.basename(path)
    with open(path, "rb") as f:
        raw = f.read()
    text = raw.decode("cp932")
    for no, line in enumerate(text.split("\r\n"), 1):
        s = strip_comment(line).strip()
        if not s:
            continue
        m = DIALOG.match(s)
        if m and not s.startswith("%"):
            body = m.group("body")
            v = VOICE.match(body)
            voice = v.group("v") if v else ""
            if v:
                body = body[v.end():]
            yield dict(file=name, line=no, kind="dialog", speaker=m.group("sp").strip(), voice=voice, ja=body)
            continue
        m = re.match(r"^%(select\.set|cmnd\.move\.\d+|cmnd\.talk\.call\.\d+)=(.*)$", s)
        if m:
            parts = m.group(2).split(",", 1)
            if len(parts) == 2 and JP.search(parts[1]):
                kind = {"s": "select", "c": "move" if "move" in m.group(1) else "talk"}[m.group(1)[0]]
                yield dict(file=name, line=no, kind=kind, speaker="", voice="", ja=parts[1].strip())
            elif m.group(1) == "select.set" and JP.search(parts[0]):
                yield dict(file=name, line=no, kind="select", speaker="", voice="", ja=parts[0].strip())
            elif "move" in m.group(1) and JP.search(parts[0]):
                # destination given only by its label: the label may be what the move menu shows (check in game)
                yield dict(file=name, line=no, kind="movelabel", speaker="", voice="", ja=parts[0].strip())


def main(argv):
    src = argv[0] if argv else os.path.join(ROOT, "work", "text")
    out = argv[1] if len(argv) > 1 else os.path.join(ROOT, "script", "ja", "lines.tsv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rows = []
    for fn in sorted(os.listdir(src)):
        if GAME_FILES.match(fn):
            rows.extend(parse(os.path.join(src, fn)))
    with open(out, "w", encoding="utf-8", newline="\n") as w:
        w.write("id\tfile\tline\tkind\tspeaker\tvoice\tjapanese\n")
        for r in rows:
            rid = f"{r['file'][:-4]}:{r['line']}"
            w.write(f"{rid}\t{r['file']}\t{r['line']}\t{r['kind']}\t{r['speaker']}\t{r['voice']}\t{r['ja']}\n")
    kinds = {}
    for r in rows:
        kinds[r["kind"]] = kinds.get(r["kind"], 0) + 1
    print(len(rows), "lines", kinds, "->", out)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
