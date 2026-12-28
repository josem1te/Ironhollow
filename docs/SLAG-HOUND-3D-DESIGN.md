# Slag Hound Alpha: 3D model and fight brief

Chapter 2's side boss (Molten Deep), the last one missing. Beating it gives the seventh memory fragment and makes the Last Bell ending reachable.

## Status (2026-12-28)
**Movement and lineup look approved. The fight is built (v1.49) in practice mode, awaiting approval before it goes on the map.**

**Approved by Alonzo, with a limit of 60 Meshy credits.** Spent so far: 44, and no more are planned.
- Step 1, the clean picture: done, `art/reference/slag-hound-meshy-input.webp` (nano-banana-pro, 9 credits). Approved.
- Meshy task for the picture: `01a2b9dc-f582-772a-a1c1-3ed105a6e8cb`.
- Step 2, the model: done (30 credits), Meshy task `01a2b9de-f48f-7578-812d-a486ee58f8e1`. Preview: `art/reference/slag-hound-3d-preview.jpg`. One solid piece, four separate legs, faces +Z. Meshy's file has 2,051,370 triangles (65 MB, not in the repo), far over the rig's 380,000 limit, so it was thinned in Blender for free: `art/models/slag-hound-150k.glb` and `slag-hound-20k.glb`, textured.
- Step 3, the rig: done (5 credits), Meshy task `01a2b9e1-a0b5-7160-8bac-94483aa9cefb`, from the 20k model with `animation_type: quadruped`. 49 bones including a jaw, ears and a five-bone tail. Walk (0.67 s loop) and run (0.38 s loop) came with it: `art/models/slag-hound-walk.glb`, `slag-hound-run.glb` (both hold the rigged mesh and texture). Checked frame by frame: paws stay on the ground in the walk, no tearing seen; the skin stretches most around the legs in the run. Awaiting Alonzo's yes on the movement.
- Meshy's animation catalog has no clips found for dog, wolf, quadruped or bite (0 of 680), so idle, bite, pounce, tail sweep, stun and death are posed in code. The jaw bone is not tested yet.
- The jaw is sculpted slightly open and the eyes are dark slits: the bite needs a jaw bone added in code, and the eyes need glow added in code.

## What it is (lore bible)
"The Slag Hound Alpha runs the deep." Its fragment is written: **A miner's tally**, "Scratched in slag: forty days without sun. On the forty-first the forge spoke, and asked what we would give for warmth." No pronoun is set, so the text says "it".

**One suggestion:** the iron tag on its chain carries the miner's tally marks instead of the skull in the painting. Then the fragment is something you saw on it during the fight. The skull is the only generic part of the design.

## What carries from the concept
- Huge wolf shape: low head, heavy shoulders, lower hips. About as tall at the shoulder as the hero, and long.
- Hide of layered black stone, with a mane of stone spikes down the back. **The mane is the silhouette.**
- Molten cracks, glowing eyes and throat, slag dripping from the jaw.
- Heavy chain collar with the iron tag.
- Burning paw prints where it has stepped. **These become the fight.**

## Colour problem to solve
The hound is black with orange cracks, on a black floor with orange seams, next to a boss whose colour is orange.
- Stone: lifted to a cold grey-blue at the edges, as was done for the Oath, so it separates from the warm floor.
- Cracks: thin and dim while it moves. They flare **only** before an attack, so the glow is a tell.
- Attack warnings on the floor stay saturated red. The paw prints are a deep ember orange with a dark centre, never red.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body: stone hide, mane, open jaw | Meshy | needs a proper sculpt |
| Skeleton and movement | Meshy's four-legged rig first; if that fails, Claude in code | see the risk below |
| Chain and tag | Claude, in code | swings on its own and won't fuse to the neck |
| Cracks, eyes, throat, drips, paw prints | Claude, in code | must brighten with each attack |

## The picture Meshy needs
The painting can't be used directly: it is crouched, the far legs are hidden, and the chain and drips would fuse to the body. Make a new image from it with this prompt:

> Full body creature, a huge wolf made of layered black volcanic stone, standing still and square on all four legs, seen from the front at a three-quarter angle, all four legs fully visible and clearly separated, tail visible and held away from the legs. Heavy shoulders, lower hips, a mane of long stone spikes along the neck and back, jaw slightly open. Thin cracks in the stone. No chain, no collar, no tag, no dripping, no fire, no glow, no embers. Plain grey background, even lighting, no ground.

Check before making the model: four separate legs, nothing hanging from the neck or jaw.

## Cost
Balance: 3,379 credits when last checked.

| Step | Credits | How sure |
|---|---|---|
| New picture | 9 | paid |
| Textured model | 30 | paid |
| Four-legged rig | 5 | paid |
| Walk and run | 0 | come with the rig (docs, through search) |
| Extra clips | about 3 each | not confirmed |

That is 44 in all, leaving 16 for extra clips.

**Limit: 60 credits in all**, asking again before going past it. Each step is shown before the next one is paid for.

## The main risk: four legs
Every other 3D boss uses a two-legged rig. Meshy's docs (through search) say its rigging API takes `animation_type: quadruped`; the installed tool has no switch for it, so it is sent as raw JSON (`--data`). It needs a GLB of at most 380,000 triangles, standing on four clearly separate legs, no base, face toward +Z. If the rig fails, Claude builds the skeleton in code, as with the Kite Knight's wings: no credits, more passes.

The pounce and bite will probably be posed in code either way, so that they land exactly when the damage does.

## The fight (proposal)
Fast and low, about **where you can still stand**. It is kept apart from the Magma Colossus (slow, lava pools) and the Demon King (claw combos, summoned hounds).
- **Bite:** two quick snaps, both parryable.
- **Pounce:** it drops low, the cracks flare, and it leaps at where you stand. Roll through it, or **raise an earth wall in its path: it hits the stone and is stunned.** That is the big opening, and it teaches the wall trick that also stops the Colossus's charge right after.
- **Tail sweep:** punishes standing behind it. Short, and parryable.
- **Signature, Run the Ring:** it circles you at full speed, leaving burning paw prints that close into a ring, then pounces through the middle. The ring always has one gap, where it started. Leave through the gap, or stay and wall the pounce. The prints fade after a few seconds.
- **Low health:** the stone hide cracks open. It gets faster and its prints burn longer, but it takes more damage.

**Left out on purpose:** a pack. "Alpha" suggests one, but the Demon King already calls hounds, and extra bodies would hide the paw prints on a phone.

## Order of work
1. Alonzo approves this brief.
2. The picture, then the model, each shown before the next step.
3. Rig: Meshy's four-legged one, or one built in code.
4. Cast lineup, voxel look with scanlines, small file. **Approval.**
5. The fight, in practice mode first, then on the map. The fragment and the Last Bell open with it.
