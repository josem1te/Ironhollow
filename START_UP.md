# Ironhollow — Start Up

Last updated: 2026-12-17 (Exit)

## Waiting on me (Alonzo)
- Push `main` to GitHub in GitHub Desktop: Alonzo pushed up to v0.72b on 2026-12-17; GitHub has everything up to the v0.82 smith-lines note; GitHub has everything up to v1.10 (pushed 2026-12-18); GitHub has v1.11; GitHub has everything up to the Pages front page (863af98). Installing needs the game hosted as its own site: GitHub Pages from `main` / root, at https://josem1te.github.io/Ironhollow/ (the root index.html forwards to game/). Live since 2026-12-19; each push redeploys in about a minute. (updated 2026-12-17)
- Play v0.69 with sound on the phone and say what to change: any boss fight into phase 2 and to the end (all six arenas are alive now), the Shrine organ, the Forge's anvil song, and the Armory. A screen recording with sound helps most. (added 2026-12-17)
- Optional: concept art of an arena painted from the fight camera's angle, for arena pass 2. (added 2026-12-17)
- Play the Kite Knight's fight (v1.31) on the phone: is it fair, and easy to see? (added 2026-12-27)
- Decide how the design pillars apply to what already exists: stamina is already in the game (dodges, walls), and the live 3D bosses are smooth, have no scanlines and skipped the Cast lineup. (asked 2026-12-27)
- Approve, change or drop the voxel look on the Kite Knight (v1.32, Cast lineup). (asked 2026-12-27)
- Concept art or models for the Slag Hound and Kite Knight side bosses (needed for 2 of the 7 memory fragments and the Last Bell ending). (added 2026-12-16)
- Mage outfit designs (front, and back if possible) for Isolde and Ashka. (added 2026-12-16)
- Side and back reference art for the Seraph, Wraith, Demon King and Wyrm. (added 2026-12-16)
- An original Demon King concept to replace the placeholder art (release blocker). (added 2026-12-15)
- Decide: should the Bone and Gilded colours recolour Vael's whole armour, or only cape and trim? (asked 2026-12-16)
- Decide: earn cosmetics from bosses instead of buying them (apparel is free to wear for now)? (asked 2026-12-16)
- Check sound with the iPhone on silent (FIRST-TASKS task 1, only testable on your phone). (added 2026-12-15)

## Current status
- Version v1.30 on `main` (2026-12-27: the Developer mode button at the top of Settings opens every fight as practice; turn it off for release with `DEV.ok=false`. v1.27: the Gravedigger uses Alonzo's clips and is on the map as chapter 3's side path; Alonzo approved his fight. GitHub has v1.26. v1.25: every hero's big hits light the arena. Vael's are accepted for now; Wren's, Isolde's and Ashka's await Alonzo's phone check. Before that, 2026-12-20: the Warden and the Oath Unbroken are Alonzo's Meshy models drawn as real 3D in fights; see CHANGELOG for the passes.)
- Arenas: pass 1 (life and fight reactions, no new art) is done for all six. Pass 2 would use Alonzo's painted arena art.
- Sound: each painted room has its own background sound (v0.64). Music is made in code (v0.65–v0.66): a lofi-feeling hub theme in the Hall and Armory, a cathedral organ in the Shrine, a blacksmith's anvil song in the Forge (sparks on the beat), and a theme per boss that builds in phase 2.
- Painted, living rooms: Great Hall (solid table and chairs, souls seated round the fire), Armory (glinting racks, glowing dais, ember-lit visors), Shrine (the Watcher angel), Forge (heartbeat furnace, bellows, ghost hammer)., Cast gallery (v1.06: one statue per main boss under a dust sheet until it is beaten). Every hub room is now painted.

## Next steps (Claude's recommendation; Alonzo to confirm)
1. Tune the living arenas from what Alonzo sees on the phone; then arena pass 2 if he paints arena art. (added 2026-12-17)
2. Music pass 2 from what Alonzo hears: balance, instruments, the boss themes. (added 2026-12-17)
3. Cast gallery: done in v1.06. Later: portraits with following eyes and breathing sheets (§31), statues for the gatekeepers and side bosses. (updated 2026-12-18)

## Open items
- Unverified from v0.72: the new swing on the phone (wind-up, lean and squash, the hammer landing on the anvil in time with the song) and v0.72b's relight (rim strength, how dark his far side gets). (added 2026-12-17)
- Unverified from v0.68–v0.69: the living arenas on the phone (how much shows from the fight camera, the Wyrm's phase-2 lightning rate, Lantern Street's dark windows). (added 2026-12-17)
- Unverified: the boss themes and the Shrine organ haven't been heard (Alonzo heard and liked the hub theme; he heard the Forge song and v0.70 made it deeper and slower, not yet heard). (added 2026-12-17)
- Unverified from v0.67: the Armory's layers on the phone (how strong the visor glow and blade glints should be). (added 2026-12-17)
- Unverified from v0.64: the seated souls and portrait framing on the phone; the hero is bigger in portrait in the Shrine, Forge and Armory than in the Hall. (added 2026-12-17)
- Unverified from v0.63: walking out of the Shrine door, the Branna-redeemed hammer. (added 2026-12-17)
- The fight smoke test can't run on this PC (Playwright not installed); node isn't installed for the syntax check either. (added 2026-12-17)
- Small inpainting smudges where the knights were removed (Shrine altar corner, Forge floor). (added 2026-12-17)
- Offline fallback for three.js (FIRST-TASKS task 11). (added 2026-12-15)
- Story: opening panels, and the world after an ending. (added 2026-12-16)
- About 7MB of boss images load before the first fight. (added 2026-12-15)
- Heroes are chunkier code-drawn art and don't match the painted bosses. (added 2026-12-15)
