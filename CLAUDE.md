# Number Adventure — project notes for Claude Code

A two-player "trap" number game. Python 3.12 + Streamlit (>=1.52). Single file: `app.py`.
Run with `run.bat` (creates `.venv`, installs `requirements.txt`, runs `streamlit run app.py`).

## Game rules (do not change unless asked)
- Each player picks a number 1–100.
- 16 secret traps per game: 8 random in 1–80, 8 random in 81–100.
- If 100 has not been a trap for 2 games in a row, the next game forces 100 to be a trap.
- Only one player hits a trap → the other wins. Both hit traps → draw.
- No traps → bigger number wins; same number → draw.
- Modes: vs Friend (pass the phone) and vs Computer (computer picks randomly).
- Tournament keeps the latest 5 games; standings sorted by wins, then name.

## Screens (match the design exactly)
One 390×844 phone frame per screen, no tabs. Main button sits at the bottom of the frame.
1. **Home** — "SEASON 1" + help button, "NUMBER / ADVENTURE" title (second word yellow), tagline, 5 tilted number tiles
   (12, 47 mint, ? yellow, 88, 100 coral with white "TRAP" tag), 3 rule chips
   (1–100 any number / 16 secret traps / Biggest safe wins), "CHOOSE YOUR BATTLE"
   with vs Friend / vs Computer cards (selected = yellow border), name inputs, PLAY NOW.
2. **Pick** — back button, "GAME n/5", VS avatar pill, "PLAYER 1/2", "<name>, your turn!", 200px number ring
   (mint border ≤80, coral >80), zone badge (SAFE-ISH ZONE "8 traps hide in 1–80 · 10% risk" /
   DANGER ZONE "8 traps hide in 81–100 · 40% risk"), slider with mint 0–80% / coral 80–100% track,
   −10 −1 +1 +10 buttons, LOCK IT IN, hint text. Player 2 sees a dashed "Pass the phone" note.
3. **Reveal** — "THE BIG REVEAL", tilted yellow trophy tile, "<NAME> WINS!", two player cards
   (winner: yellow border; trap: coral border, number struck through, "BOOM · TRAP"),
   grid of the 16 traps (low = purple, high = dark red, picked trap = solid coral), confetti, REMATCH, Leaderboard, New players.
4. **Leaderboard** (opened from Reveal) — back button, "TOURNAMENT", podium (2nd · 1st with crown · 3rd), RECENT GAMES rows with result pills, NEXT GAME.

## Design tokens
- Background `#150F33`, card `#231A4F`, card border / raised `#3A2D78`, input bg `#0F0A26`
- Text `#FFFFFF`, muted `#B9B0E8`
- Yellow `#FFD23F` (shadow `#C99A00`, text on it `#2A1A00`)
- Coral `#FF5C7A` (shadow `#B8274A`, dark bg `#4A1530`, light text `#FF8FA3`)
- Mint `#3BE8B0` (shadow `#1C9C74`, dark bg `#0E3B33`)
- Fonts: Lilita One (headings, numbers, buttons), Nunito 600–900 (body)
- Chunky 3D buttons: solid fill + `box-shadow: 0 7px 0 <darker>`; press moves down.
- Radii: buttons 16–20px, cards 16–22px. Touch targets ≥ 44px.
- Mobile first: content max-width 440px; Streamlit columns must stay side by side on phones.
- No emoji in the UI; icons are inline stroke SVGs.

## Code conventions
- Render custom HTML through the `html()` helper (strips line indentation so Markdown doesn't make code blocks).
- Always `escape()` player names before putting them in HTML.
- Use button `on_click` callbacks to change state; keep game logic functions separate from UI.
- Styling lives in the `CSS` string; target Streamlit with `role`/`data-testid` selectors and
  `.st-key-<key>` classes (works on new react-aria markup and older baseweb markup).
