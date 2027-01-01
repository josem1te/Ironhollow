# Integration backlog (§51)

**Update v2.62 (2027-01-01):** Alonzo approved the next three slices and agreed to stay away from the conflicts for now. Falling fire (3) is live. The hush with the two stray reds (5) and one attack name plus one phase-two name (1) are built on the Demon King as Developer mode tests. The table below is the v2.61 check.

Checked against the build at v2.61, 2027-01-01. **A document only: nothing here is approved to build.** One pass at a time, proof first, Alonzo's approval before rollout.

How it was checked: by reading and searching the code and the repo's documents, not by playing each system again. "Not found" means a search of `game/index.html` turned up nothing. Line numbers are for `game/index.html` at v2.61 and will drift, so search for the names.

**Landed** = players have it. **Partial** = some of it is there. **Not started** = nothing found.

## Summary

| # | Item | Status | Smallest proof slice | Waits on |
|---|---|---|---|---|
| 1 | Epithets, named attacks, phase names (§48e) | Partial | One named attack and one phase-two name, on the Demon King | The names (Alonzo) |
| 2 | Arenas (§47) | Partial | One entry view, in one arena | The §47 brief, which is not in the repo |
| 3 | Living world (§48) | Partial | Falling fire in Stormcrown, already built | Alonzo's yes |
| 4 | Anti-clunk (§49) | Landed, one rule differs | None needed | Decision on "featureless mask" |
| 5 | Hit feel (§41) | Partial | Half a second of silence before phase two, one boss | The §41 brief, not in the repo |
| 6 | Soul release | Partial | One boss breaks into his own cubes in the redemption scene | Nothing |
| 7 | Redeemed-soul blessings | Partial | Rewrite the six armor perks as verse, plain effect underneath | Text approval, and conflict C1 |
| 8 | Material tiers (§29) | Partial | One Vael weapon that looks different at +5 | Material names (Alonzo) |
| 9 | Graphics (§45) | Partial | Light edge on one iron boss, in the lineup | The §45 audit, still waiting for his go |
| 10 | Glyph mode | Not started | One Shrine vision as a still | Tier 1 |
| 11 | Tilt-shift in the hub | Not started | Great Hall, one before and after picture | Tier 1 |
| 12 | Ballista | Not started | The Forge toy, no fight | Tier 1 |
| 13 | Horde mode, number juice | Numbers landed, mode not started | None yet | Tier 1 |
| 14 | Open world, mount | Not started | None | 60-day decision |
| 15 | PvP, ghost duels | Not started | None | 60-day decision |

## Tier 1

### 1. Epithets, named attacks, phase names: partial. Pass §48e
- **Landed:** the title card shows name, epithet, arena and a lore line (`#intro`, line 378; filled at 5618). All six bosses, the Oath, the Hart and the six knights have approved epithets (`STORY.title`, `STORY.epi`, 8564). The journal shows them too (8453 to 8456).
- **Not found:** attack callouts on first use, a phase-two name (phase two only shows "rages. Phase two.", `phase2()`, 7150), and a separate true name after redemption. The redemption screen and journal use the fallen name (8122, 8455).
- **Close to it:** `tipOnce` shows a one-time hint for some moves, and `HITN` (6741) holds plain attack names for the death recap.
- **Flag:** the "Classic toggle" that should hide callouts only changes the arena look (`ARENA_ART`, 1282; button at 5714). Callouts need their own switch.

### 2. Arenas: partial. Pass §47
| Part | Status | Where |
|---|---|---|
| Chains that react, chain swing | Landed | `CHN`, 7828, in the Eclipse Cathedral |
| Chain-bridge arena | Not started | The bridges that exist are stone |
| Trees as breakable cover that blocks sight, mist | Landed | `TREES`, `FOREST` (1989), the Hart's fight |
| Stone pillar forest | Not started | |
| Burning village | Not started | Lantern Street is a town lit by lamps, not burning |
| Falling off the edge is death | Landed | Arenas with open edges and pits; clouds below in the Cathedral and the Oath's sky arena |
| Carried lantern shapes the darkness | Not started | Dain's lantern is his accent, not a light the player relies on |
| A different place per chapter | Landed | `ARENAS`, `build2` |
| Entry view with a giant creature in the sky | Not started | The title card comes straight up |

- **Flag:** a shrinking circle of light fights the phone-readable pillar. If tried, red warnings must stay visible outside the light.

### 3. Living world: partial. Pass §48
- **Landed:** breakable pews (`PEWS`, 7908), chains (`CHN`), trees that break and fall, deep water that slows (`DEEP`, 1995), layered lava (`LAV`, 6167), the storm (`STORM`, 7959), floors that fall away in the Oath's phase two (`skyFall`, 1840).
- **Built, Developer mode only:** falling fire in Stormcrown (`FFIRE`, 8058, `live:false`).
- **Not started:** the fight moving to another arena at phase two, shatter-into-rubble death for the live Colossus (he plays a death clip, `c3Pick`, 4709), fire that spreads across terrain, waves before the boss, climbing a giant, rust as a material.
- **Flags:** waves and climbing both change how a fight plays, so each needs its own brief. Climbing is a new movement system and the largest single item in Tier 1. Moving arenas mid-fight runs into the rule against building anything mid-fight, so both arenas must be ready beforehand.

### 4. Anti-clunk: landed. Pass §49a
- The character style is live for the whole cast since v2.44 (`STY`, 4555; `docs/CHARACTER-STYLE.md`): one accent each, outline, silhouette and grayscale checks.
- **Flag:** "featureless mask" and "tattered silhouette" for every character are not what was approved. The Demon King, Wyrm, Hart, Slag Hound and the skeleton Squire have faces by design. Recommendation: keep them, and use the mask rule only for new characters it suits.

### 5. Hit feel: partial. Pass §41
- **Landed:** hit-stop, shake, slow motion, heavy-hit marks (`BH`, `bhCut`, 6126).
- **Not found:** a silence before phase two or before redemption. Phase two starts on a roar (7150) and the music rises (1043).
- **Not checked:** whether each swing's drawn arc matches what it hits. That needs measuring, weapon by weapon.
- **Flag, red that isn't danger:** the visceral hit flashes and bursts red (6593), and the phase-two shockwave is red for every boss but the Demon King though it does no damage itself (7150). `CLAUDE.md` lists the kept exceptions, and these two are not on it. Small looks-only fix, best done with this pass.

### 6. Soul release: partial. Pass §41 or its own
- **Landed:** the redemption scene (`redeemScene`, `redTick`, 8123): a beam, the body fading, a soul rising with sparks. Redeemed souls then appear in the hub.
- **Not started:** the body breaking into particles, the true self forming in the hub, a phase-two dissolve.
- **Note:** cheap to try. Most bosses are already made of cubes that could lift away.

### 7. Redeemed-soul blessings: partial. Own pass
- **Landed:** inheritance, armor or weapon, from each knight (`inhTake`, 8168), each armor with a perk (523 to 528, applied at 5611). Conditional weapon triggers exist, such as Riposte edge after a parry (`WABIL`, 444). Blessings exist inside the Pilgrimage.
- **Not started:** equipping several at once, combinations, triggers based on position, perk text as verse.
- **Flag:** see C1.

### 8. Material tiers: partial. Pass §29
- **Landed:** weapons reforge from +0 to +5 (`UPG`, 420); looks are separate from stats for helms, capes and colors. The lineup can turn a character (`castTurn`, 5406).
- **Not started:** a look that changes with the level, named materials, a turning showcase in the Armory, labels on dropped loot.
- **Flags:** inherited armors are colors that carry perks, so "looks separate from stats" is not fully true today. Nothing drops on the ground: inheritance is a choice made with the freed knight, and a label on loot would weaken that moment. Recommendation: skip the labels.

### 9. Graphics: partial. Pass §45
- **Landed:** distance fog, instanced cubes, rubble and stone, worn and cracked stone (`LAYERS`, 1649), light shafts and dust in the hub and arenas (1366, 2266, 2733), a tinted edge light on sprites (`SPRU`, 5159).
- **Not started:** edge light that follows the iron on the 3D bosses, stained-glass patterns thrown on the floor, tone mapping (never set on the renderer, 767).
- **Flag:** tone mapping shifts every color at once, telegraph red and the approved cast included. Recommendation: last, or never.

## Tier 2, after the Tier 1 proofs
- **10. Glyph mode: not started.** Hebrew letterforms would bring a real sacred script into a world with its own lore. That is a lore decision for Alonzo. An invented Ironhollow script avoids the question.
- **11. Tilt-shift: not started.** The hub rooms are paintings, so a blur has little depth to work with. The courtyard is real 3D and the better test.
- **12. Ballista: not started.** Needs its own gameplay brief.
- **13. Horde mode: not started.** Nearest things: the Demon King's hounds and the Wraith's shades (`spawnMin`, 7315, at most four at once) and the Pilgrimage. **Damage numbers: landed** (`num`, 6150, with a switch to hide them).

## Tier 3, behind the 60-day decision
- **14. Open world and mount: not started.** `CLAUDE.md` lists open world under "never", so choosing it means changing a pillar first. The Slag Hound is a side boss; a redeemed version of him would be new story and needs approval.
- **15. PvP and ghost duels: not started.** Echoes already record a player's attempt and replay it as an ally (`ecTick`, 7259), a useful start for ghost duels. `CLAUDE.md` lists multiplayer under "never", so the same applies.

## Conflicts with the build or the pillars
- **C1. Collect and combine blessings (7)** works against "inheritance (armor OR weapon)". The choice matters because you give something up.
- **C2. Stamina is on the anti-list, but the game already has it** (`G.stm`, "Stamina recovers 15% faster", 525). Read the rule as "no more stamina systems", or reword it.
- **C3. Missing briefs:** §29, §41, §45 and §47 are not in the repo as documents. §48 is (`docs/48-LIVING-WORLD.md`), and so is §49a's result.
- **C4. The great bell:** §48 asks for it to ring from slams and passing. It must never ring before the secret ending. That rule wins.
- **C5. Waves, climbing, ballista (3, 12)** change gameplay, while the backlog says to preserve combat. Each needs its own approved brief.
- **C6. Red that isn't danger (5)**, as listed above.

## Anti-list (kept as written)
- Multicolor energy arcs or effects; red glowing boss weapons; red blood competing with telegraph red.
- Generic knight, bright saturated or sun-dappled palettes, smooth-and-clean rendering.
- Camera work or effect density that hides telegraphs; telemetry or code overlays in gameplay.
- MMO scope, every-animal mounts, real-time PvP netcode, crafting, stamina or open-world systems before their gates.
- Copying names or designs from source games. Ironhollow's own lore governs.

## Recommended next three slices, in order
1. **Falling fire live in Stormcrown (item 3).** Already built. Needs a try against the Wyrm's longer fight, then a yes.
2. **The hush, plus the two stray reds (item 5).** Half a second of silence before phase two, on one boss first. Looks and sound only: it fits inside the 1.4-second pause the bosses already take there, so no timing changes.
3. **One named attack and one phase-two name (item 1),** on the Demon King. Interface only. Needs Alonzo's names.

Not started, by instruction.
