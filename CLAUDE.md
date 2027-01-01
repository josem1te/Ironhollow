# Ironhollow — briefing for Claude Code

The owner is Alonzo. He designs and playtests on his phone; you build. Treat yourself as co-developer: if a request is outdated, conflicts with what's built, or would hurt the game, say so plainly and propose the better version. He wants honesty over agreement.

## Start here
**Project memory (since 2026-12-17):** read `START_UP.md`, `RULES_CARD.md` and the newest `CHANGELOG.md` entries first. When they disagree with chat memory, they win. "Run Start Up" and "Exit" / "save progress" follow the routine in `RULES_CARD.md`.

Read `docs/FIRST-TASKS.md` first: eleven fixes from Alonzo's phone playtest and a review pass, in order. Then `docs/ROADMAP.md`.

## Design pillars (Alonzo, 2026-12-27)
Check every pass against these keywords. If a change fights a keyword, flag it before building. If it serves three or more, it's probably right.

- **THE LOOK:** voxel-layered, pixel-baked, blackened iron, one accent color per character, silhouette-first, phone-readable, scanlines across the body, strong outline, painted hub, dimensional bosses.
- **THE FEEL:** weighty, parry-driven, telegraphed, punishing-but-fair, hit-stop, every hit lands, death teaches and never wastes time.
- **THE WORLD:** cathedral, eclipse, bell, ash, oath, redemption, fallen brothers, counterfeit glory, sacred dread, the king who would not fall.
- **THE STRUCTURE:** descent, gatekeeper -> fog gate -> boss, hub that fills with redeemed souls, inheritance (armor OR weapon), one pass at a time, approval before rollout, Cast lineup approval first.
- **THE TONE:** cryptic, mournful, environmental storytelling, dying lines, ~70% of the truth shown, names carry lore.
- **ANTI-KEYWORDS (never):** generic knight, red-on-red (telegraphs own saturated red, nothing else), smooth-and-clean, UI pills over the world, scope creep (no stamina/open world/crafting/multiplayer), stacked passes, inventing systems instead of reporting them.
- **THE GOAL:** unrecognizable in a couple months, by transformation in one direction, not accumulation in five. Every pass makes the game more itself: darker, weightier, more readable, more redeemed.

## Product
Mobile Souls-style boss rush, aiming to ship. "Throwback but new": 16-bit-style dark pixel art, HD-2D (2D sprites in a lit isometric three.js arena).
The signature hook we're building toward (see docs/ROADMAP.md):
- **Shaping the battlefield**: earth walls today; later stairs and layered arenas, and a different building style per hero.
- **Echoes of your deaths**: your last failed attempt returns as a ghost ally.

## Where the detail lives
**`docs/BUILD-HISTORY.md`** holds the full build notes: every system, switch, file and tuning table, word for word as they used to stand here. It is long, so search it, don't read it whole.
- **Before changing a system, search it there** by name or code word, for example `grep -n -i "seraph\|E3L" docs/BUILD-HISTORY.md`, and read the entries that match. This is a rule, not a tip: the notes say which parts must change together.
- Some entries are superseded by later ones. The highest version number wins, then the code itself.
- **New build notes go in `docs/BUILD-HISTORY.md`,** not here. Only a rule that every session needs goes in this file.

## Run order
1. Session start: `START_UP.md`, `RULES_CARD.md`, newest `CHANGELOG.md` entries.
2. What to work on: Alonzo's latest message, then "Waiting on me" and "Next steps" in `START_UP.md`. `docs/FIRST-TASKS.md` and `docs/ROADMAP.md` are the older lists.
3. Every pass: brief (if it's big) → his approval → proof, in the Cast lineup or Developer mode → his approval → live for players → tested as a player → next pass. One pass at a time.
4. Before each pass: tag a rollback point (`pre-<pass>`). After it: `CHANGELOG.md`, `START_UP.md` and the build notes.

## Code map (`game/index.html`, one file, about 8,700 lines)
- three.js r149 from CDN, `vendor/three.min.js` offline. No build step. The whole script sits in a block `{ ... }`, so nothing is global: tests inject a hook just before `resetActors(0);`.
- `loop` runs everything. `start` begins a fight, `descFight(ch,k,test)` starts one from the map, `upBoss` and `upPlayer` run the fight, `bossSprite` and `knightSprite` draw the foe, `updateCam` and `camFit` aim the camera.
- Boss ids are old names on purpose: `beast` is the Demon King, `dragon` is the Storm Wyrm. Game logic checks `BD.id`.
- Six main bosses, Elian, Caspian, Fenwick, the Oath and the side bosses Gravedigger, Kite Knight, Slag Hound and Drowned Hart are **live 3D models drawn as cubes**, with our own file format and player (no GLB loader, no `AnimationMixer`). Heroes, the other knights, the Acolyte, the Toll Collector and the Choir are 2D sprites.
- Save data is `SAVE`. Other stored settings use keys like `ih<number>-name`; save codes only include keys of that form.

## Rules learned while building
**Warnings and readability**
- Anything that hurts on the floor is saturated red with a pale edge, through `mkTele`, `dRing` or `dRim`. New warnings pass no colour. Only the Warden's safe circle and the Kite Knight's harmless gust differ. Kept exceptions: phase-2 crimson in arenas, bleed trails, red numbers on the hero, the Seraph's soaked wings.
- Warnings always draw above sprites (`depthTest:false`, `renderOrder` 19–20).
- Floor sigils stay dark and carved. Bright or glowing ones read as attacks. Keep the Vale's floor even, or the Wraith's hunting shadow gets lost.
- Attacks, stuns and deaths keep their full frame rate and timing. Stepped poses are for idle and walking only.

**Performance and loading**
- Never build a sheet or a set of cubes mid-fight.
- Put nothing within 1 unit of the fight camera, and never stack thin planes: they flicker.

**Movement and damage**
- Never push a boss without checking `onGround`. Code that hits bosses checks `gone()`.
- The Choir is two bosses in one fight. Player hits go through `duoBoth`.
- Path damage goes through `pathHurt` (8% cap, never the kill). Code that stuns a boss on a wall skips `w.ice` and `w.tr`.
- A new kind of attack needs a case in `ecTick`, or the Echo just fades.

**Models and files**
- After rebuilding a boss model, pack it again with `kite_pack.html`, or the two files differ. Rename the files if installed phones must get them at once: `sw.js` can serve an old copy.
- Triangle order in a model must never change: parts are index ranges.
- After changing a model or painting, remake its still or `_st.png` sheet.
- Blender (`bpy`) is for building only. Never ship it.

**Approval and story**
- New looks start with `live:false`, in the lineup or Developer mode. New test switches go in `#devTg`.
- Finished and approved, so leave alone: the fire wall and fire tornado, the First Smith's lines, the knight omen lines.
- The great bell must never ring before the secret ending.
- New story text follows `docs/LORE-BIBLE.md` and needs Alonzo's approval.
- Before release: `DEV.ok=false`, and decide on `FREE_LOOK`.

## Rules that have held so far
- Art passes are **rendering only**: combat, hitboxes, HP/poise, damage and timings stay unchanged unless Alonzo asks for a gameplay change.
- Keep old implementations behind toggles; revert by flipping the toggle, not by restoring a backup.
- Work in phases and show each one before continuing.

## Testing
- Syntax: extract the last `<script>` from `index.html` and run `node --check`.
- Smoke test: `python tests/smoke_fights.py` (Playwright with swiftshader WebGL; it serves `game/` on :8765). It must report no page errors.
- Check phone layouts at 844×390 and 740×360 (landscape) and 390×844 (portrait).
- WebGL can't use images opened from `file://`. Always test through a local server.

## Known debts
- One giant file: split into modules when moving to a build step.
- Older art debts are at the end of `docs/BUILD-HISTORY.md`.
