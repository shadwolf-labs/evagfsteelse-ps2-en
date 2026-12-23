# Technical notes - Koutetsu no Girlfriend Tokubetsu-hen (PS2, SLPM-66336)

First survey 2026-12-20 (from the Claude app, scripts in tools/survey/).

## Disc
- DVD, 917,984 sectors (1,880,031,232 bytes). SYSTEM.CNF BOOT2 = cdrom0:\SLPM_663.36;1, VER 1.00, NTSC.
  Redump CRC NOT checked yet.
- Files: SLPM_663.36 (1,359,792), SYS\ (IRX modules incl. CRI_ADXI, HDD/PFS for HDD install), AHX.ACX + AHX.ALS,
  **BIND.AFS** (885,393,408 bytes at LBA 1841) + **BIND.ALS** (92,888, names), **BINDADX.AFS** (643,504,128 at
  LBA 434208) + BINDADX.ALS (5,400), MUSIC\BGM01-10_.ADX, OP720/OP720P/OP640/OP640P/OP720A1/OP640A1.SFD
  (opening movie in 6 variants: 640/720 wide, P = progressive?, A1 = ?; check for speech vs song).

## BIND.AFS (CRI AFS) + BIND.ALS
- AFS: "AFS\0", u32 count = 6,871, then (u32 offset, u32 size) records. BIND.ALS = the entry names, one per
  line, same order (6,872 lines incl. a blank).
- Names: 3,721 .prs, 3,008 .bmp, 121 .txt, 11 .bgm, 3 .adx, 3 .bin, 1 .ico, thumbs.db, copy.bat, .bak - the
  developers' folder was packed as is.
- Many entries are LZSS-compressed: u32 unpacked size, then classic Okumura LZSS (flag byte LSB-first, 1 =
  literal, 0 = 2-byte reference: position = b0 | (b1 & 0xF0) << 4, length = (b1 & 0x0F) + 3, 4 KB window
  starting at 0xFEE). tkscan.py decodes them: 4,256 decode to BMP pictures; 1,626 are raw/other (.prs = a
  different format, guess: sprite/animation data); 10 decode to text.
- **Scripts are plain Shift-JIS text** (85 entries stored uncompressed), CR LF, commands start with %, comments
  with ;, location headers with ○, dialogue as `Speaker「$voiceid text」` e.g.
  `シンジ「$ja0100 ジャガイモが一袋１５０円、人参が２本百円、タマネギ１個８０円」`. Script names (AFS index):
  ai00/ai10 (1922-1923), ava011 ... ava043 (1975-2011, the story scenes - ava011.bak at 1974),
  c*.txt (2019-2051, incl. cending, cgfront, cstaff 2063), game01-19c (3049-3061), ja001/ja001b/ja002/ja002b/
  ja003/ja003b (3072-3077, the NEW scenario, "特別編・追加シナリオ", dated 2005/11/15), kako0-3, penpen, staff,
  tu, where. Developer files to ignore: avanitest*, test*, debugmemo, dirmanu, diskoder, list*, w*.txt, wdir,
  width_2, zzz, readme, jis20/24/40 (character lists), k20.bin/k24.bin/kanji24k.bin (font bitmaps 20/24 px).
- Dialogue size (Japanese characters outside commands/comments): ava* 40,900; game* 25,600; ja* 19,900 (new);
  kako/penpen/where/tu 2,000; c* 1,500; credits 140 -> about **90,000 characters**, most shared with the PS1
  game. New-only text is roughly the ja* files (~20,000) plus changed lines.
- Fonts k20.bin / k24.bin / kanji24k.bin are in the archive: probably the text font (check what the printer uses
  and whether it has half-width letters).

## Voices
- BINDADX.AFS: 487 ADX entries (643 MB): long per-scene voice/audio tracks; script lines carry voice ids
  ($ja0100). Voiced lines have text on screen -> subtitles only for speech without text (check the OP and any
  scene played without a text box).

## Related English work (reference only, never copy without permission)
- The PSP port "Girlfriend of Steel Portable" (ULJM-05456) has a full fan translation (Mugi, xyz, v1.01, 2023).
  We translate ourselves; the PS1 project is our master.

## Checked 2026-12-21 (Claude Code)
- **Redump-verified**: size 1,880,031,232, CRC32 17539ABB, MD5 2d6864c967b7e097e195abd88539501d, SHA-1
  bda542979a7dea98f4aa288336016160ea0f94bd (libretro mirror of the Redump DAT).
- **AFS** (tools/afs.py, reads straight from the image): header, table, then (offset, size) of a name directory
  (48-byte records: 32-byte name + 16 bytes kept as is) after the last entry; entries 2048-aligned, first at 0xD800.
  `afs.py check bind|adx` = rebuilt byte-identical (both archives). BIND.ALS = the same names, one per line.
  BIND.AFS sits right before BIND.ALS / BINDADX.AFS (no gap): our English archive is SMALLER (better LZSS packing),
  so it is rewritten in place (tools/ps2/isopatch.py) and nothing else moves.
- **LZSS** (tools/lz.py): u32 size + Okumura LZSS. Used by the .prs AND .bmp entries (".prs" is NOT Sega PRS).
  is_packed() = header size decodes exactly. All 121 .txt are stored plain.
- **THE STORY TEXT IS PICTURES (as on the PS1).** The .txt scripts hold the dialogue, but the game shows a
  picture per voiced line: `$a21002` -> a21002.prs = 512x256 8-bit BMP (game layout: bottom-up, biClrUsed = palette
  size, 2 extra zero bytes at the end - tools/bmp8.py), green 0,255,0 = see-through, white anti-aliased text on a
  black box in rows 0-19. Editing a .txt changes nothing on screen (tested). 3,418 such pictures; all 3,329 voice
  ids of the scripts have one; 89 more are cut/commented lines.
  - Screen: the picture is drawn at PS2 x 64 (centred), text row 0 at screen line ~381; rows 20-39 (a 2nd text line)
    are shown too (tested: ends ~421 of 448, inside the TV-safe area); rows 24-64 visible, lower rows off screen.
  - 86 pictures continue a too-wide line in rows 72-91 from x 0 ("overflow"): the game draws main strip + the
    ORIGINAL overflow width to its right and centres both; the width is not taken from our picture (tested
    a21004: 150 px drawn, 28 px shown). Our text is centred at (512 + W)/2 and the overflow strip left empty.
  - The pictures don't always match the script text (later edits): 26 pictures have no script line, 57 have an
    empty one, some differ in punctuation or length. The picture wins; Japanese typed in by eye in
    script/ja/pics_read.tsv. tools/pictable.py -> script/ja/pics.tsv (pic, afs index, overflow, source, speaker, ja).
- Other pictures: sinji1a.prs etc. 160x168 24-bit faces; sys_p01.prs = Look/Move/Talk/Think buttons (Japanese +
  small English), 選択 tag; m_menu0.prs = title screen 512x512 24-bit.
- Title-screen menu: 最初から (New Game) / 続きから (Continue) / コンフィグ (Config) - pictures, a rotating list.
- First boot (no system data on the memory card): a SYSTEM MESSAGE box drawn with a font (program text) and a
  了承 / 取消 (Accept / Cancel) picture pair, cursor starts on Cancel.
- Opening: animated part with no speech for ~60 s (as on the PS1), then the subtitled scene, then the full-screen
  title card picture 鋼鉄のガールフレンド / 新世紀エヴァンゲリオン (to redraw in English, as the PS1 did).

## Test runs
- Private PCSX2 2.x copy in captures/pcsx2 (from Oh My Goddess PS2, PAL BIOS SCPH-70004 - plays NTSC-J fine), PINE
  28141, hidden desktop eva_gosse_capture. tools/run.py IMAGE OUT steps... (wait/shot/press/tap/every/save/load).
- Save states (slot 1 = title screen "PRESS START", from the original disc). From slot 1: Start, Circle (New Game),
  Circle -> opening. On first boot: Circle, Left, Circle accepts "start without system data".

## Labels, scene jumps, program (2026-12-21, evening)
- Program SLPM_663.36: one load segment, file offset 0x80 = address 0x100000; $gp 0x253D70. Ghidra project
  out/ghidra/gosse (tools/re/ghidra_*.bat), text export out/ghidra/export (decomp.c, strings.tsv, functions.tsv).
- Move-list / choice labels are NOT text: the program has a table (file 0x130830-0x1311b0, address 0x2307b0) of
  32-byte records: pointer to the Shift-JIS label, count 1, 0, 0, x, y, w, h. A choice (%select.set=...,LABEL) or
  move entry looks its label up by exact Japanese text (FUN_001b6c30) and draws that rectangle of a label picture:
  records up to 0x130ed0 (アスカに相談) -> txt_move.bmp (move mode, FUN_001b5990), from 0x130ef0 (加持リョウジさ～ん)
  -> txt_sel.bmp (choices, FUN_001b5a10). The list box is as wide as the widest label (rounded up to 32, 160-480).
  tools/spritetab.py lists the table; tools/labels.py redraws both pictures in English (script/en/labels.tsv).
  Verified on screen: ava023 choice shows "Ryoji Kaji~! / Shigeru Aoba~! / Shinji Ikari~!".
- The move SCREEN (map, 現在地/目的地 boxes) uses other pictures: move_p0/move_p1 + move_map0-6 (to do).
- Scripts ARE loaded by name ("%s%s" + ".txt"); only their text is unused (text = pictures).
  Scene jump (test only): at the title, write "NAME.txt\0" over "Ava011.txt" at address 0x246f08 (16 bytes room),
  then New Game starts scene NAME: tools/run.py step scene:NAME (e.g. scene:ja001). Tested with ava023.
  Scene list in the program at 0x249ec8 (Ava011, Ava021, ava021b, Ava022, ava022b, ja001, Ava023 ... ja003).
- Scene Replay menu item appears when byte 0x32281a = 1 (set after the ending, saved in system data); poking it
  at the title shows the item, but entering it crashed the emulator (null writes): don't use it for jumps.
- Save states: slot 1 title, slot 3 first walk (shoe lockers, game01), slot 4 ava023 just before the choice.
  NB: label/other pictures are read into memory at New Game, so states made before a rebuild keep the OLD ones.

## UI pictures (2026-12-21, late)
- UI pictures (m_menu*, s_menu, save_p*, move_p*, cfg_p*, mes_*, mmes_*) are read at POWER-ON / New Game and stay
  in RAM: after a rebuild, boot fresh (no state) and make new states. Boot with no memory card: message -> Circle
  -> ACCEPT/CANCEL (cursor on CANCEL) -> Left, Circle -> title (~30 s).
- System/memory-card messages: table at address 0x232c60, 20-byte records (x, y, w, h, picture 0=mes_00 1=mes_01
  2..6=mmes_02..06), 87 records; only 0-58 match the pictures (59-86 an older layout). English in
  script/en/messages.tsv (lines with "+" = text in the pictures that no record points at).
- Config cells: table from file 0x1314fc, 32-byte records (u, v, w, h, picture 1=cfg_p1 2=cfg_p2, flag, dx, dy);
  cfg_p3 help lines in 512x64 rows (records at 0x131e5c). The ◆変更 ○決定 ×戻る hints straddle picture 0 and 1
  (cfg_p0/cfg_p1 and omk_p0/omk_p1, same places).
- Scene Replay list: omk_p3/p4/p5, one 32-px line per scene (records 0x1355ec, 416 wide).
- Full-screen cards (%s=TITLE in ava011 etc.) use PACKS: p_title.bmp = u32 count, at 0x10 entries (offset,
  size, size rounded to 4, 0), parts from 0x800, each an LZ-packed BMP half (left 512 + right). Title/kyukei
  cards are 720x360, p_title_/tuduku 740x400. See of uipic.Pack. Their green is (0,254,0).
- Save state 5: ava011 a few seconds before the title card.

## Credits, voices, screens (2026-12-21, night)
- Staff credits: ava041 `%sprite.loadPAINT=STAFxxx` -> p_staf*.bmp, drawn at screen x 104 in stacked strips
  (groups cast1-3, art, ps21-26, prod1-4, pro2, cg1-2, sond1-2, prip, anno, take, hasi, copy; sizes 512x512
  except art/pro2 512x256 and anno/take/hasi/copy 512x128; 8-bit; the see-through colour is the most common
  colour, (0,255,0)). Picture x 490 = screen 594. tools/creditblocks.py finds the text blocks (blocks.tsv +
  contact sheets in work/credits), tools/credits.py draws the English from script/en/credits.tsv. Letter pixels
  must not be half-blended with the green (the game shows them green): the black edge covers every letter pixel.
- Save states (current build): 1 title (fresh boot, remade after the credits build), 3 shoe lockers with the
  Look/Talk/Move bar, 5 ava011 before the title card, 6 ava041 credits roll. State 4 (ava023 choice) is from an
  old build. A state made with an older build can show old pictures or a black load screen: boot fresh.
- Sub menu opens with Start (not Triangle) in the walk mode.
- System voices: BINDADX.AFS sv_m_00-28 (Maya) / sv_h_00-28 (Hyuga), played by FUN_001b1f90(id) as
  "SV_M_%d%d" / "SV_H_%d%d" (cRam00322819 picks the operator). Used ids: 2 4 9 13 14 16 18 19 22 24 25 26 27.
  Title calls STC_Mana/Aska/Shinji/Rei.adx (FUN_001b9980). Transcripts: work/sysvoice/anime.
- Opening movie OP640.SFD: 45 s, MPEG-1 720x480 + ADX stereo, no speech. Six variants (640/720, P, A1).
- 休憩 / つづく cards (p_kyukei, p_tuduku) are used by no scene file except game13.txt (developer test): probably
  never shown. sys_p02 "R1 Scene Skip" / "Scene Skipping" probably appears only for scenes already read (not
  reachable in a fresh test game).

## Background signs and picture cards (2026-12-22)
- Visible area: a 720x360 background shows only picture columns 40-679 on screen (full height), measured in
  PCSX2 (jibyoin, ava032). Fit any English into that part (bgsigns.py option "vis").
- 845 packs have loose halves p_NAMEa/b too (list: work/signs/packs.txt); contact sheets of all of them:
  work/signs/sheets (tools: scratch script, rebuild with uipic.Pack). Text found and handled: DECISIONS 11.
- p_c143t is p_c143 plus the caption, so the caption is redrawn on the clean c143 (no repaint needed).
- Scene positions for checks: c106 near the start of ava026, c143t near the start of ava028 (scene jump, wait
  ~50 s), ce011bg about 70 lines into ja002 (every:1:420:Circle reaches it at ~250 s).


## Script clock and voice start (2026-12-22, tools/timerfix.py)
- Timed events: %sound.play=TRACK asks for the voice (CRI ADXT, channel 0: handle at *(*(0x2560e0)+8); status
  byte at handle+1: 0 stop, 1 reading header, 2 preparing, 3 playing, 4 decode end, 5 play end, 6 error).
  %timer.start[=N] sets the clock 0x321468 = N*[0x321500]/10 ([0x321500] = 0x62c = 1580 units per 0.1 s; the
  clock counts RCNT0 ticks, 15,800 per second). %timer.wait=N waits until clock >= N*[0x321500]/10 (target in
  0x321460). The runner (FUN_001a27b0, once per frame) adds the frame's tick count 0x321458 to the clock at
  0x1a27f4-0x1a280c - the only place that moves it. A %timer.start inside an event restarts the clock there.
- Script commands: name table at 0x1fed00 (12 bytes: 0, name pointer, number): timer.start 0x16, timer.wait
  0x17, sound.play 0x1d. Scripts are compiled at load (FUN at 106953 in decomp.c) and run by the switch in
  FUN_001a27b0 (decomp.c ~109814). sound.play -> FUN_001b1e90 -> FUN_00131cd0 -> ADXT_StartAfs (0x151710).
- The fault: the voice reaches "playing" 0.2-1.5 s after %sound.play when music (%midi.play) or pictures load at
  the same time (PCSX2 probe: status 1 for ~0.4 s, plus the first frame after a load can add ~0.85 s at once).
  The clock ran meanwhile -> lines early (classroom 0.77 s, rooftop ~1.4 s).
- Fix: hook 0x1a27f4 = jal 0x148028 (in ADXT_GetHdrInfo, never called): no clock step while the voice status is
  1 or 2 (at most 180 frames in a row), 0.2 s head start when it starts. Lines then show at their marks
  (+0..0.1 s), a line after a background change / first face 0.4-1 s later (picture load).
- Save states keep the program in RAM: after a program change boot fresh (no state) and make new states.
- Tools: tools/clockprobe.py (logs clock / wait / voice status through PINE while a scene plays), tools/lag.py
  (where a voice track starts in a capture), tools/capsync.py (when subtitles appear), tools/ps2/mipsdis.py now
  reads file offsets from the ELF header. PCSX2 video capture: sound and picture stay in step over 4 minutes.
