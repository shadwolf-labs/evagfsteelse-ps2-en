# Translation brief (story script) - for helpers and for reference

Game: *Shinseiki Evangelion: Koutetsu no Girlfriend Tokubetsu-hen* ("Neon Genesis Evangelion: Girlfriend of Steel
Special Edition", PS2, Gainax/CyberFront 2006): the remake of the 1998 PS1 visual novel *Girlfriend of Steel*,
whose English translation is finished (..\..\Evangelion 1 PSX, the master for names and wording). Most lines are
the same as the PS1 game and already have English; this brief is for the lines that are new or changed.

Story: set around TV episodes 8-13. Shinji is the hero; Mana Kirishima, a cheerful new transfer student, moves
in next door and gets close to him - she is secretly a pilot of the Strategic Self-Defense Force's T•RIDEN•T
land-cruiser robots (with Musashi Lee Strasberg and Keita Asari). Asuka, Rei, Misato, Kaji, Ritsuko, Toji,
Kensuke, Hikari and the NERV bridge crew are all there. Everyday school/NERV life with comedy and a growing
romance, turning serious and sad near the end. Every line is voiced; the text is a subtitle under the picture.

New scenarios of this edition (scripts in `work\text_utf8\`, UTF-8 copies; lines starting with `;` are the
writers' stage directions and notes - read them, they explain the scene):
- `ja001.txt` (+ variant `ja001b.txt`), voice ids `ja....`: Asuka and Shinji minding the flat alone / a chance
  date in Kichijoji (between ava022b and ava023 of the old story).
- `ja002.txt` (+ `ja002b.txt`), ids `jb....`: Mana, Musashi and Keita at the JSSDF military school / training
  ground, the secret hangar (between ava033 and ava033b).
- `ja003.txt` (+ `ja003b.txt`), ids `jc....`: a new ending for Mana and Shinji.
Dialogue lines look like `Speaker「$voiceid Japanese text」`. The old story's scripts (ava0*.txt, game*.txt) are
in the same folder, for context only.

## Input
`script\ja\todo\GROUP.tsv`: `pic  speaker  japanese  overflow  match  ps1_japanese  ps1_english`
- `pic` = the voice id = the subtitle picture we draw. One row per picture to translate.
- `match` = new (no PS1 line), or near/partial: a PS1 line is very similar - `ps1_english` is its approved
  English: keep it as far as the meaning allows, change only what the Japanese changed.
- Lines already translated (same as the PS1 game) are not in the file; find them in `script\en\pics.tsv`
  (pic -> English) to see the conversation around yours.

## Output
`script\en\new\GROUP.tsv`, UTF-8, one row per input row: `pic<TAB>English`. No header.
- Each subtitle has **2 lines of about 70 letters** (about 140 in all), wrapped automatically. Most lines fit on
  one line - keep them short and natural, like subtitles. Use `|` only to force a line break (rarely).
- Several pictures often make one sentence (a long Japanese sentence split over 2-3 voice clips); translate so
  each piece reads naturally on its own and the pieces join up (end with "..." or a comma where it continues).
- Characters: plain ASCII letters, digits, space and . , ! ? ' " - : ; ( ) & / ~ * + % #. Also ♪ and ♥ (where
  the Japanese has them) and • only in T•RIDEN•T. Write "..." for ・・・ and …. No curly quotes, no Japanese.
- Lines already English/German in the game ("Guten Morgen!", "I'm Number one!"): keep as they are.
- Check: `python -X utf8 tools\fitcheck.py script\en\new\GROUP.tsv` must report 0 problems.

## Names and terms (docs/GLOSSARY.md is the master list)
- ADV Films English wording (dub/subtitles). Shinji Ikari, Asuka Langley Soryu, Rei Ayanami, Misato
  Katsuragi, Ritsuko Akagi, Gendo Ikari, Kozo Fuyutsuki, Ryoji Kaji, Maya Ibuki, Makoto Hyuga, Shigeru Aoba,
  Toji Suzuhara, Kensuke Aida, Hikari Horaki, Pen Pen; Mana Kirishima, Musashi Lee Strasberg, Keita Asari.
- T•RIDEN•T (トライデント, ライデン in the script) - exactly so, with the dots; "T•RIDEN•T land cruiser" only where
  the Japanese spells out the full name. Plural: T•RIDEN•Ts.
- NERV, SEELE, Angel (使徒), Eva / Evangelion, Unit-00 (零号機), Unit-01 (初号機), Unit-02 (弐号機), Entry Plug,
  AT Field, LCL, synch ratio (シンクロ率), the Cage (ケイジ), GeoFront, Central Dogma, Tokyo-3, Second Impact,
  the JSSDF / Strategic Self-Defense Force (戦略自衛隊, 戦自), the Commander (碇司令) / Sub-Commander
  (副司令), Class Rep (委員長 = Hikari), Wondergirl (Asuka's ファースト / 優等生 for Rei), Third Child (サード
  チルドレン).
- Shinji calls Gendo 父さん = "Father". Asuka: バカシンジ = "Shinji, you idiot" / "Stupid Shinji".
- Forms of address: drop -san/-kun/-chan as ADV did (Misato's "Shinji-kun" = "Shinji"). 加持さん = "Mr. Kaji"
  when Shinji/Asuka/Mana speak to him; Misato says "Kaji". 葛城さん / ミサトさん = "Misato". 赤木博士 = "Dr.
  Akagi". 霧島さん = "Kirishima" or "Mana" by context. Toji's nickname for Shinji センセ ("teacher", jokingly): "Shinji" or "buddy" by context (not settled yet).
- Places: 芦ノ湖 Lake Ashi, 吉祥寺 Kichijoji, 歌舞伎町 Kabukicho, 白糸の滝 Shiraito Falls, 箱根 Hakone, コンフォート
  １７ Comfort 17 (Misato's apartment building).

## Voice
Natural, lively late-1990s anime-dub English, concise. Keep each voice: Shinji timid, polite, hesitant ("Um...",
"I'm sorry"); Asuka loud, proud, bossy, teasing, sprinkles German; Rei flat, short, odd; Mana bright, playful,
a little mysterious, flirts with Shinji; Misato breezy, teasing, beer-loving, serious at work; Ritsuko dry and
cool; Kaji smooth and flirty; Gendo terse, cold; Toji brash, casual (Kansai dialect: casual English, no fake
accent); Kensuke a military otaku, excitable about weapons; Hikari proper and earnest; Musashi blunt and tough;
Keita quiet; Hyuga earnest officer. Comedy stays funny: adapt jokes and puns, don't explain them. No added
profanity. 独り言 = Shinji's inner monologue (first person, "I").

## When done
Report: lines translated, and any lines you were unsure of (pic, Japanese, your choice) - short.
