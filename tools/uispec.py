#!/usr/bin/env python3
"""
What to repaint in each interface picture (tools/uipic.py does the painting).
Cells come from the program's sprite tables (NOTES.md "Labels ..."), checked against the pictures.
build() -> {afs index: packed bytes}.   Usage: uispec.py [NAME ...]  (writes previews to work/uiprev/)
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from uipic import Pic, GREEN  # noqa: E402

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
ORANGE = (238, 156, 0)

# ---- move screen -------------------------------------------------------------------------------------------
# move_p0: place names (white, 160x32 cells) + the right-hand panel
MOVE_NAMES = [
    # (x, y, w), Japanese (for reference), English
    ((0, 0, 160), "テニスコート裏", "Behind the tennis courts"),
    ((0, 32, 160), "下駄箱", "Shoe lockers"),
    ((0, 64, 160), "廊下", "Hallway"),
    ((0, 96, 160), "教室", "Classroom"),
    ((0, 128, 160), "屋上", "Rooftop"),
    ((0, 160, 160), "図書室", "Library"),
    ((0, 192, 160), "家庭科室", "Home ec room"),
    ((0, 224, 160), "ＩＣＵ", "ICU"),
    ((0, 256, 160), "ロビー", "Lobby"),
    ((0, 288, 160), "トイレ", "Restroom"),
    ((0, 320, 160), "待機用詰所", "Pilot standby room"),
    ((0, 352, 160), "零号機ケイジ", "Unit-00 Cage"),
    ((0, 384, 160), "初号機ケイジ", "Unit-01 Cage"),
    ((0, 416, 160), "弐号機ケイジ", "Unit-02 Cage"),
    ((0, 448, 160), "中央作戦司令室", "Central Command Room"),
    ((0, 480, 160), "新歌舞伎町某所", "Somewhere in Shin-Kabukicho"),
    ((160, 0, 160), "自動販売機コーナー", "Vending machines"),
    ((160, 32, 160), "男子ロッカールーム", "Boys' locker room"),
    ((160, 64, 160), "ジオフロント・ゲート", "GeoFront Gate"),
    ((160, 96, 160), "Ｅ－１エスカレーター", "E-1 Escalator"),
    ((160, 128, 160), "Ｖ－１エレベーター", "V-1 Elevator"),
    ((160, 160, 160), "Ａ－１通路", "A-1 Corridor"),
    ((160, 192, 160), "Ｂ－１通路", "B-1 Corridor"),
    ((160, 224, 160), "Ｂ－２通路", "B-2 Corridor"),
    ((160, 256, 160), "Ｃ－１通路", "C-1 Corridor"),
    ((160, 288, 160), "Ｃ－２通路", "C-2 Corridor"),
    ((160, 320, 160), "Ｄ－５区画", "Block D-5"),
    ((160, 352, 160), "Ｇ－４通路", "G-4 Corridor"),
    ((160, 384, 128), "Ｌ－１", "L-1"),
    ((160, 416, 128), "Ｌ－２", "L-2"),
    ((160, 448, 128), "Ｌ－３", "L-3"),
    ((160, 480, 128), "Ｌ－４", "L-4"),
    ((320, 288, 160), "Ｌ－２エレベーターホール", "L-2 Elevator Hall"),
    ((320, 320, 160), "Ｌ－３エレベーターホール", "L-3 Elevator Hall"),
    ((320, 352, 160), "Ｌ－４エレベーターホール", "L-4 Elevator Hall"),
    ((288, 384, 96), "東", "East"),
    ((288, 416, 96), "西", "West"),
    ((288, 448, 96), "南", "South"),
    ((288, 480, 96), "北", "North"),
    ((384, 384, 128), "玄関", "Entrance"),
]

# move_p1: map tags, white (x 0) and orange (x 96) versions, 96x32 each
MOVE_TAGS = [
    (0, "テニスコート裏", "Tennis courts"), (32, "下駄箱", "Shoe lockers"), (64, "廊下", "Hallway"),
    (96, "教室", "Classroom"), (128, "屋上", "Rooftop"), (160, "図書室", "Library"),
    (192, "家庭科室", "Home ec"), (224, "玄関", "Entrance"), (256, "ＩＣＵ", "ICU"), (288, "ロビー", "Lobby"),
    (320, "トイレ", "Restroom"), (352, "東", "East"), (384, "西", "West"), (416, "南", "South"),
    (448, "北", "North"),
]


def move_p0():
    p = Pic("move_p0.prs")
    for (x, y, w), _ja, en in MOVE_NAMES:
        p.fill((x, y, w, 32), GREEN)
        p.text((x, y, w, 32), en, WHITE, size=21)
    # right panel
    p.fill((327, 6, 181, 24), BLACK)
    p.text((327, 6, 181, 24), "Select a destination", (253, 246, 102), size=19, bg=BLACK)
    p.fill((334, 49, 165, 22), (227, 25, 25))
    p.text((334, 49, 165, 22), "Current location", WHITE, size=20, bg=(227, 25, 25))
    p.fill((334, 185, 165, 22), ORANGE)
    p.text((334, 185, 165, 22), "Destination", WHITE, size=20, bg=ORANGE)
    # button hints: keep the three button icons, replace the words
    for x0, x1, t in ((347, 391, "Change"), (410, 452, "OK"), (468, 508, "Back")):
        p.fill((x0, 266, x1 - x0, 20), BLACK)
        p.text((x0, 266, x1 - x0, 20), t, ORANGE, size=17, bg=BLACK, align="l" if t != "OK" else "c")
    return p


def move_p1():
    p = Pic("move_p1.prs")
    for y, _ja, en in MOVE_TAGS:
        for x, col in ((0, WHITE), (96, ORANGE)):
            r = p.inside((x, y, 96, 32))
            p.fill(r, BLACK)
            p.text(r, en, col, size=18, bg=BLACK, minsize=11)
    # red "you are here" tags (現在地): plain red box, white text
    red = (227, 25, 25)
    for r in ((15, 483, 68, 19), (100, 481, 66, 19)):
        p.fill(r, red)
        p.text(r, "You are here", WHITE, size=16, bg=red, minsize=11)
    return p


# move_map0-6: map pictures. Name tag at the bottom left (white frame, black inside); NERV maps have vertical
# labels (redrawn reading top to bottom) and a legend.
MAP_TAGS = {0: "Tokyo-3 Junior High", 1: "JSSDF Hospital", 2: "Shin-Kabukicho", 3: "NERV HQ", 4: "NERV HQ",
            5: "NERV HQ", 6: "NERV HQ"}
# (box found in the picture: x, y, w, h), English; v = vertical, h = horizontal (l/r = keep left/right edge)
MAP_LABELS = {
    3: [("v", (128, 81, 17, 80), "B-1 Corridor"), ("v", (200, 82, 16, 80), "B-2 Corridor"),
        ("v", (272, 82, 16, 80), "Block D-5"), ("v", (32, 83, 15, 144), "GeoFront Gate"),
        ("v", (112, 186, 17, 80), "A-1 Corridor"), ("v", (255, 186, 17, 81), "C-1 Corridor"),
        ("v", (322, 186, 28, 129), "L-1 Elevator Hall"), ("v", (176, 187, 28, 112), "E-1 Escalator"),
        ("v", (392, 188, 29, 95), "V-1 Elevator"), ("hl", (382, 96, 71, 16), "C-2 Corridor")],
    4: [("v", (144, 82, 17, 152), "Boys' locker room"), ("v", (215, 83, 18, 152), "Vending machines"),
        ("v", (280, 82, 28, 151), "L-2 Elevator Hall"), ("v", (359, 83, 18, 167), "V-1 Elevator")],
    5: [("v", (103, 83, 17, 118), "Dr. Akagi's lab"), ("v", (176, 83, 17, 84), "G-4 Corridor"),
        ("v", (280, 82, 28, 151), "L-3 Elevator Hall"), ("v", (359, 83, 18, 167), "V-1 Elevator"),
        ("v", (175, 195, 18, 150), "Central Command Room")],
    6: [("hr", (103, 64, 82, 17), "Pilot standby room"), ("hr", (71, 96, 97, 17), "Unit-00 Cage"),
        ("hr", (53, 127, 98, 17), "Unit-01 Cage"), ("hr", (38, 160, 97, 17), "Unit-02 Cage"),
        ("v", (280, 82, 28, 151), "L-4 Elevator Hall"), ("v", (359, 83, 18, 167), "V-1 Elevator")],
}
CHOME = [((97, 102, 56, 17), "Block 1"), ((192, 103, 54, 17), "Block 3"), ((285, 138, 54, 17), "Block 5"),
         ((92, 160, 54, 17), "Block 2"), ((199, 165, 54, 17), "Block 4"), ((162, 228, 54, 17), "Block 6")]


def move_map(n):
    def make():
        p = Pic("move_map%d.prs" % n)
        tag = p.inside((8, 326, 200 if n == 1 else 147, 37))
        p.fill(tag, BLACK)
        p.text(tag, MAP_TAGS[n], WHITE, size=23, bg=BLACK)
        for kind, (x, y, w, h), en in MAP_LABELS.get(n, []):
            p.erase_text((x - 2, y, w + 4, h + 2))
            if kind == "v":
                p.text_v((x, y, w, h + 2), en, WHITE, size=17)
            elif kind == "hl":
                p.text_h((x, y, 130, h + 2), en, WHITE, size=16, align="l")
            else:
                p.text_h((x + w - 180, y, 180, h + 2), en, WHITE, size=16, align="r")
        if n >= 3:   # legend: pink = you are here, orange = destination
            p.erase_text((40, 270, 56, 20))
            p.erase_text((42, 294, 54, 20))
            p.text_h((42, 271, 120, 18), "You are here", WHITE, size=16)
            p.text_h((44, 295, 120, 18), "Destination", WHITE, size=16)
        if n == 2:
            for r, en in CHOME:
                p.fill(r, BLACK)
                p.text(r, en, (181, 247, 245), size=15, bg=BLACK, minsize=10)
        return p
    return make


# ---- title screen ------------------------------------------------------------------------------------------
TITLE_BUTTONS = ["New Game", "Continue", "Config", "Scene Replay"]   # 最初から 続きから コンフィグ シーン再生
CREDIT = "Translation by shadwolf-labs"


def m_menu0():
    """title picture: the Japanese logo art stays; credit line in the white area above the NEON GENESIS logo"""
    p = Pic("m_menu0.prs")
    p.text_h((44, 74, 205, 20), CREDIT, (70, 70, 70), size=17, edge=(255, 255, 255))
    return p


def m_menu1():
    p = Pic("m_menu1.prs")
    for k, en in enumerate(TITLE_BUTTONS):
        for x, col in ((160, (166, 127, 33)), (320, (246, 187, 43))):
            r = p.inside((x, 384 + 32 * k, 160, 32), (51, 51, 51))
            p.fill(r, (51, 51, 51))
            p.text(r, en, col, size=21, bg=(51, 51, 51))
    return p


# ---- in-game menu, save / load -----------------------------------------------------------------------------
GOLD_DIM, GOLD, BTN = (166, 127, 33), (246, 187, 43), (51, 51, 51)
SUB_MENU = ["Save", "Load", "Config", "Back"]            # セーブ ロード コンフィグ もどる
SAVE_PLACES = ["NO DATA", "Tokyo-3 Junior High", "NERV HQ", "Shin-Kabukicho", "JSSDF Hospital", "JSSDF Hospital",
               "Intermission", "Intermission"]          # save_p1 list, rows of 32 from y 128, centred on x 240
HINT = (255, 175, 0)


def button(p, cell, en, col, size=21):
    r = p.inside(cell, BTN)
    p.fill(r, BTN)
    p.text(r, en, col, size=size, bg=BTN)


def s_menu():
    p = Pic("s_menu.prs")
    for k, en in enumerate(SUB_MENU):
        r = p.within((20, 15 + 32 * k, 168, 32), (109, 89, 42))
        p.fill(r, BTN)
        p.text(r, en, GOLD_DIM, size=21, bg=BTN)
        button(p, (352, 32 * k, 160, 32), en, GOLD_DIM)
        button(p, (352, 128 + 32 * k, 160, 32), en, GOLD)
    return p


def save_p0():
    p = Pic("save_p0.prs")
    p.fill((28, 8, 157, 50), BLACK)
    p.text((28, 8, 157, 50), "LOAD", WHITE, size=46, bg=BLACK)
    p.erase_text((14, 384, 175, 58), to=BLACK)
    p.text((24, 390, 150, 42), "SAVE", WHITE, size=44, bg=BLACK)
    # vertical 選択 tag between the arrows -> "Select" reading top to bottom
    p.fill((68, 181, 53, 76), BLACK)
    p.text_v((68, 186, 53, 64), "Select", (190, 125, 0), size=22, edge=BLACK, align="c")
    # save hints: [icon] Select [O] Save [X] Back
    for x0, x1, t in ((21, 63, "Select"), (82, 143, "Save"), (160, 191, "Back")):
        p.fill((x0, 481, x1 - x0, 14), BLACK)
        p.text_h((x0 + 1, 480, x1 - x0, 16), t, HINT, size=16, edge=BLACK)
    # load hints (continued in save_p1): [icon] Select [O] Lo|ad
    p.fill((445, 71, 44, 19), BLACK)
    p.text_h((446, 72, 44, 17), "Select", HINT, size=16, edge=BLACK)
    p.fill((506, 71, 6, 19), BLACK)
    return p


def save_p1():
    p = Pic("save_p1.prs")
    p.fill((0, 71, 56, 19), BLACK)
    p.text_h((1, 72, 54, 17), "Load", HINT, size=16, edge=BLACK)
    p.fill((71, 71, 38, 19), BLACK)
    p.text_h((72, 72, 36, 17), "Back", HINT, size=16, edge=BLACK)
    for k, en in enumerate(SAVE_PLACES):
        y = 128 + 32 * k
        p.fill((132, y, 216, 32), GREEN)
        p.text((160, y, 160, 32), en, WHITE, size=21)
    return p


# ---- system / memory card messages (mes_00, mes_01, mmes_02-06) -------------------------------------------
MES_PICS = ["mes_00.prs", "mes_01.prs", "mmes_02.prs", "mmes_03.prs", "mmes_04.prs", "mmes_05.prs",
            "mmes_06.prs"]
MES_TABLE = 0x232C60       # address in the program: x, y, w, h, picture; 87 records, -1 ends
MES_USED = 59              # records 59-86 are an older layout that matches nothing in the pictures


def mes_table():
    import struct
    import spritetab
    d = open(spritetab.ELF, "rb").read()
    o = MES_TABLE - spritetab.BASE_VA + spritetab.BASE_OFF
    return [struct.unpack_from("<5i", d, o + 20 * k) for k in range(MES_USED)]


def mes_text():
    """{record: English}, and the extra lines: {(picture, (x, y, w, h)): English}"""
    out, extra = {}, {}
    for line in open(os.path.join(ROOT, "script", "en", "messages.tsv"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        k, _ja, en = line.rstrip("\n").split("\t")
        if k.startswith("+"):
            v = [int(n) for n in k[1:].split(",")]
            extra[(v[0], tuple(v[1:]))] = en
        else:
            out[int(k)] = en
    return out, extra


def wrap_lines(text, maxw, size):
    import textpic
    out = []
    for part in text.split("|"):
        cur = ""
        for w in part.split(" "):
            t = (cur + " " + w).strip()
            if textpic.width(t, size) <= maxw or not cur:
                cur = t
            else:
                out.append(cur)
                cur = w
        out.append(cur)
    return out


def message(p, rect, en, size=19, line_h=22):
    x, y, w, h = rect
    nmax = max(1, (h + 2) // line_h)
    while True:
        lines = wrap_lines(en, w - 12, size)
        if len(lines) <= nmax or size <= 14:
            break
        size -= 1
        line_h = max(18, line_h - 1)
    line_h = min(line_h, h // len(lines))
    for k, t in enumerate(lines):
        p.text_h((x + 6, y + k * line_h + 1, w - 10, line_h), t, WHITE, size=size)


def mes_pic(t):
    def make():
        p = Pic(MES_PICS[t])
        en, extra = mes_text()
        for k, (x, y, w, h, tt) in enumerate(mes_table()):
            if tt != t:
                continue
            p.fill((x, y, w, h), GREEN)
            if k in en:
                message(p, (x, y, w, h), en[k])
        for (tt, r), e in extra.items():
            if tt == t:
                p.fill(r, GREEN)
                message(p, r, e)
        if t == 0:
            mes_buttons(p)
        return p
    return make


def mes_buttons(p):
    """mes_00: the MAGI-style 了承 / 取消 buttons (dim and lit) and the vote tags 審議中 / 可決 / 否決"""
    dim = (150, 105, 0)
    p.fill((36, 16, 120, 62), BLACK)
    p.text((36, 16, 120, 62), "ACCEPT", dim, size=38, bg=BLACK)
    p.fill((198, 16, 128, 62), BLACK)
    p.text((198, 16, 128, 62), "CANCEL", dim, size=38, bg=BLACK)
    lit = (255, 215, 40)
    p.fill((370, 14, 136, 58), BLACK)
    p.text((370, 14, 136, 58), "ACCEPT", lit, size=40, bg=BLACK)
    p.fill((370, 90, 136, 64), BLACK)
    p.text((370, 90, 136, 64), "CANCEL", lit, size=40, bg=BLACK)
    # MAGI vote tags: coloured frame, see-through inside, coloured text with a dark edge
    for cell, col, en in (((0, 136, 90, 32), (253, 246, 102), "PENDING"),
                          ((94, 136, 92, 32), (0, 164, 158), "APPROVED"),
                          ((190, 136, 94, 32), (223, 0, 41), "REJECTED")):
        x, y, w, h = cell
        pts = [(i, j) for i in range(x, x + w) for j in range(y, y + h) if p.px[i, j] == col]
        x0, y0 = min(a for a, b in pts), min(b for a, b in pts)
        x1, y1 = max(a for a, b in pts), max(b for a, b in pts)
        r = (x0 + 3, y0 + 3, x1 - x0 - 5, y1 - y0 - 5)
        p.fill(r, GREEN)
        p.text_h(r, en, col, size=19, edge=BLACK, align="c")


# ---- config (cfg_p0-p3); cell positions from the program's table at file 0x1314fc (u, v, w, h, picture, ...) ----
def frame_box(p, cell, col):
    """bounding box (x, y, w, h) of the pixels of colour col in cell (a framed box: the text inside may share the
    frame colour, the bounding box is still the frame)"""
    x, y, w, h = cell
    pts = [(i, j) for i in range(x, x + w) for j in range(y, y + h) if p.px[i, j] == col]
    x0, y0 = min(a for a, b in pts), min(b for a, b in pts)
    x1, y1 = max(a for a, b in pts), max(b for a, b in pts)
    return (x0, y0, x1 - x0 + 1, y1 - y0 + 1)


def erase_on(p, rect, bg, tol=28):
    """put back bg where the pixel is a darker shade of bg (black text anti-aliased into a coloured box)"""
    x, y, w, h = rect
    sb = sum(bg)
    for j in range(y, y + h):
        for i in range(x, x + w):
            c = p.px[i, j]
            if c == GREEN or c == bg:
                continue
            t = sum(c) / sb
            if t < 1.0 and all(abs(c[k] - t * bg[k]) < tol for k in range(3)):
                p.px[i, j] = bg


CFG_MENU = ["Aspect Ratio", "Video Output", "Screen Position", "Sound", "Exit Settings", None, "Voice",
            "System Voice"]                       # None = B.G.M, already in Latin letters
CFG_OPTS = [  # (x, row, w, English); rows at y 256 + 32 * row (white set) and 384 + 32 * row (orange set)
    (152, 0, 160, "Normal (4:3)"), (328, 0, 160, "Wide (16:9)"),
    (152, 1, 96, "Normal"), (264, 1, 168, "Progressive"),
    (152, 2, 136, "Custom"), (304, 2, 152, "Default"),
    (152, 3, 72, "Mono"), (232, 3, 128, "Stereo (Dolby|Pro Logic II)"), (368, 3, 120, "Dolby Digital|Pro Logic II")]
CFG_HELP = [  # (y, English) lines of cfg_p3, each 32 high, where the Japanese lines are
    (0, "Changes the screen's aspect ratio."),
    (64, "Changes the video output mode."),
    (128, "Adjusts the position of the picture on the screen."),
    (192, "Changes the sound output mode."),
    (256, "Adjusts the BGM volume."),
    (320, "Adjusts the voice volume."),
    (384, "Selects the character who speaks the"),
    (416, "system voice."),
    (448, "Leaves the settings and returns to the previous screen.")]
OPERATORS = {"maya": "Maya Ibuki", "makoto": "Makoto Hyuga"}


def name_tag(p, rect, en, col):
    """operator name in the corner of a card: bg = the card corner colour"""
    x, y, w, h = rect
    bg = p.px[x + 1, y + 1]
    p.fill(rect, bg)
    p.text((x, y, w, h), en, col, size=12, bg=bg, minsize=9)


def cfg_p0():
    p = Pic("cfg_p0.prs")
    # big brush-style header コンフィグ -> CONFIG (the gradient around it is kept)
    p.erase_text((12, 8, 178, 52), to=BLACK)
    p.text((16, 10, 170, 46), "CONFIG", WHITE, size=42, bg=BLACK, align="l")
    # hints: ◆変更 ○決定 (the ×戻る part is in cfg_p1)
    p.fill((464, 68, 36, 22), BLACK)
    p.text_h((464, 70, 42, 20), "Change", (255, 171, 0), size=14, edge=BLACK)
    return p


def cfg_p1():
    p = Pic("cfg_p1.prs")
    # hints continued: 決定 at x 15-44, 戻る at x 72-100
    p.fill((14, 68, 34, 22), BLACK)
    p.text_h((15, 70, 34, 20), "OK", (255, 171, 0), size=15, edge=BLACK)
    p.fill((71, 68, 34, 22), BLACK)
    p.text_h((72, 70, 40, 20), "Back", (255, 171, 0), size=15, edge=BLACK)
    for y0, col in ((256, WHITE), (384, ORANGE)):
        for x, row, w, en in CFG_OPTS:
            fx, fy, fw, fh = frame_box(p, (x, y0 + 32 * row, w, 32), col)
            inner = (fx + 2, fy + 2, fw - 4, fh - 4)
            p.fill(inner, GREEN)
            two = "|" in en
            p.text(inner, en, col, size=13 if two else 17, edge=BLACK, minsize=11, squeeze=0.7)
    # operator cards (128 x 64): Maya (name top-left) at y 0 and 64, Makoto (name top-right) at y 128 and 192
    for k in range(4):
        if k < 2:
            name_tag(p, (385, 64 * k + 1, 62, 16), OPERATORS["maya"], (255, 42, 1))
        else:
            name_tag(p, (449, 64 * k + 1, 62, 16), OPERATORS["makoto"], (255, 42, 1))
    return p


def cfg_p2():
    p = Pic("cfg_p2.prs")
    for col in range(3):
        for k, en in enumerate(CFG_MENU):
            if en is None:
                continue
            x, y = 160 * col, 32 * k
            bg = p.px[x + 30, y + 4]
            fg = (151, 3, 58) if k == 4 else BLACK      # "Exit" is in dark red in the original
            p.fill((x + 4, y + 3, 146, 26), bg)
            p.text((x + 8, y + 2, 140, 28), en, fg, size=19, bg=bg)
    # volume page operator cards: Maya at (32, 360), Makoto at (176, 360), 128 x 64
    for x, who in ((33, "maya"), (240, "makoto")):
        col = max(((p.px[i, j]) for i in range(x, x + 63) for j in range(361, 377)), key=lambda c: c[0] - c[1])
        name_tag(p, (x, 361, 63, 16), OPERATORS[who], col)
    return p


def cfg_p3():
    p = Pic("cfg_p3.prs")
    for y, en in CFG_HELP:
        p.fill((0, y, 512, 32), GREEN)
        p.text_h((4, y + 4, 500, 26), en, WHITE, size=19)
    return p


# ---- Scene Replay (omk_p0-p5) -------------------------------------------------------------------------------
def hints_left(p, y=70):
    """◆変更 ○決定 in the left picture of a config-style frame (cfg_p0, omk_p0)"""
    p.fill((464, y - 2, 36, 22), BLACK)
    p.text_h((464, y, 42, 20), "Change", (255, 171, 0), size=14, edge=BLACK)


def hints_right(p, y=70):
    """決定 / 戻る parts in the right picture (cfg_p1, omk_p1)"""
    p.fill((14, y - 2, 34, 22), BLACK)
    p.text_h((15, y, 34, 20), "OK", (255, 171, 0), size=15, edge=BLACK)
    p.fill((71, y - 2, 34, 22), BLACK)
    p.text_h((72, y, 40, 20), "Back", (255, 171, 0), size=15, edge=BLACK)


def omk_p0():
    p = Pic("omk_p0.prs")
    p.erase_text((12, 8, 180, 50), to=BLACK)
    p.text((16, 10, 175, 46), "SCENE REPLAY", WHITE, size=34, bg=BLACK, align="l")
    hints_left(p, 72)
    return p


def omk_p1():
    p = Pic("omk_p1.prs")
    hints_right(p, 72)
    return p


def scenes():
    out = []
    for line in open(os.path.join(ROOT, "script", "en", "scenes.tsv"), encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        pic, row, num, _ja, en = line.rstrip("\n").split("\t")
        out.append((int(pic), int(row), num, en))
    return out


def omk_list(t):
    def make():
        p = Pic("omk_p%d.prs" % t)
        for pic, row, num, en in scenes():
            if pic != t:
                continue
            p.fill((0, 32 * row, 512, 32), GREEN)
            p.text_h((6, 32 * row + 4, 500, 26), "Scene %s  \u201c%s\u201d" % (num, en) if en != "NO DATA"
                     else "Scene %s  NO DATA" % num, WHITE, size=20)
        return p
    return make


# ---- in-game panels: sys_p01 (選択 panel; the Look/Move/Talk/Think buttons are already bilingual), sys_p02 ----
def sys_p01():
    p = Pic("sys_p01.prs")
    p.fill((185, 210, 86, 140), BLACK)
    p.text((185, 212, 86, 136), "S|E|L|E|C|T", (255, 200, 142), size=22, bg=BLACK)
    return p


def sys_p02():
    p = Pic("sys_p02.prs")
    p.fill((445, 158, 64, 32), GREEN)
    p.text_h((445, 159, 64, 15), "Skip", WHITE, size=13, edge=BLACK, align="l")
    p.text_h((445, 173, 64, 15), "Scene", WHITE, size=13, edge=BLACK, align="l")
    p.fill((17, 233, 287, 46), BLACK)
    p.text((17, 233, 287, 46), "Skipping Scene", (252, 180, 4), size=30, bg=BLACK)
    return p


# ---- full-screen cards: 740 x 400 on black, split into NAMEa.bmp (x 0-511) and NAMEb.bmp (x 512-739) ----------
# Their see-through colour is (0,254,0), not (0,255,0). Same look as the PS1 project's title card (tools/cards.py
# there): Times New Roman Bold capitals, squeezed.
SERIF = r"C:\Windows\Fonts\times.ttf"
SERIF_B = r"C:\Windows\Fonts\timesbd.ttf"
CARD_W, CARD_H = 740, 400


def card_text(img, xy, s, font, size, sx=1.0, anchor="ma"):
    from PIL import Image, ImageDraw, ImageFont
    k = 4
    f = ImageFont.truetype(font, size * k)
    w = int(f.getlength(s)) + 8 * k
    asc, desc = f.getmetrics()
    tmp = Image.new("L", (w, asc + desc), 0)
    ImageDraw.Draw(tmp).text((0, 0), s, font=f, fill=255)
    tmp = tmp.crop(tmp.getbbox())
    tmp = tmp.resize((max(1, int(tmp.width * sx / k)), max(1, tmp.height // k)), Image.LANCZOS)
    x, y = xy
    if anchor == "ma":
        x -= tmp.width // 2
    elif anchor == "ra":
        x -= tmp.width
    img.paste(255, (x, y), tmp)
    return tmp.width, tmp.height


def card(name, draw):
    """-> {NAMEa.bmp: Pic, NAMEb.bmp: Pic}: a grey card drawn by draw(L image) put into both halves"""
    from PIL import Image
    big = Image.new("L", (CARD_W, CARD_H), 0)
    draw(big)
    big = big.point(lambda v: (v + 8) // 17 * 17)          # 16 grey levels: the 8-bit palette stays exact
    rgb = big.convert("RGB")
    out = {}
    for half, x0 in (("a", 0), ("b", 512)):
        p = Pic(name + half + ".bmp")
        w = min(512, CARD_W - x0)
        p.im.paste(rgb.crop((x0, 0, x0 + w, CARD_H)), (0, 0))
        p.px = p.im.load()
        out[name + half + ".bmp"] = p
    return out


def draw_title(img):
    card_text(img, (CARD_W // 2, 70), "NEON GENESIS EVANGELION", SERIF_B, 40, sx=0.9)
    card_text(img, (CARD_W // 2, 140), "GIRLFRIEND", SERIF_B, 110, sx=0.78)
    card_text(img, (CARD_W // 2, 262), "OF STEEL", SERIF_B, 110, sx=0.78)


def draw_tuduku(img):
    card_text(img, (690, 318), "To be continued", SERIF, 40, anchor="ra")


def draw_kyukei(img):
    card_text(img, (CARD_W // 2, 150), "INTERMISSION", SERIF_B, 96, sx=0.8)


CARDS = {"p_title": draw_title, "p_tuduku": draw_tuduku, "p_kyukei": draw_kyukei}


# ---- table -------------------------------------------------------------------------------------------------
SPECS = {"move_p0.prs": move_p0, "move_p1.prs": move_p1}
SPECS.update({"move_map%d.prs" % n: move_map(n) for n in range(7)})
SPECS.update({MES_PICS[t]: mes_pic(t) for t in range(7)})
SPECS.update({"sys_p01.prs": sys_p01, "sys_p02.prs": sys_p02, "omk_p0.prs": omk_p0, "omk_p1.prs": omk_p1})
SPECS.update({"omk_p%d.prs" % t: omk_list(t) for t in (3, 4, 5)})
SPECS.update({"cfg_p0.prs": cfg_p0, "cfg_p1.prs": cfg_p1, "cfg_p2.prs": cfg_p2, "cfg_p3.prs": cfg_p3})
SPECS.update({"m_menu0.prs": m_menu0, "m_menu1.prs": m_menu1, "s_menu.prs": s_menu, "save_p0.prs": save_p0,
              "save_p1.prs": save_p1})

for _n, _d in CARDS.items():
    for _h in "ab":
        SPECS[_n + _h + ".bmp"] = (lambda n=_n, d=_d, h=_h: card(n, d)[n + h + ".bmp"])


def pack_card(name, draw):
    """the card the game really shows: the pack NAME.bmp (left + right half); its size is the non-green area"""
    from PIL import Image
    from uipic import Pack
    pk = Pack(name + ".bmp")
    left, right = pk.parts
    g = left.px[511, 511]                                   # the see-through green of this picture
    def extent(p):
        xs = [x for x in range(p.w) if p.px[x, 0] != g]
        ys = [y for y in range(p.h) if p.px[0, y] != g]
        return max(xs) + 1, max(ys) + 1
    wl, h = extent(left)
    wr, _ = extent(right)
    big = Image.new("L", (CARD_W, CARD_H), 0)
    draw(big)
    big = big.resize((wl + wr, h), Image.LANCZOS).point(lambda v: (v + 8) // 17 * 17).convert("RGB")
    for p, x0, w in ((left, 0, wl), (right, wl, wr)):
        p.im.paste(big.crop((x0, 0, x0 + w, h)), (0, 0))
        p.px = p.im.load()
    return pk


for _n, _d in list(CARDS.items()) + [("p_title_", draw_title)]:
    SPECS[_n + ".bmp"] = (lambda n=_n, d=_d: pack_card(n, d))


_credits = {}


def credit_pic(name):
    """staff-credit pictures, drawn by tools/credits.py (all at once, then cached)"""
    if not _credits:
        import credits
        _credits.update(credits.build())
    return _credits[name]


import creditblocks as _cb  # noqa: E402
for _g in _cb.GROUPS.values():
    for _n in _g:
        SPECS["p_staf%s.bmp" % _n] = (lambda n="p_staf%s.bmp" % _n: credit_pic(n))

import bgsigns as _bgsigns  # noqa: E402  (signs in background pictures, as the PS1 project)
SPECS.update(_bgsigns.specs())
import piccards as _piccards  # noqa: E402  (text cards that are background pictures: c106, c143t)
SPECS.update(_piccards.specs())


def build(names=None):
    out = {}
    for name, fn in SPECS.items():
        if names and name not in names:
            continue
        p = fn()
        out[p.index] = p.packed_bytes()
    return out


if __name__ == "__main__":
    d = os.path.join(ROOT, "work", "uiprev")
    os.makedirs(d, exist_ok=True)
    for name, fn in SPECS.items():
        if len(sys.argv) > 1 and name not in sys.argv[1:]:
            continue
        p = fn()
        p.save_png(os.path.join(d, name.split(".")[0] + ".png"))
        print(name)
