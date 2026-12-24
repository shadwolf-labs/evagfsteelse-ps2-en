# Neon Genesis Evangelion: Girlfriend of Steel Special Edition (PlayStation 2): English Translation

This is an English fan translation of *Shinseiki Evangelion: Koutetsu no Girlfriend Tokubetsu-hen*
(新世紀エヴァンゲリオン 鋼鉄のガールフレンド 特別編, GAINAX / CyberFront 2006, SLPM-66336) for the Sony PlayStation 2,
by **shadwolf-labs**. It is the 2006 remake of the visual novel *Girlfriend of Steel*. A new girl, Mana
Kirishima, transfers to Shinji's class just as a mysterious robot appears near Tokyo-3. The Special Edition
adds new scenes about the lives of the robot's young pilots.

**Also known as:** Koutetsu no Girlfriend Tokubetsu-hen. **Platform:** PlayStation 2 (PS2).

**Current version: v1.0** (2026-12-22). Download it from [Releases](../../releases/latest).

## Screenshots

![Title screen](screenshots/title.png)
![Title menu](screenshots/menu.png)
![Dialogue in the classroom](screenshots/dialogue.png)
![Dialogue on the school roof](screenshots/rooftop.png)
![Dialogue while exploring](screenshots/explore_talk.png)
![Look, Talk and Move](screenshots/explore.png)

## Translated

- All story dialogue: 3,418 subtitle lines, including the new Special Edition scenes. Lines shared with the
  1998 PlayStation game use the same English as our PlayStation *Girlfriend of Steel* translation.
- Choices, places on the move screen and the map name tags.
- Pictures: the title screen and its menu, the sub menu, Save and Load, Config, all system and memory card
  messages with the MAGI ACCEPT / CANCEL box, the choice panel, Scene Replay with its scene titles, the
  scene-skip labels and the full-screen title cards.
- Signs and captions in the artwork: door plates and signs that name a place ("Dr. Akagi's Lab", "Pilot
  Standby Room", "Baths", "Home Ec", "JSSDF Hospital", "Mess Hall"), the "And then, Sunday morning" card and
  the "New Weapon: Vertical Angel Catcher" caption.
- Ending staff roll: all credits in English.
- "Translation by shadwolf-labs" on the title screen.
- Subtitle timing: in voiced scenes the game started timing its text before the voice had begun, so in some
  scenes (the classroom, the school roof ...) every line showed up to a second and a half early. The text now
  waits for the voice and appears as each line is spoken.

Names and terms follow the ADV Films English release of the TV series: Shinji Ikari, Asuka Langley Soryu,
Rei Ayanami, Misato Katsuragi, Ritsuko Akagi, Gendo Ikari, Kozo Fuyutsuki, Ryoji Kaji, Toji Suzuhara, Kensuke
Aida, Hikari Horaki, NERV, the Angels, Unit-01 and the JSSDF.

## Patching

The patch applies to the Redump image of the game.

| Your copy (Redump) | Patch |
|---|---|
| `Shin Seiki Evangelion - Koutetsu no Girlfriend Tokubetsu-hen (Japan).iso` | `Evangelion.Girlfriend.of.Steel.Special.Edition.English.v1.0.xdelta` |

Apply it to the `.iso` with [Delta Patcher](https://github.com/marco-calautti/DeltaPatcher) or another xdelta
patcher. The patcher refuses a file that is not the right image.

Checksums of the `.iso` before patching (Redump):

| Size | CRC32 | MD5 | SHA-1 |
|---|---|---|---|
| 1,880,031,232 | 17539ABB | 2d6864c967b7e097e195abd88539501d | bda542979a7dea98f4aa288336016160ea0f94bd |

The patched image is the same size as the original and fits a single-layer DVD. For the checksums of the
patched image, see the release's `README.txt`.

The patched game is meant to run on a real PlayStation 2, burned to a disc or through the usual loaders. It was
tested in PCSX2.

## Known limitations

- The game's logo on the title screen is left as it is, as in the original artwork.
- Songs, the characters calling out the game's title and the operators' short menu announcements
  ("Config", "Loading" ...) are not subtitled: the matching words are already on screen.

Reports are welcome in [Issues](../../issues).

## Building from source

The tools in [`tools/`](tools/) rebuild the translation from your own copy of the game. They need Python 3,
Pillow and numpy, on Windows (some lettering uses Times New Roman). This repository contains no game data.

1. Put the Redump `.iso` in the project folder under its Redump name (see the table above).
2. Extract the disc files to `work/disc` with
   `python -I tools/ps2/disc_extract.py "Shin Seiki Evangelion - Koutetsu no Girlfriend Tokubetsu-hen (Japan).iso" work/disc`.
3. Run `python -X utf8 tools/build.py`. It builds `test_j.iso`.
4. Run `python -X utf8 tools/release.py VERSION`. It makes the patch in `work/release/`.

The English text is in [`script/en/`](script/en/). [`NOTES.md`](NOTES.md) lists this game's formats and addresses.

## Credits

- Translation and hacking: shadwolf-labs.
- Subtitle font: Cabin Condensed (SIL Open Font License, see `tools/fonts/LICENSE_CABIN_OFL.txt`).
- *Neon Genesis Evangelion* © GAINAX / khara; game © 1997, 2006 GAINAX, © 2006 CyberFront.

This is an unofficial fan project, not affiliated with the rights holders. Please own the original game.

## Version history

- **v1.0** (2026-12-22): first release.
