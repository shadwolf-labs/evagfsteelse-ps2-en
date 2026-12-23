r"""The whole script in one workbook: script/GoSSE_script.xlsx (not in git: game text).
(Idea and layout from ..\..\Oh My Goddess PS2\tools\script_xlsx.py.)

Sheets:
  Text      every subtitle picture: picture id, scene, speaker, Japanese (from the picture), English as built,
            origin (ps1 = the PS1 Girlfriend of Steel line reused, new = translated for this game)
  Labels    move / choice labels;  Messages  system and memory-card messages;  Scenes  Scene Replay titles;
  Credits   staff credits (ending)

  python -X utf8 tools/script_xlsx.py          (needs openpyxl, so no -I)
"""
import csv
import os
import re

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "script", "GoSSE_script.xlsx")


def tsv(path, comments=False):
    rows = []
    for r in csv.reader(open(os.path.join(ROOT, path), encoding="utf-8"), delimiter="\t", quoting=csv.QUOTE_NONE):
        if comments and (not r or r[0].startswith("#")):
            continue
        rows.append(r)
    return rows


def scene_of(pic):
    m = re.match(r"(a|g|end|j)([a-z]?)(\d+)([a-z]?)", pic)
    if not m:
        return ""
    if pic.startswith("end"):
        return "end" + pic[3]
    if pic.startswith("j"):
        return "ja00" + {"a": "1", "b": "2", "c": "3"}.get(pic[1], "?")
    if pic.startswith("a"):
        n = re.match(r"a(\d\d)([a-z]?)", pic)
        return "ava0%s%s" % (n.group(1), n.group(2))
    n = re.match(r"g(\d\d)([a-z]?)", pic)
    return "game%s%s" % (n.group(1), n.group(2))


def sheet(wb, title, header, rows, widths):
    ws = wb.create_sheet(title)
    ws.append(header)
    for c in ws[1]:
        c.font = Font(bold=True)
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"


# text painted into background pictures (tools/bgsigns.py, tools/piccards.py; DECISIONS 11)
PICTURE_TEXT = [
    ["gfront18", "赤木博士研究室 / 不在", "Dr. Akagi's Lab / OUT"],
    ["gfront23", "待機用詰所", "Pilot Standby Room"],
    ["gfront04", "大浴場", "Baths"],
    ["school04", "家庭科室", "Home Ec"],
    ["c130, jibyoin", "戦略自衛隊病院", "JSSDF Hospital"],
    ["ce011bg", "隊員食堂", "Mess Hall"],
    ["c106", "そして、日曜日の朝", "And then, / Sunday morning"],
    ["c143t", "新兵器・垂直式使徒キャッチャー", "New Weapon: Vertical Angel Catcher"],
]


def main():
    wb = Workbook()
    wb.remove(wb.active)
    ja = {r[0]: r for r in tsv("script/ja/pics.tsv")[1:]}
    text = []
    for pic, en, origin in tsv("script/en/pics.tsv")[1:]:
        j = ja.get(pic, [pic, "", "", "", "", ""])
        text.append([pic, scene_of(pic), j[4], j[5], en, origin])
    sheet(wb, "Text", ["picture", "scene", "speaker", "Japanese", "English", "origin"], text, [11, 9, 12, 50, 60, 7])
    sheet(wb, "Labels", ["Japanese", "English"], [r[:2] for r in tsv("script/en/labels.tsv", True)], [30, 40])
    sheet(wb, "Messages", ["record", "Japanese", "English"],
          [r[:3] for r in tsv("script/en/messages.tsv", True)], [8, 60, 60])
    sheet(wb, "Scenes", ["picture", "line", "number", "Japanese", "English"],
          [r[:5] for r in tsv("script/en/scenes.tsv", True)], [8, 6, 8, 30, 40])
    sheet(wb, "Credits", ["group", "blocks", "align", "Japanese", "English"],
          [r[:5] for r in tsv("script/en/credits.tsv", True)], [8, 10, 6, 40, 45])
    sheet(wb, "Pictures", ["picture", "Japanese", "English"], PICTURE_TEXT, [12, 34, 40])
    wb.save(OUT)
    print(f"{OUT}: {len(text)} pictures")


if __name__ == "__main__":
    main()
