# The Crimson Seraph: 3D model brief

## Status (2026-12-28)
**Approved by Alonzo ("Approve with the stain")**, with the crimson detail in her story and a limit of 75 Meshy credits. Spent so far: 53. Sketch: `art/reference/seraph-recolour-sketch.webp` (his approved concept, recoloured for free, and the same colours in her real fight).
- Picture 1: `art/reference/seraph-picture-1.webp` (nano-banana-pro, 9 credits, Meshy task `01a2be32-cd81-7232-945f-1601bf07f895`). Awaiting review. Right build for a model: legs apart, arms and hands clear, nothing on her back. Claude's view: she reads as an ordinary knight (one of the project's "never" words): bat-like helm crests look demonic, shoulders and waist are too broad, and little of it says cathedral or angel. For a second picture: slimmer and taller, a pointed helm like the concept's, iron feathers on the shoulders and skirt, cathedral tracery, more gold edging.
- Picture 2: `art/reference/seraph-picture-2.webp` (9 credits, Meshy task `01a2be3d-a82d-7109-8fc6-e728acc2bd63`), asked for by Alonzo ("Try a second picture"): slim, iron feathers on shoulders, collar and skirt, a cathedral window carved in the breastplate, a pointed visored helm. The helm came out too tall, so `seraph-picture-2-helm.webp` shortens it (free edit); that is the one to turn into a model. Awaiting review. To handle in the build, no credits: the two thin feathers on the helm are uneven and may not survive (redo or drop them); her legs are close together and the skirt hangs to the knees, so its cloth weights need checking against the legs, though in fights ribbons hide most of it.
- Picture 2 approved ("Make the model").
- Model: done (30 credits), Meshy task `01a2be40-a706-7413-a7ef-a0d037d2b227`. Approved ("Rig the Seraph"). Preview: `art/reference/seraph-3d-preview.jpg`; thinned for free to `art/models/seraph-150k.glb` and `seraph-20k.glb`. Legs apart, arms clear, plain back plate for the wings; feathers, chest window and helm survive at 20,000 triangles. One solid piece plus a tiny loose scrap (11 points) to delete. To fix in the build, no credits: the uneven helm feathers (redo in code or drop), her high heels (hidden by the ribbons, or flattened), she is thin from the side (the wings and ribbons give her depth), and the feather sleeves and skirt need their weights checked.
- Rig: done (5 credits), Meshy task `01a2be44-da27-730f-933c-668c2449f77b`. File: `art/models/seraph-rigged.glb`. 24 bones, no finger, wing or cloth bones. Tested in six poses (rest, arms up, reach, swing, head bowed, step). Use Meshy's own weights: the feather sleeves follow the arms cleanly, and moving their weights to the shoulders (the Wraith's fix) made them bulge. On a step the skirt closes in with the legs without tearing; pinning it to the hips stretched the leg instead, so keep her legs nearly still (she floats) and let the ribbons cover them. No more credits are needed.
- Wings: built in code by `art/pipeline/seraph_build.py` (free). Preview: `art/reference/seraph-wings-preview.png`. Six bones per wing. Two lessons: feather layers must sit exactly one cube apart (anything else flecks), and every wing leans up toward the high camera, flipping its lean when she is seen from behind (`e3Lean`). The stain is painted by the shader, so phase 2 can spread it.
- Wings approved ("Approve the wings"). The whole of her is in the Cast lineup since v1.89 and waits for approval. Preview: `art/reference/seraph-lineup-preview.png`. Next: her real fight.

Chapter 5's main boss (Sanctum of Embers). She is still a flat painted sprite. This changes how she looks. Her fight stays as it is.

## Who she is (lore bible, approved)
"The Last Command. An angel of the god that fell. Its last command was 'let none pass', and she has kept it ever since."

- Elian: "She never got another."
- The game's own line: "She still answers its last command."

So she is **a guard who was never relieved**: loyal, exact and tired, not angry.

## What's good and what's wrong today
Alonzo approved her concept (`art/reference/crimson-seraph.png`), and it is a strong one: black armour, a closed helm, a halo, a sword, six wings, long robe ribbons. **All of that stays.**

- Her wings are the same bright red as the attack warnings. The project's rule is that only warnings use that red.
- The red also blends into her arena, which is orange and red-brown.
- She has no real back or side view. Seen from behind she is her own front, darkened.
- Her giant double (the avatar attack) is still an old 3D figure in another style.

## The design
One line: **a black-armoured angel whose white wings have been stained crimson from the tips inward.**

- **Shape:** the same as today: tall, floating, six layered wings, halo, sword, ribbons instead of legs. Same size.
- **Armour:** blackened iron with thin gold edges. Two pale eyes in the helm, nothing else of a face.
- **Wings:** bone white near the body, dark dried crimson at the lowest tips. The six wings beat slightly out of step.
- **Gold:** only the halo, the sword and the armour's edges.

### Phase 2
The crimson climbs until most of the wings are dark with it, and the halo cracks and hangs crooked. Alonzo's first notes asked for "wings go full crimson" and "halo cracks"; this does both without the warning red, because the crimson is dark and dull. (Those notes also asked for a double dive. That is a fight change, so it is not in this plan.)

### One detail that needs a yes: why they are crimson
**The wings were white. The crimson is from everyone she did not let pass.** It explains her name, and it makes phase 2 mean something. It is new story, so it goes in only if Alonzo wants it. It would be shown, not told: no new text. Without it the colours stay the same and nothing is explained.

### Looking like others
- **The Watcher** in the Shrine has six white wings and gold too, but it is a ring of eyes with no body. She is a knight in black.
- **The Choir of Two,** in the same chapter, are pale knights with capes. She is dark in the middle and pale outside: the reverse.

## The fight: no changes
Same moves, damage, timing and hit area. The model has to cover: sword swipe (chained), dash, nova, the falling swords, take-off, hover, dive and landing, the avatar, ring, pillars of judgment, stun, being knocked out of the sky, and death.

- The avatar becomes a see-through giant made from her own model, so it finally matches.
- The dive folds all six wings back into a spear shape. Landing throws them wide.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Armoured body, helm, arms, short skirt | Meshy | needs a proper sculpt |
| Skeleton | Meshy's two-legged rig | worked for five bosses; it needs two legs to find |
| Six wings, feather by feather | Claude, in code | Meshy would make one solid lump that can't fold or beat |
| Halo, sword, robe ribbons, eyes | Claude, in code | clean edges, and the halo has to crack |
| All poses | Claude, in code | timed to the hits |

## The picture Meshy needs
> Full body character, a tall slender armored angel knight, blackened iron full plate armor with thin gold trim, closed winged helmet with a narrow eye slit, ornate layered shoulder plates, narrow waist, short pointed armored skirt plates ending above the knees, slim armored legs clearly separated, arms held away from the body, large gauntlets with thick separate fingers, empty hands, standing upright, front view, gothic, solemn. No wings, no halo, no sword, no cape, no long cloth, no glow. Plain grey background, even lighting, no ground.

Check before making the model: legs apart, hands clear of the body, nothing on the back, helm readable at phone size.

## Cost
Balance checked 2026-12-28: **3,217 credits.**

| Step | Credits | How sure |
|---|---|---|
| Picture | 9 | paid this for the last three bosses |
| Second picture, if the first misses | 9 | same; the Colossus took three |
| Textured model | 30 | paid this for the last three bosses |
| Two-legged rig | 5 | paid this for the last three bosses |
| **Expected** | **44 to 53** | |

**Limit: 75 credits in all.** Each step is shown before the next one is paid for. These are prices already paid, not a new quote.

## Risks
- **The wings are the hard part.** They are most of her outline and all of them are made in code. They get shown in the lineup first, still, folded and beating. If they look like paddles, they get redrawn before anything goes into the fight.
- **Feathers in cubes** can turn to noise. Fewer, bigger feathers.
- **Black armour in a dark arena:** the pale wings behind her have to carry the outline. The sketch says they do.
- **Too tall for a phone on its side:** today her halo already goes under her name bar there. The camera fits 3D models by their bones, so the wing tips count and this should improve. To be checked.

## Loading
Her two sheets are 1.45 MB today. The other 3D bosses are 134 to 222 KB each, plus a small still as backup, so players should download over 1 MB less.

## Order of work
1. Alonzo approves this brief and says yes or no to the crimson detail.
2. The picture, then the model, then the rig, each shown first.
3. Cast lineup with the wings, the voxel look and a small file. **Approval.**
4. Her real fight, tested in both layouts.
5. The old sheets are removed.
- v1.90, Alonzo's pick ("D white then soaked"): her wings are clean in phase 1 and the crimson climbs through them in phase 2. This replaces the stained tips in phase 1 described above.
- v1.91: approved and in her real fight. Picture: `art/reference/seraph-fight-preview.png`. v1.92: the old sheets are removed. Finished.
