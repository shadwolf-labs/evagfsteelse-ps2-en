# Plan - Girlfriend of Steel Special Edition PS2 English translation

## Milestones (proposed 2026-12-20, to agree with the user)
0. Wait for the PS1 Girlfriend of Steel script (..\..\Evangelion 1 PSX) - this game reuses it.
1. Set-up and survey: Redump check; BIND.AFS unpack/rebuild identical; LZSS encoder; PCSX2 private copy; Ghidra.
2. English in game: font (k20/k24/kanji24k), half-width letters, line wrap; first English line on screen.
3. Text tools: export / fit / build for the .txt scripts and program strings.
4. Script: carry over PS1 lines, translate new ones (ja*, changed lines); consistency pass.
5. Pictures: BMP survey (title + "Translation by shadwolf-labs", menus, chapter cards); OP movie check.
6. Review with the user, real-PS2 check, release.

## Decisions made by the user (2026-12-20)
1. Wording: the ADV Films English release (not Netflix).
2. Spoken audio in doubt: several Whisper models incl. anime-trained ones, consensus; one model per project,
   at most 2 running on the PC at once (CLAUDE.md).
- Release README: never say the game wasn't played to the end or that anything wasn't reviewed/seen.

## Open decisions (for the user)
- Repo name.
