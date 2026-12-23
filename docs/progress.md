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

## 2026-12-22 (evening) - release prepared; subtitle timing report from the user
- Release prepared, not published: patch v1.0 in release/ (74.85 MB, applies to the Redump image -> CRC32
  0BB83672 / MD5 2819ecfcd25d25d4c8138f9efe186849), README v1.0, local git repo with one commit (not pushed).
  Waiting: README screenshots, then push to github.com/shadwolf-labs/evagfsteelse-ps2-en + release + cleanup.
- User: in the walk (player-controlled) parts the subtitles are "not always timed with the line delivery".
  Checked:
  - Timed events play one voice track (BINDADX) and switch pictures at %timer.wait marks (1/100 s, counted from
    %timer.start or %timer.start=N). Our patch changes only pictures, never these marks.
  - tools/voicetiming.py + voicealign.py: Whisper large-v3 word times on all 313 tracks vs the marks: in
    game01-game19c the subtitle is scripted ~0.1-0.2 s after the voice starts; a few lines 1-2 s off (mostly in
    the long ja003 sc008 / ja001 sa005-sa010 talks, not walk parts).
  - tools/subsync.py on PCSX2 video captures (run.py key:V): game01's first event in sync on screen (voice 8.62 s,
    subtitle ~8.7 s; 2nd line voice 12.34 s, subtitle ~12.0 s), also when Circle is pressed during a line.
  - Not reproduced at first (game01 is in sync). The user then pinned it down: the classroom (ava021b).


## 2026-12-22 (night) - subtitle timing fixed (DECISIONS 12)
- Finished: found the cause in the program (the line clock starts before the voice really plays; worst when
  music or pictures load at the same moment: classroom 0.77 s early, rooftop ~1.4 s early). tools/timerfix.py
  patches the program (clock waits for the voice, 0.2 s head start) and switches off seven hand "time
  corrections" in the scripts that only made sense with the old fault. In build.py. test_j.iso rebuilt.
- Proof (PCSX2 captures, captures/rec10 + rec11, compared with rec4 / rec1 from before): ordinary lines show
  within ~0.1 s of the planned times, e.g. rooftop 山よ spoken 14.99 s, shown 14.97 s (before 12.92 s).
- Learned: a save state brings the OLD program back (code is in RAM) - boot fresh after a program change
  (state 7 = title, made with this build). My first try did nothing because of a wrong address (0x2660e0 for
  0x2560e0) - found with tools/clockprobe.py.
- Didn't change: a line right after a background change or a face's first appearance is still 0.4-1 s late
  (the game loads the picture first, as in the original). Could be pulled earlier per line in the scripts; not
  done (it would also move the picture change earlier).
- Next: the user re-checks the classroom; then rebuild the release patch (release.py v1.0), screenshots, push.
- Checked for the user (read only, nothing changed there): does Girlfriend of Steel 2nd (PS2) have the same
  fault? Its program is different: each line plays its own short voice clip (voice.play), the text appears at
  once, and timer.wait N counts frames from where it is reached (command_timer_wait, ~N/96 s), not a clock
  from the voice. Measured on its original disc in our private PCSX2 (captures/gos2): voices start 0.18-0.34 s
  after being asked for, steady, also right after a music start (t1106 v01711); split lines' second pieces
  show 0-0.5 s before their words (as the developers set the waits). -> not affected in practice; no fix needed.
  The PS1 original streams sound and pictures together (AVA*.BND), so the fault can't happen there the same way
  (not measured).
- User checked the fixed timing in play: "looks great" -> release v1.0. README screenshots taken from this build
  (screenshots/: title, menu, classroom, roof, exploring), README notes the timing fix. tools/review.py no
  longer has the O (speed limit) and V (video) hotkeys during play - the user hit fast forward by accident.
- Release patch rebuilt with the timing fix: release/...English.v1.0.xdelta (74.85 MB); applied to the Redump image
  it gives the translated disc: 1,880,031,232 bytes, CRC32 BD309DA2, MD5 b6ab59722c15a92371a8dffa389e6f55
  (checked by release.py). Replaces the earlier v1.0 build (CRC32 0BB83672), which was never published.
- RELEASED 2026-12-22: github.com/shadwolf-labs/evagfsteelse-ps2-en, release v1.0 (xdelta + README.txt; the
  downloaded patch is byte-identical to release/). Cleaned up as the user asked: work/, out/, all test captures,
  old save states (they held the old program) and __pycache__ deleted. Kept: test_j.iso (patched game), the
  original image, release/, script/, screenshots/, docs, tools, the private PCSX2 copy with state 7 (title,
  this build). To rebuild later: tools/disc_extract etc. recreate work/ from the original image (NOTES.md).
