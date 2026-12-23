# Decisions

User decisions of 2026-12-20 are in docs/PLAN.md ("Decisions made by the user"). Decisions taken
while working unattended go here, each with how to reverse it.

1. **Menus and screens redrawn as pictures** (2026-12-21). Every Japanese word on the UI pictures is repainted
   (tools/uipic.py + tools/uispec.py, wording in script/en/*.tsv), in the font of the subtitles (Cabin Condensed
   Bold), in the colours of the original. Move and choice labels are left-aligned like the Japanese.
   Reverse: build with --no-ui.
2. **Place names** on the maps and in the lists: 第壱中学校 "Tokyo-3 Junior High", 戦略自衛隊病院 / 戦自病院
   "JSSDF Hospital", 新歌舞伎町 "Shin-Kabukicho", ネルフ本部 "NERV HQ", N丁目 "Block N", リツコの研究室
   "Ritsuko's Lab". Reverse: edit tools/uispec.py (MAP_TAGS, CHOME) / script/en/scenes.tsv.
3. **"Translation by shadwolf-labs"** in small grey letters in the white area above the NEON GENESIS logo
   (m_menu0); the logo art itself is untouched. Reverse: remove CREDIT from m_menu0 in tools/uispec.py.
4. **Look / Talk / Move / Think buttons left as they are**: they already carry the English word under the kanji.
   Reverse: add a sys_p01 button spec.
5. **Full-screen cards** like the PS1 project: title card "NEON GENESIS EVANGELION / GIRLFRIEND / OF STEEL"
   (Times New Roman Bold, as the PS1), つづく "To be continued", 休憩 -> one large "INTERMISSION" (the small
   English word under the kanji is dropped so it isn't said twice). The game shows the packs p_title.bmp,
   p_title_.bmp, p_kyukei.bmp, p_tuduku.bmp (two halves each); the loose a/b halves are changed too.
   Reverse: remove CARDS / pack_card from tools/uispec.py.
6. **Config wording**: 画面対比 "Aspect Ratio", ビデオ出力 "Video Output", 画面位置調整 "Screen Position",
   サウンド "Sound", 設定の終了 "Exit Settings", ボイス "Voice", システムボイス "System Voice"; options
   ノーマル "Normal", プログレッシブ "Progressive", ユーザー設定 "Custom", 初期状態に戻す "Default", モノラル
   "Mono", the two Dolby options literally. MAGI dialog 了承 / 取消 "ACCEPT" / "CANCEL", 審議中 / 可決 / 否決
   "PENDING" / "APPROVED" / "REJECTED". Memory-card messages follow Sony's usual English wording ("memory card
   (PS2)", "MEMORY CARD slot 1"). Reverse: script/en/messages.tsv and tools/uispec.py.
7. **Scene Replay titles** (script/en/scenes.tsv): ためゼネ号 = "The Tamezene" (the wagon's joke name, kept as a
   name), 少年兵 = "child soldier" as in the PS1 script, リーゼント = "The Pompadour". Reverse: edit the file.
8. **Staff credits (ending, ava041)** repainted in the strip pictures p_staf*.bmp (2026-12-21): Times New Roman
   Bold 21 px, white with a black edge (like the original lettering), roles left / names right as in the
   Japanese layout, everything left of picture x 490 (= screen x 594, TV-safe). Wording follows the PS1
   project's credits where the item is the same; new PS2-staff names romanised by reading, uncertain ones
   marked "(?)" in script/en/credits.tsv (column 'en'; not shown in game). Items already in English (T's MUSIC,
   GAINAX SHOP, (C) lines) left untouched. Seen in PCSX2 (captures/end2). Reverse: remove the p_staf entry from
   tools/uispec.py SPECS, or edit script/en/credits.tsv.
9. **Spoken menu voices and title calls not subtitled** (2026-12-21; confirmed by the user 2026-12-22): the program
   plays 13 short system voices (Maya or Hyuga, BINDADX sv_m_/sv_h_, e.g. コンフィグです "Config",
   最初から始めます "Starting from the beginning", 前の画面に戻ります "Back to the previous screen") the moment
   the player picks a menu item - the English item is on screen. The title calls (STC_*.adx, "Neon Genesis
   Evangelion: Girlfriend of Steel Special Edition!") play with the logo on screen (as Oh My Goddess PS2
   decision 17). Subtitling them would need new drawing code in the menus. Transcripts (anime-whisper):
   work/sysvoice/anime/*.srt. Reverse: write that code (FUN_001b1f90 plays SV_?_NN, NN = sound id).
10. **Opening movie (OP*.SFD) has no speech** (music and effects only; Whisper large-v3 and anime-whisper both
   return only their usual music hallucinations): nothing to subtitle.

11. **Signs and text cards in background pictures** (tools/bgsigns.py, tools/piccards.py; 2026-12-22,
   unattended, same rule as the PS1 project's decision 14/16): English where a sign names a place or is a label
   the player reads - "Dr. Akagi's Lab" + "OUT" (gfront18), "Pilot Standby Room" (gfront23), "Baths" (gfront04),
   "Home Ec" (school04), "JSSDF Hospital" (c130 = jibyoin), and new in the PS2 art the 隊員食堂 plaque "Mess
   Hall" (ce011bg, ja002, written top to bottom like the original). Text cards redrawn: そして、日曜日の朝 "And
   then, / Sunday morning" (c106, as the PS1) and the new caption 新兵器・垂直式使徒キャッチャー "New Weapon:
   Vertical Angel Catcher" (c143t, drawn on c143, the same picture without the caption). The screen shows
   only picture columns 40-679 (measured), so wording is fitted into that part. Left as scenery, as the PS1:
   Shin-Kabukicho address plates (kabu*), maps (c101, c221), menus (hospi02, ce011bg's small strips), shop
   names, the hospital's wall plaques and department lists, Mana's name on the blackboard (c019), the welcome
   arches (c118, c282), the NERV card-reader "good morning" (c029_*). All 835 background pictures were
   looked at (work/signs/sheets). Seen on screen: JSSDF Hospital (ava032), Sunday morning (ava026), Angel
   Catcher (ava028), Mess Hall (ja002). Reverse: remove the SPECS.update lines for _bgsigns / _piccards in
   tools/uispec.py (or entries in SIGNS / CARDS).

- 2026-12-22, user: "ok to all" - confirmed DECISIONS 9 (no subtitles for menu voices / title calls), the credits
  readings marked "(?)" as they are, and "Tokyo-3 Junior High", "Block N", "The Tamezene".
12. **Subtitle timing fix** (tools/timerfix.py, 2026-12-22, after the user's report "once you proceed to the
   classroom they're out of time"). Cause: in timed voice scenes the game starts its line clock when it ASKS
   for the voice, but the voice only starts once its data is read; when music or pictures load at the same time
   (classroom, rooftop ...) the voice starts up to ~1.5 s late and every line of the scene shows early. The
   Japanese text box had the same fault in the original. Fixed in the program: the clock waits while the voice
   is still loading, then gets a 0.2 s head start (the time a subtitle picture takes to load). The developers
   had hand-corrected seven scenes for the old behaviour (";時間補正" = time correction: ava021b rooftop,
   ava031 178, ava035 216, ja003 sc001/sc004/sc008/sc010); with the clock fixed those corrections put the
   lines 0.3-1 s off the voice (checked with Whisper word times), so they are commented out (same-size edits).
   Measured in PCSX2 (classroom, rooftop, game01): ordinary lines now show within ~0.1 s of the developers'
   planned times (before: 0.8-1.4 s early in the classroom and on the rooftop). Not changed: a line right
   after a background change or a face's first appearance still shows 0.4-1 s late, because the game loads
   that picture before the line (as in the original). Works the same on a real PS2 (it reads the sound
   library's own status, no emulator tricks). Reverse: tools/timerfix.py --undo and empty SCRIPT_EDITS, then
   tools/build.py.
