# The Pale Wraith: 3D model brief

## Status (2026-12-28)
**Approved by Alonzo ("Let's do the wraith")**, with the tomb lid and a limit of 75 Meshy credits. Spent so far: 53. Built in the Cast lineup in v1.70 (step 3); look approved ("Wraith looks good for now") and in her real fight since v1.71 (step 4). Left: remove the old sheets once he has fought her.
- Picture 1: `art/reference/wraith-picture-1.webp` (nano-banana-pro, 9 credits, Meshy task `01a2bb50-38b3-7033-a702-056dda46693e`). Awaiting review. Right build for a model: legs apart, arms clear, veil off the arms. On her own she covers 38% of today's sprite at phone size; with the lid, scythe and strips sketched in, about 88%. Claude's view: too calm and clean, reads as a marble statue. For a second picture: a hollow, cracked mask, a deeper veil, more ragged layers, a slight stoop, bigger hands.
- Alonzo's direction: "more hooded, almost feels like a monster nun and I'm here for it, she's gonna be like a ghosty ish figure so let's shoot for that".
- Picture 2: `art/reference/wraith-picture-2.webp` (9 credits, Meshy task `01a2bb5b-7c6f-7739-a4c6-5f8b7e9d75c5`): nun's hood and collar, cracked hollow-eyed bone mask, bare ribs, clawed hands. Approved by Alonzo: "Let's do it but let's give her a longer robe, other then that it's perfect". Meshy cut her off at the shins, so `wraith-picture-2-feet.webp` adds the feet from picture 1 (no credits); that is the one to turn into a model. With the lid, scythe and strips sketched in she covers about 80% of today's sprite. To handle in the build, no credits: darken the inside of the hood so the mask sinks into shadow; the hood's wide points sit just above the arms and need their own bones; claws may need thickening; the lower body fades to teal mist. The ribs already show, so phase 2 has to go further (light inside them, the cloth torn wide).
- **The longer robe:** full length, trailing behind her and thinning into teal mist. Built in code as overlapping ragged panels from the waist, over the model's own knee-length cloth, because cloth moulded into the model stretches with the legs. The model is therefore ordered with the short robe.
  Alonzo: "Make the robe more ragged". Sketch: `art/reference/wraith-robe-sketch.webp` (torn layers of uneven length, split hems, darker toward the bottom).
- Model: done (30 credits), Meshy task `01a2bb67-d5d2-76d4-b8e8-ad88bbf25f61`. Approved. Preview: `art/reference/wraith-3d-preview.jpg`; thinned for free to `art/models/wraith-150k.glb` and `wraith-20k.glb`. One solid piece, legs apart, arms clear; claws, mask and torn edges survive at 20,000 triangles. To fix in the build, no credits: the mask sits at the front edge of the hood, so pull the hood forward and darken inside it; she is thin from the side, so the long robe has to give her depth.
- Rig: done (5 credits), Meshy task `01a2bb73-2f46-76c0-b3de-1769ac16bf9e`. File: `art/models/wraith-rigged.glb` (the walk and run that came with it aren't kept, since she floats). 24 bones, no finger, jaw or cloth bones. Tested in five poses (rest, arms up, reach, swing, head bowed): elbows bend cleanly. The arms dragged the hood's points up like wings; tested fix for the build: near the upper arm, cloth further out than about 0.09 to 0.2 units from the arm's line gives 80% of its arm weight to the shoulder and spine, fading out past the elbow so the hands are never touched.

Chapter 3's main boss (Vale of the Dead). She is still a flat painted sprite, met right after the voxel Colossus. This changes how she looks. Her fight stays as it is.

## Who she is (lore bible, approved)
"She Who Promised. The Mother of Graves, keeper of the vale's rites. She sealed every grave on the night of the bargain, then her own. The grave did not keep her."

- Caspian: "She promised we would not die." And later: "She kept her promise. That was the cruel part."
- The Gravedigger: "'None shall need them,' she said. She was weeping."
- The game's own line: "Buried with her scythe."

So she should read as **a grieving holy woman who can't lie down**, not as a beast.

Alonzo's first notes (prompt pack) asked for "tattered burial shroud, hollow mask, scythe, lower body dissolving into mist", and later for her to be smaller: "gaunt and quick, not towering". This plan goes back to those.

## What's wrong today
- She is a shaggy black creature with a skull and a claw. Nothing says mother, priestess, burial or promise.
- She has no scythe, though the game says she was buried with it and calls her a reaper.
- She is called the Pale Wraith and is almost black.
- A dark, hunched shape in a shaggy mantle with long claws is now the Demon King, one chapter later.
- The project doesn't record where her painting came from. An original design settles that before release.

## The design
One line: **a gaunt mourning saint in a burial shroud, with the lid of her own tomb behind her head like a halo.**

- **Shape:** thin and narrow, the same size as today's sprite and no bigger. The Warden and the Colossus are wide, so she should be the first boss who looks light. She never touches the floor.
- **Shroud:** heavy, layered burial cloth, pale as bone, stiff with grave dirt, torn into long strips that trail behind her and thin out into mist near the floor.
- **Face:** a smooth, sorrowful burial mask under a long veil, with two lines of light running down it like tears.
- **Arms:** long and wrapped, with thin bone hands big enough to read on a phone.
- **Scythe:** taller than she is, with an old iron blade. It makes the swing of her swipe easy to see coming.

### Colour
Bone-pale cloth, blackened iron on the scythe and mask, and teal light only in the tears, the hands and the blade's edge. Teal is already her colour. Her arena is dark teal, so the pale cloth is what makes her stand out. The light stays small, because her ring attack is teal too. Attack warnings stay the only red.

### Phase 2
The shroud tears open over her ribs, teal light burns inside them, the tears run faster, and the tomb lid cracks in two and drifts apart behind her head.

### One detail that needs a yes: the tomb lid
A cracked, arched stone slab floats behind her head, with the King's wax seal still on it. From the front it looks like a saint's halo. It is the grave that didn't keep her. It gives her an outline no other boss has. It is new story, so it goes in only if Alonzo wants it.

The Gravedigger, in the same chapter, carries a coffin. The lid is stone, arched and behind her head, so they shouldn't look alike, but they get compared side by side. Without the lid she would have a tall ring of cold grave candles instead.

## The fight: no changes
Same moves, damage, timing and hit area. The model has to cover: swipe (often doubled), sinking and erupting, dash, grave hands, soul orbs, blink, ring, summoning shades, the ghostly crossings, stun and death.

What is new compared with the other bosses:
- **She floats,** so she has no walk. She drifts and leans, and the cloth trails behind.
- **She sinks into the ground and comes back up,** so the model has to pass through the floor cleanly. Her hunting shadow stays exactly as it is.
- **She fades** when she blinks. A see-through model can show its own insides, so she would break up into cubes instead.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body, mask, veil, arms, knee-length shroud | Meshy | needs a proper sculpt |
| Skeleton | Meshy's two-legged rig | worked for four bosses; it needs two legs to find |
| Scythe and tomb lid | Claude, in code | clean edges, and the lid has to crack |
| Long shroud strips, tears, teal light, fading | Claude, in code | they must move, and the strips hide her legs |
| All poses | Claude, in code | timed to the hits, as on the Colossus |

## The picture Meshy needs
> Full body character, a very tall thin gaunt woman, an undead mourning priestess, a smooth sorrowful pale burial mask with closed eyes, a long heavy veil over her head and shoulders, thick layered bone-white burial shroud wrapped around her body and ending in torn edges at the knees, dirt-stained hem, blackened iron clasps, very long arms wrapped in burial cloth held away from the body, large thin bony hands with thick separate fingers, two thin wrapped legs clearly separated, standing upright, front view, gothic, sorrowful. No weapon, no halo, no glow, no hair, no wings. Plain grey background, even lighting, no ground.

Check before making the model: legs apart, hands clear of the body, veil not joined to the arms, face readable at phone size, and about as tall as today's Wraith.

## Cost
Balance checked 2026-12-28: **3,220 credits.**

| Step | Credits | How sure |
|---|---|---|
| Picture | 9 | paid this for the last two bosses |
| Second picture, if the first misses | 9 | same; the Colossus took three |
| Textured model | 30 | paid this for the last two bosses |
| Two-legged rig | 5 | paid this for the last two bosses |
| **Expected** | **44 to 53** | |

**Limit: 75 credits in all.** Each step is shown before the next one is paid for. These are the prices already paid, not a new quote.

## Risks
- **Cloth is the hard part.** Meshy makes one solid piece, so cloth joined to the arms or legs stretches. The knee-length shroud and the strips made in code are there to avoid that.
- **Thin shapes break up in cubes.** Her hands and the scythe may need to be thicker than they look in the picture.
- **Too small a target:** she is narrower than today's sprite. If hits look like they land on air, the shroud gets wider. The hit area doesn't change.
- **Pale on pale:** her ring and soul orbs are light too. Judged in the arena before she goes into the fight.

## Loading
Her two sheets are 1.5 MB today. The other 3D bosses are 134 to 222 KB each, plus a small still as backup, so players would download over 1 MB less.

## Small things to fix along the way
- The boss tip calls her "he" ("When he sinks, keep moving"). It should say "she".
- Her statue in the Cast gallery painting is a knight with a sword. It won't match her. Repainting it would be a separate job.

## Order of work
1. Alonzo approves this brief and the tomb lid.
2. The picture, then the model, then the rig, each shown first.
3. Cast lineup with the voxel look and a small file. **Approval.**
4. Her real fight, tested in both layouts.
5. The old sheets are removed.
