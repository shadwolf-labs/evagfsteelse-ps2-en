# Review plan

What to look at, in order. At most two scenes per viewing; write what to fix in REVIEW_LOG.md (or just tell me).

## How to play a scene
In a terminal in this folder:

    python -X utf8 -I tools/review.py ja001

The game opens in a normal window with sound; a game controller works (Xbox / PlayStation / most USB pads), and
so does the keyboard. On the title screen choose **New Game**: the opening movie plays (45 s), then the chosen
scene starts instead of the usual first scene. Close the window when you are done. Without a name,
`tools/review.py` plays the game from the start.
Buttons: Circle = next line / choose, Cross = back, Start = sub menu (Save / Load / Config) in the walk mode.

## Viewings
1. **ja001** - new scene (after ava022b): Shinji and Asuka at home, Mana and Musashi/Keita (216 lines, 194 new).
2. **ja002** (123 lines, 117 new, after ava033N) and **ja003** (188 lines, 172 new, the epilogue after ava043).
3. **Screens**: from the start (`tools/review.py` with no name): title screen with "Translation by shadwolf-labs",
   Config, the boot memory-card messages, New Game -> opening -> title card "NEON GENESIS EVANGELION /
   GIRLFRIEND OF STEEL", first walk (Look/Talk/Move), Start -> sub menu, Save and Load screens.
4. **Ending credits**: `tools/review.py ava041` (the last story scene; the staff roll follows it).
5. Optional spot checks - old scenes with the most changed lines (the rest is the reviewed PS1 English):
   ava025 (7 changed), ava028 (5), ava037 (5), ava026 / ava035 / ava036 (4 each).
   ava026 opens with the "And then, / Sunday morning" card and ava028 with the new "New Weapon: Vertical Angel
   Catcher" caption (both redrawn in English); ja002's cafeteria has the "Mess Hall" plaque.

## Already checked by me (screenshots)
Title screen, Config, memory-card messages, opening subtitles, title card, first walk, sub menu, save/load,
SELECT choice panel, staff credits, background signs and the two picture cards (DECISIONS 11), and the start of ja001 / ja002 / ja003.
