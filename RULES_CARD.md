# Ironhollow — Rules card

Must-not-miss rules. Alonzo's standing decisions are quoted in his words, with the date.

## How we work
- Project memory lives in START_UP.md, CHANGELOG.md and this file. When they disagree with chat memory, the files win. (2026-12-17)
- "Run Start Up": read START_UP.md, this card and the newest CHANGELOG entries; flag open items or questions 7+ days old; show the 3 oldest open items and let Alonzo close, hand off or drop one; then report status, what's waiting on him, stale items and the proposed next step. (2026-12-17)
- "Exit" / "save progress": list what's still a guess, add a CHANGELOG entry (decisions quoted), rewrite START_UP.md, save and confirm, report in a few lines. (2026-12-17)
- CHANGELOG.md is append-only, newest on top. Never edit a past entry; correct it with a new one. (2026-12-17)
- If I break a rule, say so right away, fix it, and log it. Never fix it quietly. (2026-12-17)
- Keep sessions short: Exit and start fresh after a big batch of work or about 3 hours. (2026-12-17)
- Plain English. Lead with the answer, then the reasoning. (2026-12-17)
- Work in phases and show each one; approval before the next pass. "Approval before next pass." (2026-12-17)
- Claude may merge finished, tested work to `main` and update the artifact without asking: "U can merge it I'm not opposed, I'm just trying to make this more smooth for the both of us." (2026-12-17). Say what was merged and updated in the report. The artifact is also open to invited guests outside his organization.
- Session length: "Let's finish this session and once I reach my limit then after that we will hit the exit and restart" (2026-12-17). Keep going in this session until Alonzo's limit, then Exit.
- Be a co-developer: "if I miss something or you have an idea you'd like to add let's do it" (2026-12-17). Aim high, iterate: "perfection isn't the goal just yet, but I do want us to work at this with the highest level of development in mind" (2026-12-17).

## Game direction
- Design pillars: check every pass against the keywords in CLAUDE.md, "Design pillars". A change that fights one gets flagged before building. (Alonzo, 2026-12-27)
- Hub: "the table needs to be a table as well as I the chairs need to feel like chairs rather then just being an image" (2026-12-17).
- Hub feel: "I'm ok with it looking a bit more arcade like to bring life to the room ... it needs to breathe and I don't want to just run onto tables or have a weird cut off" (2026-12-17).
- Rooms: "the shrine and the cast line up needs to be designed in the same type of architecture that the hall is in, I love the idea of it being like a mini church. Forge needs more life as well." (2026-12-17)
- Music: made in code. The hub theme "kinda gives a lofi vibe" (liked); "Definitely needs a cathedral vibe for the shrine and more of a blacksmith sounds in the forge" (2026-12-17).
- Look: 2D / HD-2D pixel art; 3D is retired ("i think we can scratch the 3d idea, i like this 2d/2d.5 vibe more", 2026-12-15).
- The Kite Knight's look is "Voxel with scanlines" (Alonzo, 2026-12-27), the Warden's ("Approve the Warden", 2026-12-27), the Oath's ("Approve the Oath", 2026-12-27) and the Gravedigger's ("Approve the Gravedigger", 2026-12-27). Any new 3D boss gets it in the Cast lineup first, for approval.
- Story text must follow the approved lore bible (`docs/LORE-BIBLE.md`, approved 2026-12-16).
- Combat readability (§36 pass 2): the phase-2 crimson in arenas and the bleed weapons' red trails stay, as exceptions to "only telegraphs are saturated red": "Keep the phase 2 crimson and bleed trails" (2026-12-17).
- Combat readability (§36 pass 2): the red damage numbers the hero takes stay red: "Keep them red" (2026-12-17).
- The First Smith's Eclipse Edge hand-over lines ("Your Warden went dark. I kept what was left of its light." / "Here. An edge that remembers the eclipse.") are approved: "Lines are fine" (2026-12-17).
- The First Smith's hand-over lines for the Pale Needle, Slag Cleaver and Widow's Kiss (`SMITH_GIVE`) are approved (Alonzo, 2026-12-17: "Lines are fine"). Don't reword them.
- Caspian is a man. His first armoured gatekeeper concept reading as a woman was a mistake (Alonzo, 2026-12-18); the corrected concept (cracked half-mask, short white hair) is the one in `art/reference/gatekeepers/`.
- The six knight omen lines (v1.00) are approved as written (Alonzo, 2026-12-18: "Perfect").
- The boss bar shows the foe's role, not the difficulty (Alonzo, 2026-12-18).
- The Hollow Warden's 3D design is `art/reference/voxel/warden-3d-model-source.webp` (spire crown, pillar fist, eclipse core); the voxel Warden concept is style only (2026-12-20).
- The Oath Unbroken's 3D design is `art/reference/voxel/vael-voxel-concept.webp`, in black and gold (Alonzo, 2026-12-20). Brief: `docs/OATH-3D-DESIGN.md`.
- Souls stay silent when the hero sits by the fire; v0.61's "no new dialogue" stands: "Keep them silent" (2026-12-17).
- The First Smith is the Forgemaster's teacher (added to the lore bible), and his Branna line plays once her gatekeeper is beaten: "yes to all 3 questions" (2026-12-17).
- Currency is "embers" ("Rename to embers", 2026-12-16).

## Build rules (from CLAUDE.md)
- Art passes are rendering only: combat, hitboxes, HP, damage and timings stay unchanged unless Alonzo asks for a gameplay change.
- Keep old implementations behind toggles; revert by flipping the toggle.
- Test through the local server at 844×390 and 390×844, with no console errors.
- Reference images are style direction only: draw original designs, never copy another game's assets.
