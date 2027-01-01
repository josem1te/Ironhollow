# Ironhollow

A dark-fantasy pixel-art boss rush for phones: Souls-style fights in an isometric 3D arena with HD-2D sprites (2D characters in a lit 3D world).

Current build: **v0.20** (Dec 15, 2026).
Live prototype: https://claude.ai/artifact/XftNvf6TeeLsNByH64GF8y

## What's in this folder

| Folder | What it is |
|---|---|
| `game/` | The whole playable game. `index.html` holds all the code; the PNGs are boss sprite sheets. |
| `game/vendor/three.min.js` | three.js r149, for playing offline. `index.html` loads it from a CDN by default. |
| `art/reference/` | The boss art the animations are built from. The Demon King is an original design since v1.52; his old placeholder is deleted. |
| `art/pipeline/` | Python scripts that animate the reference art into sprite sheets (`rig.py` is the cut-out rig, `sdf.py` the painted renderer for the Warden and Colossus). |
| `art/out/` | Where the pipeline writes new sheets before `export.py` copies them into `game/`. |
| `src-reference/` | Older standalone versions of the hero and boss sprite code. Everything in them is already inside `index.html`; they're kept only for reference. |
| `tests/` | A headless smoke test that fights every boss and reports errors. |
| `docs/` | Roadmap, design decisions, and the original prompt pack. |
| `CLAUDE.md` | Briefing for Claude Code: pillars, rules, run order, short code map. Claude Code reads this automatically. |
| `docs/BUILD-HISTORY.md` | Full build notes for every system. Search it before changing one. |

## Play it on your computer and phone

1. Open a terminal in `game/` and run `python3 -m http.server 8000`. A server is required: browsers block sprite sheets opened straight from disk.
2. On the computer, open http://localhost:8000
3. On your phone (same Wi-Fi), open `http://<your computer's local IP>:8000`

## Work on it with Claude Code

1. Install Claude Code and open this folder in it.
2. Start with `git init` and a first commit so every change can be undone.
3. Say: "Read CLAUDE.md and start on docs/FIRST-TASKS.md."

## Rebuild a boss sprite sheet

```
pip install numpy pillow scipy
python art/pipeline/wraith.py            # writes art/out/wraith.png, wraith2.png, wraith.json
python art/pipeline/export.py wraith wraith2
```
Then paste the new JSON values (rows, R) into the `ART_BOSS` object in `game/index.html`.
