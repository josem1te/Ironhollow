# The Demon King: 3D model brief

Chapter 4's main boss (Lantern Street). His current art is a placeholder that has to go before release. This replaces how he looks; his fight stays as it is.

## Status (2026-12-28)
**Brief approved by Alonzo as suggested** ("Make em the way u suggested and we will review it"): the design, violet-white, the hand in the ribs, and a limit of 75 Meshy credits. Spent so far: 53.
- Picture 1: `art/reference/demon-king-picture-1.webp` (nano-banana-pro, 9 credits, Meshy task `01a2b9fa-0cc0-77e8-8fb5-2680c55d7d9d`). Awaiting review. Claude's view: right character, wrong scale. At phone size it covers about 40% of the area the placeholder does and reads as a robed skeleton. For picture 2: shoulders and mantle about twice as wide, hands about twice as big, crown horns twice as tall and thick, a deeper stoop, taller open ribs, thicker legs.
- Picture 2: `art/reference/demon-king-picture-2.webp` (9 credits, Meshy task `01a2b9fe-da32-72cb-988e-e6982d262731`), using the credits kept for a back view. Approved. At phone size it covers about as much as the placeholder (98%). Claude's view: use it. To handle after the model: the ribs run sideways instead of like lantern bars (the flame shows between them and they can still open), the hips are bare (torn cloth added in code), the robe strips may fuse to the legs, and the claw tips are thin.
- Model: done (30 credits), Meshy task `01a2ba00-e86e-7386-bbfd-1ece956669a2`. Approved. Preview: `art/reference/demon-king-3d-preview.jpg`. One solid piece, arms and legs clear of each other. Meshy's file is 118 MB (not in the repo); thinned in Blender for free to `art/models/demon-king-150k.glb` and `demon-king-20k.glb`. Claws, crown and ribs survive at 20,000 triangles. Meshy made the back itself: a full fur mantle and a robe down to the calves. The robe is part of the body, so it needs its own bones in code or it will stretch with the legs.
- Rig: done (5 credits), Meshy task `01a2ba06-a187-779a-b472-04501a36285c`, with a walk and a run. Approved by Alonzo ("Looks good, let's run it"). Files: `art/models/demon-king-rigged.glb`, `-walk.glb`, `-run.glb`. 24 bones, two-legged; no jaw, finger or robe bones. Checked at 8 moments per clip: feet stay on the ground and the long arms bend cleanly at the elbow. The robe is attached to the shoulders, arms and legs, so it is dragged about by them (worst edge stretch 3x in the walk, 4x in the run), and in the run the back-swung arm pulls a stump out from under the mantle. Fix in code: robe bones of its own, and smaller arm swings in the run.
- Cast lineup (v1.51): built, no credits. Approved ("Approve the Demon King"). In his real fight since v1.52. Left: remove the placeholder art. See CHANGELOG for what changed from the picture and the known limits.

## Who he is (lore bible, approved)
"The King Who Came Home. What walked back from the dark wore the King's crown. The lamps gutter when he passes: something in his chest is still burning, and it is not a heart."

Dain lit his lantern for the King's return: "Something answered the light." So he must read as **a king that something else is wearing**, not as a demon who owns a crown.

## Why not use the pictures we have
- **Placeholder** (`art/reference/demon-king-PLACEHOLDER.webp`): not ours to ship. Nothing specific to it carries over: no toothed helm, no shell on the back, no red furnace chest.
- **Voxel concept** (`art/reference/voxel/demon-king-voxel-concept.webp`): strong picture, wrong boss for three reasons.
  1. A crowned, caped knight with a glowing greatsword is already the Oath, our final boss.
  2. Orange cracks in black already belong to the Colossus and the Slag Hound.
  3. He holds a sword, but every attack in his fight is a claw, a leap or a grab.
- **Kept from the voxel concept:** the tall horned crown as the silhouette, the torn cloak, the weight.

## The design
One line: **a starved giant in a dead king's coronation robe, with a stolen lamp burning in his ribs.**

- **Body:** tall and stooped, thin at the waist, wide at the shoulder. Charred black skin over long bones. No armour, so he can't be taken for the Warden or the Oath.
- **Arms:** too long, with the claws hanging near his knees. They are his weapons, so they must read first when he swings.
- **Crown:** black iron, sized for a man. It has grown into his skull, and its points have grown upward into long, uneven horns. That makes the "demon" shape without giving him horns.
- **Face:** in the crown's shadow. Two small lights and a jaw that opens too far.
- **Robe:** the coronation mantle, torn and too small now. A heavy ash-grey fur collar, black cloth behind, open at the front. The pale collar is what separates his head from a dark street on a phone.
- **Chest:** bare ribs like the bars of a street lantern, with a flame behind them. The Warden has a round hole with a ring in it, so this has to stay tall, narrow and barred.

### Colour
His colour today is red, the same as our attack warnings, which breaks the "no red on red" rule. **Suggestion: cold violet-white**, the colour of the thing where the sun was. No other main boss uses it, and it stands out against the street's amber lamps. It appears only in the ribs, the eyes and (in phase 2) the crown. Warnings on the floor stay saturated red.

### Phase 2
The ribs swing open like a lantern door, the flame climbs, the horns of the crown light, and the robe burns away to rags.

### One detail that needs a yes: the hand
In phase 1, a pale human hand with a signet ring grips the ribs **from the inside**, holding them shut. In phase 2 it lets go. It says that the King is still in there without a word of text. It is new story, so it goes in only if Alonzo wants it. It is small, so most players will see it only in the intro and the Cast lineup.

## The fight: no changes
Same moves, damage, timing and hounds. The model has to cover: claw swipes, the four-blow Rending combo, lunge, leap, grab, howl, Hellbrand, stun and death.

One lighting idea, separate from this pass: the street's lamps dim as he passes them, as the lore says. Rendering only.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body, arms, crown, fur collar, short front of the robe | Meshy | needs a proper sculpt |
| Skeleton | Meshy's two-legged rig | worked for the Warden, the Oath and the Gravedigger |
| Movement | Meshy clips where they fit, the rest posed in code | code poses can be timed to the hits, as on the Slag Hound |
| Back of the robe | Claude, in code | must trail and burn; it would fuse to the legs |
| Flame, eyes, crown fire, opening ribs, the hand | Claude, in code | must change with each attack and phase |

## The picture Meshy needs
> Full body character, a very tall gaunt stooped giant king, charred black skin over long bones, narrow waist, wide bony shoulders, very long arms held away from the body, large clawed hands with the fingers apart, standing upright on two clearly separated legs, front view. A black iron crown fused into the brow, its points grown into long uneven upright horns. Face in shadow, long jaw. Exposed ribs like the vertical bars of a lantern. A heavy ash-grey fur collar over the shoulders and a short torn black robe open at the front, ending above the knees. No armour, no weapon, no cape on the ground, no fire, no glow. Plain grey background, even lighting, no ground.

Check before making the model: legs apart, hands clear of the robe, crown points thick enough to survive thinning, and nothing that looks like the placeholder.

## Cost
Balance: about 3,335 credits (3,379 less the Slag Hound's 44), not rechecked.

| Step | Credits | How sure |
|---|---|---|
| Front picture | 9 | paid this for the Slag Hound |
| Back picture, if the front isn't enough | 9 | same price |
| Textured model | 30 | paid this for the Slag Hound |
| Two-legged rig | about 5 | the four-legged one cost 5 |
| Up to 7 clips | about 21 | about 3 each, not confirmed |

**Limit: 75 credits in all.** Each step is shown before the next one is paid for.

## Risks
- **Long arms:** the rig may bend them badly. If so, the skeleton is fixed in code.
- **Dark on dark:** black skin on a night street. The fur collar and cold edge light have to carry it, and it is judged in Lantern Street, not on a plain background.
- **Size:** he is thin where the placeholder is wide. The hit area stays the same, so he must fill it with arms and robe, or hits will look like misses.

## What it does for loading
The placeholder's two sheets are about 1.5 MB. The other 3D bosses are 134 to 222 KB each. The saving comes only once the placeholder is removed, after approval.

## Order of work
1. Alonzo approves this brief, the colour and the hand.
2. The picture, then the model, then the rig, each shown first.
3. Cast lineup with the voxel look and a small file. **Approval.**
4. His real fight, tested in both layouts and on the phone.
5. The placeholder art and its pipeline are removed before release.
