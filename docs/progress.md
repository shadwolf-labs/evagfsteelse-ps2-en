# Progress

## 2026-12-20 - survey (done from the Claude app, before Claude Code started)
- Finished: disc layout read, main containers identified, script/text located and sized where possible, effort
  estimated. Everything found is in NOTES.md; the survey scripts are in tools/survey/.

## 2026-12-21 - set-up, story text in English (unattended run)
- Finished:
  - Redump check (matches). PS2 tools copied from Oh My Goddess PS2 (tools/ps2, tools/capture); private PCSX2 copy.
  - BIND.AFS / BINDADX.AFS unpack + byte-identical rebuild (tools/afs.py); LZSS decoder/encoder (tools/lz.py).
  - Script dump (tools/dump_script.py -> script/ja/lines.tsv: 4,465 dialogue lines, choices, move labels).
  - Found that the story text is pictures (NOTES.md). tools/pictable.py lists all 3,418 subtitle pictures.
  - Matched against the PS1 translation (tools/ps1match.py; context-aware for short lines like はい): 2,862
    pictures identical to a PS1 line (its English reused), 65 near/partial, 491 new (476 of them the new
    scenarios ja001-003).
  - New scenarios translated by three helpers from docs/translation_brief.md (script/en/new/ja.tsv, jb.tsv,
    jc.tsv); 68 old-story lines checked against their pictures by me (script/en/new/old.tsv); overrides in
    script/en/new/zz_fixes.tsv. script/en/pics.tsv = English of every picture (tools/entable.py); 0 fit problems.
  - English renderer (tools/textpic.py, Cabin Condensed Bold 17 px, up to 2 lines) and build (tools/build.py ->
    test_j.iso). Opening scene checked in PCSX2: all English (captures/en1).
- Learned: editing the .txt scripts does nothing on screen; pictures don't always match the script text; PS1 "same"
  lines can differ in ?/! - the picture decides.
- Didn't work: treating .prs as Sega PRS (it is the same LZSS as everything else).
- Next: title card, title-screen menu + credit line, system messages (program text + font), Accept/Cancel and
  other UI pictures, move/choice lists, config screen, staff credits, opening movie check (speech?), scene
  jumps for reviews.

## 2026-12-21 (evening/night) - menus, screens, messages, cards (unattended)
- Finished (all checked on screen in PCSX2 unless said):
  - Choice and move labels (txt_sel/txt_move), move screen (move_p0/p1), map name tags (move_map0-6).
  - Title screen: "Translation by shadwolf-labs" + menu buttons New Game / Continue / Config / Scene Replay.
  - All system and memory-card messages (59), MAGI ACCEPT/CANCEL box with PENDING/APPROVED/REJECTED.
  - Config screen (all items, options, help line, CONFIG header, hints).
  - Title card "NEON GENESIS EVANGELION / GIRLFRIEND OF STEEL" (seen in game, captures/ng4).
  - Not yet seen on screen: sub menu / save / load (s_menu, save_p0/p1), "To be continued", "INTERMISSION",
    scene-skip labels (sys_p02), 選択 panel (SELECT), Scene Replay screens (omk_p*) - previews look right.
- Learned: full-screen cards are packs of two LZ BMP halves (NOTES.md); the loose p_*a/p_*b halves are not
  what the game shows.
- Next: staff credits (p_staf*), check the remaining screens on screen, opening movie speech check.
- For the user to confirm (DECISIONS 2, 7): "Tokyo-3 Junior High" for 第壱中学校, "Block N" for 丁目,
  "The Tamezene" for ためゼネ号.

## 2026-12-21 (late night) - staff credits, screen checks, voices (unattended)
- Finished:
  - Staff credits in English (all 24 strips), seen rolling in PCSX2 (captures/end2); fixed green fringes on the
    letters (letter pixels blended with the see-through green showed green on screen).
  - Seen on screen in English: sub menu (Start in walk mode), save screen with memory-card messages, load screen
    ("No game data for this game was found."), SELECT choice panel (ava023).
  - Opening movie: no speech (two Whisper models) - nothing to subtitle.
  - Menu voices and title calls transcribed (work/sysvoice); not subtitled (DECISIONS 9).
  - Consistency pass: names and glossary terms checked over all English (script/en/pics.tsv) - consistent.
  - Review prep: tools/review.py (play with sound + controller, jump to a scene), docs/REVIEW_PLAN.md (what to
    view, in order); jumps to ja001 / ja002 / ja003 checked (English on screen).
  - script/GoSSE_script.xlsx (tools/script_xlsx.py): every subtitle with scene, speaker, Japanese, English,
    origin, plus labels, messages, scene titles, credits.
- Learned: a save state made with an older build can give a black load screen - boot fresh after a UI rebuild.
- Not reachable in a test run: "R1 Scene Skip" label (needs already-read scenes), Scene Replay screens (need
  cleared-game data), 休憩/つづく cards (probably unused). Their previews look right.
- Next: the user's review (docs/REVIEW_PLAN.md), then fixes, real-PS2 check, release when the user says so.
- For the user to confirm: DECISIONS 9 (menu voices / title calls without subtitles), plus the earlier
  "Tokyo-3 Junior High", "Block N", "The Tamezene"; credits romanisations marked "(?)" in script/en/credits.tsv.

## 2026-12-22 - confirmations, QA playthroughs, release tools, signs (unattended)
- User confirmed (2026-12-22): DECISIONS 9, the credits "(?)" readings as they are, "Tokyo-3 Junior High",
  "Block N", "The Tamezene".
- Finished:
  - QA playthroughs of ja001, ja002, ja003 on screen: all English, nothing clipped; ja001 flows into ava023.
  - Release tools: tools/release.py + vcdiff.py (xdelta patch). Test patch applied to the Redump image gave the
    test disc back exactly (checked, then deleted). README.md draft, .gitignore.
  - Background signs (DECISIONS 11): Dr. Akagi's Lab / OUT, Pilot Standby Room, Baths, Home Ec, JSSDF Hospital,
    Mess Hall (new PS2 art). Text cards: "And then, / Sunday morning" (c106), "New Weapon: Vertical Angel
    Catcher" (c143t, new in the PS2). All four checked on screen in PCSX2.
  - Surveyed all 835 background pictures for lettering (work/signs/sheets).
- Learned: the screen shows only columns 40-679 of a background - the first hospital sign was cut off at the
  right edge until fitted into that part.
- Next: the user's review (docs/REVIEW_PLAN.md), fixes, real-PS2 test, release when the user says so.
- For the user to decide (optional): Mana's handwritten note (c054, ava022b: "To Shin-chan / I went home
  first / Sorry ♥ / Mana") is left in Japanese like in the PS1 translation; Shinji's next line says she went
  home. It could be redrawn in English handwriting if wanted. Recommendation: translate it in both projects'
  style only if you'd like - it's a nice touch, not needed for the story.

