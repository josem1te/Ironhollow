# First tasks for Claude Code (from Alonzo's phone playtest, Dec 15, 2026)

Source: a screen recording of v0.20 on his iPhone, played inside the Claude app in portrait and landscape, fighting the Crimson Seraph (as Ashka) and the Storm Wyrm (as Vael), plus the menus and armory. Tasks 9–11 come from a review pass on desktop at phone sizes.

## Before task 1
This folder is not a git repository yet. Run `git init` and make a first commit of everything as it is, so every task below can be undone on its own.

Do these in order, one commit each. After each task, run the checks in CLAUDE.md, then move on.

## 1. Sound can play with the iPhone on silent (opt-in)
The recording has no audio at all, while YouTube clips recorded the same way do. His phone was on silent. iOS mutes Web Audio when the ringer switch is off.
- Add a Settings toggle, "Play sound on silent mode", default **off**. Most iOS games follow the silent switch, and a game that suddenly plays out loud on a bus is worse than one that stays quiet.
- When the toggle is on: in `au()` (the AudioContext setup), set `navigator.audioSession.type = 'playback'` when `navigator.audioSession` exists (newer Safari).
- Fallback when it's on and `navigator.audioSession` is missing: on the first user tap, start a looping, silent `<audio>` element (a tiny data-URI WAV). That moves iOS into playback mode, so Web Audio is heard.
- Known side effects of playback mode, so label the setting honestly ("Plays through silent mode; pauses other music"): it stops the player's music apps, such as Spotify, and the silent loop can show a "Now Playing" control on the lock screen.
- When the toggle is turned off, undo both: set the audio session back to `'auto'` and stop the silent loop.
- Check: Claude Code cannot test this. It needs Alonzo's iPhone. Leave a note in the commit message listing what he should check: with the ringer off and the toggle on, sounds play after the first tap; with the toggle off, silent mode mutes as before.

## 2. ~~Camera keeps the boss on screen~~ Done in v0.21 (`camFit`, `bossArrow`; see CLAUDE.md). Still check on Alonzo's phone.
In portrait the boss spends much of the fight half off-screen. In landscape (844×390) the boss's head sits under the boss HP bar. Right now the camera targets roughly 82% player and 18% boss (`camT` in `updateCam`, the `else if(G&&G.run)` branch).
- Frame both actors: aim at a weighted midpoint, and pull the camera back as the hero–boss distance grows, more so in portrait (narrow horizontal view).
- Leave room at the top of the screen for the HUD, so the boss is never drawn under the HP bar.
- Ease every change. No snapping. Keep the existing cinematic midpoint (`G.cine`) and the existing extra pull-back for the Dragon and for flying bosses.
- Cap the zoom-out so the hero never gets tiny. If the boss is very far away, an off-screen pointer arrow at the screen edge is better than zooming out forever.
- Check: in both 390×844 portrait and 844×390 landscape, the boss stays at least mostly visible and clear of the HUD through a full Seraph fight, including her flights.

## 3. ~~Hero is always findable~~ Done in v0.21 (`heroFind`; see CLAUDE.md). Still check on Alonzo's phone.
Ashka and Vael are small and dark against the floors, and vanish under the Wyrm or inside red telegraphs.
- When the hero sprite is behind a boss sprite, draw a soft silhouette or outline of the hero on top, in the hero's accent color.
  - "Behind" means: the two sprites' screen-space boxes overlap and the boss is closer to the camera. Keep it that simple; no per-pixel tests.
- Add a faint ground ring under the hero in that accent color, drawn under telegraphs so it never hides them.
- Telegraphs must still draw above everything else (renderOrder 19–20 rule).

## 4. ~~Boss hit flash: tint, not ghost~~ Done in v0.33
On a hit, the boss shader's flash uniform is set to `.65` (`BSU.flash.value=run&&b.flash>0?.65:0`), which mixes the whole sprite toward white, so the Seraph and Wyrm look like pale ghosts.
- Replace it with a short (about 60–80 ms) brighten, or a warm/white tint biased toward the sprite's edges. Stay well below a full white mix.
- Keep the stagger and freeze tints as they are.

## 5. ~~Tone down full-screen flashes~~ Done in v0.31
`flash()` is capped, the Wyrm's lightning brightens the scene about half as much, and Settings has "Reduce flashing". Check on the phone.
A lightning flash washed the whole screen white during the Wyrm fight. Big point-light flashes (`flash(..., 8–12, ...)`) blow out through the posterize pass.
- Cap the intensity of these flashes, or clamp scene brightness during them.
- Add a "Reduce flashing" setting that softens all flashes further. Full-screen flashes are a photosensitivity risk.

## 6. ~~Bug: unrounded heal numbers~~ Done in v0.31
The heal is already `Math.round`ed, and `num()` now rounds any decimal it is given.
"+2.533333333399999956" appeared over the hero. That's the rally heal in `hitBoss` (`const hv=Math.min(P.rally, ...)`). Rally and HP can be fractional.
- Work in whole numbers (`Math.floor` on `hv`) and round anything passed to `num()`.
- A leftover rally pool under 1 that never drains is fine. Don't restructure rally to fix it.

## 7. ~~Remove the debug button from the fight HUD~~ Done in v0.21
3D was dropped, so `#vtog`, the T key and the 2D/3D settings were removed outright. Skip this task.

## 8. ~~Stormcrown floor clutter~~ Done in v0.39: the gothic Stormcrown keeps all wreckage off the fighting floor (the classic look, behind the Arena look toggle, still has it).
In the Stormcrown arena, 14 untextured fallen columns are scattered across the floor (the loop that places `CylinderGeometry(.5,.55,2.5,10)` rotated flat). They read as obstacles but aren't solid, and they clash with the pixel art.
- Remove them from the fighting area for now. Phase 3 dresses this arena properly.

## 9. ~~Boss intro card overlaps the combat buttons~~ Done in v0.21: combat buttons are hidden until the intro ends.
During a boss entrance, the big boss name, arena name and quote sit under the Parry, Wall and Spin buttons (seen at 844×390).
- Hide the combat buttons until the intro ends (or the player taps to skip), or move the card above them. Either is fine; pick whichever looks cleaner at all three test sizes.

## 10. ~~Tutorial tip covers where attacks land~~ Done in v0.21: in landscape the tip sits under the boss bar, and it leaves on the first attack, dodge or parry.
The tip box ("Raise a wall in his charge path…") sits at the bottom middle of the screen, which is where many telegraphs land.
- Move it higher (under the HP bars), and fade it out after a few seconds or on the player's next action.

## 11. ~~Offline fallback for three.js~~ Done in v0.57: a fallback script loads `vendor/three.min.js` when the CDN fails, and the smoke test blocks the CDN on every run to check it.
The README says `vendor/three.min.js` is there for offline play, but `index.html` only loads three.js from the CDN. With no connection the game is a black screen.
- Right after the CDN `<script>`, add a fallback that loads `vendor/three.min.js` when `window.THREE` is missing, e.g. `<script>window.THREE||document.write('<script src="vendor/three.min.js"><\/script>')</script>`.
- Check: block the CDN (or go offline) and the game still loads.

## Open question (not a task)
The boss intro quotes (`BLORE` in `index.html`) are player-facing lore, which conflicts with the "no new lore until the lore bible is approved" rule. For now they stay as **placeholders**: don't edit or add to them. The lore bible will either adopt them or replace them.

## Then
The game-feel pass on Vael (prompt pack §4), as listed in docs/ROADMAP.md. Ask Alonzo for a fresh phone recording after tasks 1–11, so the feel pass starts from a clean read.
