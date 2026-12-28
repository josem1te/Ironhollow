# The Magma Colossus: 3D model brief

## Status (2026-12-28)
**Approved by Alonzo ("Do it")**, with the hammer and a limit of 75 Meshy credits. Spent so far: 62, and no more are planned.
- Picture 1: `art/reference/colossus-picture-1.webp` (nano-banana-pro, 9 credits, Meshy task `01a2bae7-587c-7135-a510-494ad717dd67`). Alonzo asked for another. At phone size it covers slightly more than today's sprite (111%). To handle after the model: he stands upright, so the hunch comes from the poses; the apron may fuse to the legs and needs its own bones; the apron's brown is close to the arena's orange, so darken it; the pipes' open ends must survive thinning.
- Picture 2: `art/reference/colossus-picture-2.webp` (9 credits, Meshy task `01a2baea-20a2-73a2-a6b5-619d870eb508`): hunched, much heavier, bigger hands, black apron, a sorrowful mask. Alonzo: "feel as if we need him to be more gothic".
- Picture 3: `art/reference/colossus-picture-3.webp` (9 credits, Meshy task `01a2baea-aa2b-743b-8d44-0264f553bfe0`), made from picture 2: the door is a pointed cathedral window, the mask sits in an arched niche, gables on the shoulders, a vaulted back, thorned pipes. Awaiting review. Claude's view: use it. Covers 127% of today's sprite at phone size. To handle after the model: Meshy added a second pair of thorned horns on the shoulders, which crowds the outline, and thin spikes on the boots; cut both in Blender, no credits. The thin window tracery may blur, so the fire behind it is what must read as a pointed arch.
- Alonzo chose picture 3 ("Make the gothic model").
- Model: done (30 credits), Meshy task `01a2baec-0ef4-76e0-adac-ae3bd143bf7e`. Awaiting review. Preview: `art/reference/colossus-3d-preview.jpg`. One solid piece, legs and arms clear of the body, back made by Meshy (riveted plates, chain, apron all round). Meshy's file is 99 MB (not in the repo). `art/pipeline/colossus_cut.py` (Blender, free) cut off the extra shoulder horns and the front boot spikes and made `art/models/colossus-150k.glb` and `colossus-20k.glb`. The window, mask and gables survive at 20,000 triangles. A flat patch of ash is left where each horn was, and a few small spikes on the outside of the boots remain. The apron is part of the body and hangs close to the legs, so it needs its own bones.
- Alonzo approved the model ("Rig the Colossus") and the build ("Build him in the lineup").
- Lineup: built in v1.67, approved by Alonzo ("Approve the Colossus"). In his real fight since v1.68; the old sheets were removed in v1.69. Builder: `art/pipeline/colossus_build.py`.
- Rig: done (5 credits), Meshy task `01a2baf1-1b34-738d-8bc6-a45d90bce979`, with a walk and a run. Awaiting review. Files: `art/models/colossus-rigged.glb`, `-walk.glb`, `-run.glb`. 24 bones, two-legged; no finger, apron, door or pipe bones. Feet stay on the ground. As Meshy made it, the iron body bends like rubber and squashes the window. Tested fix, no credits: put the whole barrel, hood and pipes on `Spine01` (above 1.02 of 3 m, blending to the hips from .86) and the shoulder plates on the shoulder bones; the arch then stays an arch in both clips. Arms held 14 degrees further out. Left for the build: the flanks near the arms and the waist still pinch, the arms cross his chest in the run (smaller swings), and the apron needs its own bones.
- The design below still says a square door; picture 3 replaces that with the pointed arch. It must stay wide, because the Demon King's ribs are tall and narrow.

Chapter 2's main boss (Molten Deep). He is still a flat, code-drawn sprite standing right after the voxel Warden. This changes how he looks. His fight stays as it is.

## Who he is (lore bible, approved)
"The Hearth That Would Not Cool. The kingdom's Forgemaster, who fed himself to the fires so the deep would stay warm." He was the First Smith's student: the Smith gave the fire one arm, his student gave it everything. Branna: "He kept us warm for a hundred winters. Someone should have let him stop sooner."

So he should read as **a man who became a furnace**, tired and still working. Not a lava monster.

## What's wrong today
- A round lump with a glowing ball in its chest: close to the Warden, who also has a round core.
- Orange cracks in black rock, which the Slag Hound now does better, in the same arena.
- Nothing about him says smith, or that he was ever a person.

## The design
One line: **a walking forge in a smith's apron, with one small hammer he can no longer hold.**

- **Body:** huge, wide and hunched, built of riveted black iron plates over slag. Belly like a furnace. Short, thick, separate legs.
- **Chest:** a square furnace door with iron bars, white-hot behind them. Square, because the Warden's core is round and the Demon King's ribs are tall and narrow.
- **Horns:** they stay, because the statue in Alonzo's Cast gallery painting has them. They become two bent iron chimney pipes that smoke, and roar when he attacks.
- **Face:** a riveted smith's mask sunk between the shoulders, with two small lights.
- **Arms:** long and heavy, with fists like anvils. The fingers must open, because he has a grab.
- **Apron:** a smith's leather apron gone stiff as iron, from the belt to the knees. It ties him to the First Smith.

### Colour
White-gold fire in the door, eyes and pipes, on blackened iron, with a thin edge of pale ash on top. His arena is orange, so an orange boss sinks into it. The ash edge is what lifts him off the lava. Attack warnings stay the only red.

### Phase 2
The furnace door bursts open and hangs from one hinge, the fire climbs out of the pipes, and the iron plates glow at the seams.

### One detail that needs a yes: the hammer
An ordinary smith's hammer hangs from his belt, the size of one of his fingers. It is the one he used when he was a man. It says who he was without a word of text. It is new story, so it goes in only if Alonzo wants it.

## The fight: no changes
Same moves, damage, timing and lava. The model has to cover: slam, swipe, charge, geyser, leap, fireballs, ring, slag lines, grab, stun and death. The hit area stays the same, so the model has to fill it.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body, arms, mask, pipes, closed door, apron | Meshy | needs a proper sculpt |
| Skeleton, walk and run | Meshy's two-legged rig | worked for four bosses |
| Attacks | Claude, posed in code | timed to the hits, as on the Demon King |
| Fire, smoke, glowing seams, the door opening, the hammer | Claude, in code | must change with each attack and phase |

## The picture Meshy needs
> Full body character, a huge wide hunched iron giant, a walking blacksmith's furnace, thick riveted blackened iron plates over dark slag rock, a square furnace door with thick iron bars set in the chest and belly, a small riveted iron smith's mask sunk between massive shoulders, two thick bent iron chimney pipes rising from the shoulders and curving like bull horns, very heavy long arms held away from the body, large hands with thick separate fingers, a stiff cracked leather apron from the belt to the knees, standing upright on two short thick clearly separated legs, front view. Pale ash dusted on the top surfaces. No weapon, no fire, no lava, no glow, no cape. Plain grey background, even lighting, no ground.

Check before making the model: legs apart, hands clear of the body, pipes thick enough to survive thinning, door square, and about as wide as today's Colossus at phone size.

## Cost
Balance checked 2026-12-28: **3,282 credits.**

| Step | Credits | How sure |
|---|---|---|
| Picture | 9 | paid this for the last two bosses |
| Second picture, if the first misses | 9 | same; the Demon King needed one |
| Textured model | 30 | paid this for the last two bosses |
| Two-legged rig, with a walk and a run | 5 | paid this for the Demon King |
| **Expected** | **44 to 53** | |

**Limit: 75 credits in all.** Each step is shown before the next one is paid for. These are the prices already paid, not a new quote.

## Risks
- **Wide body, thick arms:** the rig may push the arms through the belly. If so, the poses are fixed in code.
- **Short legs:** Meshy's walk may look like a shuffle. That may suit him.
- **Too much like the First Smith or the Slag Hound:** judged side by side in Molten Deep before he goes into the fight.
- **Smoothness:** one more live 3D boss, never on screen with another. Not measured on a phone.

## Loading
His two sheets are 522 KB today. The other 3D bosses are 134 to 222 KB each. As with the Demon King, a small still would replace the sheets.

## Order of work
1. Alonzo approves this brief and the hammer.
2. The picture, then the model, then the rig, each shown first.
3. Cast lineup with the voxel look and a small file. **Approval.**
4. His real fight, tested in both layouts.
5. The old sheets are removed, with a rollback tag.

Wraith, Seraph and Storm Wyrm come after, one at a time, each with its own brief.
