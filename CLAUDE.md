# Ironhollow — briefing for Claude Code

The owner is Alonzo. He designs and playtests on his phone; you build. Treat yourself as co-developer: if a request is outdated, conflicts with what's built, or would hurt the game, say so plainly and propose the better version. He wants honesty over agreement.

## Start here
Read `docs/FIRST-TASKS.md` first: eleven fixes from Alonzo's phone playtest and a review pass, in order. Then `docs/ROADMAP.md`.

## Product
Mobile Souls-style boss rush, aiming to ship. "Throwback but new": 16-bit-style dark pixel art, HD-2D (2D sprites in a lit isometric three.js arena).
The signature hook we're building toward (see docs/ROADMAP.md):
- **Shaping the battlefield**: earth walls today; later stairs and layered arenas, and a different building style per hero.
- **Echoes of your deaths**: your last failed attempt returns as a ghost ally.

## Architecture (game/index.html, one file, about 2,600 lines)
- three.js r149 from CDN (`vendor/three.min.js` for offline). The whole game script is wrapped in a block `{ ... }`, so nothing is global. To poke state from tests, inject a hook such as `window.__H={G:()=>G}` just before `resetActors(0);` near the forge code.
- **Fight camera (v0.21):** `updateCam` aims 30% of the way from hero to boss; `camFit` projects the boss's head and feet and the hero to the screen each frame and eases a zoom-out (`G.cz`) until the boss's head clears the HUD and everything is inside the frame. The pull-back is capped (`CAMF.maxP` portrait, `CAMF.maxL` landscape) so the hero never gets tiny; past the cap, `bossArrow` shows an edge arrow (`#barrow`). Tuning lives in `CAMF`.
- **Fight HUD (v0.21):** `#ctl.intro` hides the combat buttons under the boss intro card. The boss tip is `toast(m,ms,true)` (class `.tip`): under the boss bar in landscape, dismissed on the first attack/dodge/parry. In landscape the boss bar is slimmer, and `#hud.bunder` fades it to 40% while the boss's head is under it (`G.headY` from `camFit`). The camera's top limit is `CAMF.top` in portrait and `CAMF.topL` in landscape.
- **Hero findability (v0.21):** `heroFind` draws a pulsing ground ring in the hero's color (`heroRing`, renderOrder 2) and, when the hero stands behind the boss sprite, an accent silhouette (`V.sil`, renderOrder 18, `depthTest:false`). Both stay below the telegraphs.
- **Rendering:** the scene renders to a low-resolution target, then a posterize post pass gives the pixel look ("Pixel look" setting). Telegraph materials use `depthTest:false` with `renderOrder` 19–20, so they always draw above sprites. Keep it that way.
- **Heroes:** Vael, Wren, Isolde and Ashka are code-drawn sprites built at load by `pxKit` (`SPRITE_BUILDERS.kit`).
  - Frames are 96×80. Back-view rows carry a `B` suffix. `setFrame(V,row,i,flip)` draws a frame, `sprFace` handles facing, and `sprTrail` draws weapon trails.
  - **3D is retired (v0.21).** Alonzo chose the 2D / HD-2D look. The 3D Vael (`V3`), the T key, `#vtog` and the "Heroes/Bosses: 2D/3D" settings are gone; `VMODE`, `spriteOn` and `bossSprOn` are fixed constants. The hidden 3D rigs (`hm.g`, `BMod.g`) still carry positions that the sprites copy, so don't delete them without moving that logic. Remove the dead 3D code when splitting into modules.
- **Bosses:** the six bosses are Warden, Colossus, Wraith, beast (displayed as "The Demon King"), Seraph and Dragon (displayed as "Storm Wyrm"). Internal ids are unchanged on purpose, because game logic checks `BD.id`.
  - Painted bosses use PNG grid sheets (8 columns) described by `ART_BOSS` meta: rows `{name:[start,count]}`, `R`, `FW`, `FH`, `ax`/`ay` anchor, `arch` (maps attack keys to row archetypes), `fx`, and `wsc` (world scale).
  - Each boss has a phase-2 sheet (`<file>2.png`). `getBSpr(i,p2)` builds a sprite and `bSetFrame` draws a frame, using `<row>B` back rows when `V.back` is set.
  - `bFace` eases facing and plays a squash turn when the boss switches left/right or between views.
  - **Side profiles (v0.22):** the Warden and Colossus have `idleS`/`moveS` rows (appended at frames 60–71, so older frame indices never move). `bFace` picks front / side / back from how far the boss faces into the screen, using the bands in `BVIEW` (gaps between bands hold the current view so it doesn't flicker); `bSetFrame` uses `<row>S` when `V.side` is set. The "Boss side views" setting turns it off. The four painted bosses have no side art yet: a real profile can't be made from a front painting, so they need side and back reference art first. `bossFrame` picks rows from boss state; `bossIntro` plays entrances.
  - `BOSS_SPRITES` (fully code-drawn bosses) is still embedded but unused for the art bosses.
  - **Footwork (v0.21, a gameplay change Alonzo asked for):** `footwork()` in `upBoss` makes bosses in range circle the hero (switching direction now and then) and step back when crowded, instead of standing still. It runs while chasing and in the last 40% of recovery at half speed; the first 60% of recovery stays a still punish window. Not for the Dragon, or while flying or burrowed. Tuning lives in `FOOT`; the "Boss footwork" setting turns it off.
  - The walk cycle's frame rate follows real ground speed (`V.mph`), bosses lean into travel, and the Warden, Colossus and Demon King kick up dust on footfalls.
- **Loading:** sprite sheets preload behind a "Forging…" overlay (`artReady`). Never build a sheet mid-fight.
- **Hub (v0.23):** the game opens in a walkable courtyard (`UI==='hub'`) instead of the menu. `hubG` holds the scene (bonfire, colonnade, three stations in `HUBST`); `showHub` sets its lighting; `upHub` moves the hero with the same joystick/keys as fights, pushes out of `hubSolid` circles, and shows `#hprompt` near a station. Stations reuse existing panels: Forge → `openAr`, Boss gate → the menu's `fight` view, Shrine → the `pil` view (levels and abilities are meant to live here next). `hubPanel` marks a menu panel open over the hub; its Back button calls `hubClose`. `enterHub`/`leaveHub` switch in and out; `toMenu`, `closeAr` and `closeCast` return to the hub, and after a fight the hero respawns at the bonfire. The quick buttons (`#hquick`) open any station without walking. The "Hub" setting (`ih23-hub`) brings back the old menu. Station names are placeholders until the lore bible.
- **Hub art (v0.27, rendering only):** each station keeps its v0.23 blockout in `st.old` and gets set-piece art in `st.art`; courtyard dressing lives in `hubArtG`. The "Hub art" setting (`HUBART`, `ih27-hubart`) switches between them via `applyHubArt`. Forge: hearth, chimney, anvil and hammer, weapon rack, quench barrel, anvil sparks. Gate: pillars with a pointed arch, two braziers (colliders tagged `art:1`, skipped with old art), and six lamps on the pillars, one per boss in `BOSSES` order, lit in the boss's colour once felled (`hubSigils`, called from `drawHubUI`). Shrine: stepped dais, hooded statue holding the orb, candles. Courtyard: outer ground, broken outer wall, rubble and weeds, drifting motes, a chapel facade behind the gate, a skyline and moon. The wall, skyline, windows, rubble and weeds are `InstancedMesh`es with `frustumCulled=false` (r149 culls instances by the base geometry's bounds). Animation runs in `hubArtTick`. The hub costs about 390 draw calls, in line with the fight arenas (320–380).
- **Weapon upgrades (v0.24, a gameplay change Alonzo asked for):** each weapon reforges +0 to +5 in the Armory's Weapon tab (`upgHTML`, the `#upg` button). Levels live in `SAVE.up[weaponId]`; tuning is `UPG` (+8% damage per level, costs 300/600/1000/1500/2200 echoes). Level N needs N different bosses felled (`felledN`: `SAVE.felled`, set in `win()`, plus older clears found in the best-times table), so the sixth level can't be bought by farming the first boss. Damage applies through `G.dm` in `start()`, the same path as the Whetstone blessing. The planned boss materials became this felled-bosses gate instead, to avoid a second currency.
- **Shrine levels and abilities (v0.25, a gameplay change Alonzo asked for):** the Shrine station opens `#shr` (`drawShrine`). Echoes buy levels 1–10 (`LVL`: cost 300+200×level, +3 max health each); the cap starts at 2 and rises 2 per boss felled (`lvlCap`). Levels 1, 4 and 7 open ability slots (`slotsN`); `SAVE.ab` holds equipped ids, `abOn()` the ones in open slots. `ABIL` lists eight perks and trade-offs (e.g. Glass edge: +15% damage, −20 max health). They apply in `start()` through `G.pwm/rlm/stm/cdm/dm`, `P.flasks`, `P.ic` and `P.max` (floored at 40). The Pilgrimage moved to a button inside the Shrine panel. With the hub off, the Shrine isn't reachable, but saved levels and abilities still apply. Ability names are placeholders.
- **Balance pass (v0.26):** a paper check (boss health to chew through ÷ punishment you can survive, per tier) showed a fully built character roughly halved every tier. Trimmed: weapon upgrades +6% a level (`UPG.dmg`), levels +2 health (`LVL.hp`), Iron skin +20. The Pilgrimage caps total damage at `PIL_DMG_CAP` (2×). The Boss gate has a **Purist** switch (`PUR`, stored as `ih26-pur`): Purist fights (never the Pilgrimage) skip upgrades, levels and abilities (`G.pur`), show "· Purist" on the intro card, and save best times under the usual key plus a `p` suffix. The numbers in the two entries above predate this pass.
- **Menu:** hub views `[data-view=home|fight|pil]` switched by `goView`, a Settings sheet `#sheet`, and boss cards in `#bosses [data-b]`. Tier cards `#tiers [data-t]` start a fight. Landscape phones get a left-panel menu.
- **Armory:** `#ar` / `openAr`. On landscape phones it splits: preview on the left, options on the right.
- **Cast lineup** (`openCast`): heroes or bosses, a Phase 2 toggle, and a Turn button that walks a boss through all 8 directions.

## Rules that have held so far
- Art passes are **rendering only**: combat, hitboxes, HP/poise, damage and timings stay unchanged unless Alonzo asks for a gameplay change.
- Keep old implementations behind toggles; revert by flipping the toggle, not by restoring a backup.
- Work in phases and show each one before continuing.
- No new lore in player-facing text until the lore bible is approved.

## Testing
- Syntax: extract the last `<script>` from `index.html` and run `node --check`.
- Smoke test: `python tests/smoke_fights.py` (Playwright with swiftshader WebGL; it serves `game/` on :8765). It must report no page errors.
- Check phone layouts at 844×390 and 740×360 (landscape) and 390×844 (portrait).
- WebGL can't use images opened from `file://`. Always test through a local server.

## Known issues / debts
- About 7MB of boss PNGs load before the first fight. Consider loading phase-2 sheets after the menu appears, or WebP.
- Heroes are chunkier, code-drawn pixel art and don't yet match the painted bosses. Planned: give the heroes the boss treatment (reference art → rig).
- The Demon King art is a placeholder and must be replaced with an original design before release.
- Only idle, move and flight rows have back (and, for the golems, side) views. Attack rows are front-only, so a boss facing sideways or away snaps to its front art when it swings. Bosses attack a lot at close range, which limits how often the side view shows.
- The painted bosses' "back" rows are the front art darkened, not true backs.
- Golem art: `python art/pipeline/golems.py` rebuilds the sheets into `art/out/`, but its attack swing streaks have drifted from the shipped ones. To add rows without touching shipped frames, run `art/pipeline/splice_side.py` afterwards: it copies only the new rows onto `game/*.png` and saves an exact-palette PNG like the originals. Python 3.12 with numpy and Pillow is installed on Alonzo's PC (`%LOCALAPPDATA%\Programs\Python\Python312\python.exe`; the bare `python` command is the Microsoft Store stub).
- One giant file: split into modules when moving to a build step, or port to Godot after the vertical slice.
