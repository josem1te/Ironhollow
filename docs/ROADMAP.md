# Ironhollow roadmap (Dec 15, 2026)

## The goal
Ship a mobile game people haven't seen before: throwback dark pixel art and Souls difficulty, made new by two hooks.

1. **Shape the battlefield.** Earth walls are the start.
   - Walls stop charges, bounce projectiles back, and shatter into shrapnel.
   - Bosses answer them: the Colossus melts them, the Wraith phases through them, the Demon King rips one out and throws it.
   - Each hero builds differently: Vael raises stone, Isolde ice, Ashka burning barricades, Wren lightning rods, and a future air hero updrafts.
   - **2026-12-28, proposed change:** any hero can walk any building path (earth, fire, ice) instead of one element per hero. See `docs/BUILDING-PATHS-BRIEF.md`, waiting for approval.
   - Later: **layered arenas** with stairs summoned from the ground. Prototype this in one arena first (Stormcrown), because height is hard to read from an isometric camera on a phone.
2. **Echoes of your deaths.**
   - After you die, your last attempt walks into the next one as a ghost: it replays what you did, fights beside you, draws aggro, then fades.
   - It's weaker or absent on harder tiers.
   - This is also the heart of the story: Ironhollow is where knights keep dying.

Phase-change idea (from studying Godrick and the Spurned Progeny):
- At a boss's phase 2 or second death, **the arena floor breaks and you fall to a lower layer**, and the fight continues there. Examples: the Demon King's street cracks into molten tunnels; the Warden's cathedral floor drops into the crypt.
- This uses the layered-arena idea as the phase change. Keep it short, and skippable on retries.

Also agreed:
- **A second death phase for 2–3 bosses, not all of them**, so it stays a shock. Candidates are the Wraith and the Demon King.
- **A fifth hero with air bending**, later.

## Order of work (vertical slice first)
0. **Playtest fixes** in docs/FIRST-TASKS.md: sound on silent mode, camera framing, hero visibility, hit flash, flash safety, heal-number bug, debug button, Stormcrown clutter, intro-card overlap, tutorial-tip placement, offline three.js fallback.
1. **Game-feel pass on Vael** (prompt pack §4): input buffer, hitstop, lunges, dodge cancels, with all values in one config block.
   - Inputs needed: Alonzo's phone screen recordings and reference clips of combat that feels right.
2. **Wall hook v2** on Vael plus two bosses.
3. **Lore bible** (§12): writing only, 1–2 pages, for approval. Build it around the echoes idea, and decide who the Demon King really is.
4. **Vertical slice:** one hero, two bosses and one fully dressed arena (Phase 3 style) at release quality, put in front of five real players.
5. Echo ghost, second death phases, the rest of the arenas, story delivery (intro cards, item lore, death screen), then the remaining heroes and bosses.
6. Decide the engine for release: wrap this web build (fastest) or port to Godot (better long-term). Decide after the slice.

## Status of the original prompt pack (docs/prompt-pack-original.md)
| Section | Status |
|---|---|
| §1–3, §6, §9–10 phases 1–2 (sprites, heroes, bosses) | Done. Bosses since rebuilt from reference art. |
| §5 flight | Done (Wyrm and Seraph). |
| §7–8 3D Vael route | **Dropped (v0.21).** Alonzo prefers the 2D / HD-2D look. Toggles removed; dead code goes when the file is split. |
| §11 telegraphs, preload, Wyrm/Seraph | Done. |
| §13 Demon King, back views, Wraith 75%, landscape menus | Done (v0.20). |
| §14 parry + riposte | Mostly exists already (parry, visceral). Review, don't rebuild. |
| §15 phase-2 transformations | Exists (phase-2 sheets and forms). Extend rather than rebuild. |
| §16 hub/currency | **Hub v1 built (v0.23):** walkable courtyard with Forge, Boss gate and Shrine; death returns you to the bonfire. Echoes stay the only currency. **Weapon upgrades built (v0.24):** +0 to +5 at the Forge, +8% damage a level, echoes plus N different bosses felled for level N. **Shrine levels built (v0.25):** levels 1–10 for echoes (+3 max health each, cap rises with bosses felled), three ability slots from eight perks and trade-offs. **Balance pass (v0.26):** weapon upgrades trimmed to +6% a level, levels to +2 health, Iron skin to +20; Pilgrimage damage capped at 2×; Purist switch on the Boss gate. Still to do: playtest a maxed save at Hollow on the phone. **Hub art first pass (v0.27):** forge, gate (boss lamps), shrine statue, courtyard dressing and skyline. It carries no lore yet; dress it to match once the lore bible is written. **Castle hall (v0.28):** the hub is now the inside of a gothic hall (cutaway: back walls, columns, banners, lancet windows, fireplace in place of the bonfire), with a war table in the middle that replaces the Boss gate; the courtyard and the blockout stay selectable ("Hub look"). A knight works the anvil at the Forge and a mage stands by the Shrine (no names or dialogue yet). **Trial fights (v0.28):** any locked Armory item can be tried in a fight that gives and costs nothing. Saves are browser-only: cloud saves before release. |
| v0.28 weapons and Wyrm | **Bloodletter** (Vael) and **Twin fangs** (Wren, turns her attacks to melee) build bleed on their own. Wyrm fire now leaves from its mouth and burns as flames, not lava. The Wyrm has a back-view stand-in (two wings spread, head hidden); real back art for the four painted bosses still needs reference images. |
| §17 sound | Exists (Web Audio). Polish later. |
| §18 haptics/grades/boss rush | Boss rush = **Pilgrimage, already built**. Haptics and grades are still to do. |
| §12 story | Lore bible next. Trim delivery to intro cards, item lore and death screen for launch; the journal, NPC echoes and opening cinematic come after launch. |
| §10 phase 3 (six worlds) | After the lore bible, one arena at a time. |
| §4 game feel | **Moved up to next.** |

## Before release
- Replace the placeholder Demon King with an original design. Done (v1.53).
- Confirm ownership or licensing of every piece of art.
- Bring the hero art up to the bosses' level.
- Cut the load size (about 7MB of boss sheets today).
