# The Hollow Warden: 3D model design brief

For the 3D-baked boss pipeline (v1.19). The code-built block golem is a stand-in; this is the character a real model should be.

## Decision (2026-12-20)
Alonzo chose **art/reference/voxel/warden-3d-model-source.webp** as the Warden's design and the source for image-to-3D. `warden-voxel-concept.webp` is a style target only (it reads as a different, Vael-like knight). The other voxel concepts in `art/reference/voxel/` are style targets for the cast; the Demon King one is a candidate to replace the placeholder Demon King. Alonzo's prompt for the proof is `docs/40-voxel-style-warden-proof.md` (stop if no GLB). Back view: `warden-3d-model-back.webp` (bell, stone arm on the same side). PNG copies of both for Meshy sit beside them. Alonzo's pipeline notes (Meshy first for licence, GLB + FBX, rig checks): `docs/warden-3d-pipeline-catch.md`. Meshy free output is CC BY 4.0, so the game's credits must name Meshy if it ships.

## Who he is (from the lore bible)
Once the **High Warden of the Order**: the knight-lord who commanded the cathedral's guard. When the eclipse came he **set himself in the cathedral's stone** to guard the bell tower forever. Now he no longer remembers why. He is a **fallen lord turned half into his own cathedral**: still a knight underneath, but stone has grown over him.

One-line pitch: **a towering armoured lord being swallowed by cathedral stone, with the eclipse burning in his chest.**

## Silhouette (what must read at phone size)
- **Tall and heavy, not a blob:** about 2.5x the hero's height. Broad shoulders, narrower waist, long arms. Knight proportions, not golem proportions.
- **Crown of broken spires:** his helm has grown a ring of cathedral spire stumps, like a ruined crown. This is his key shape from every angle.
- **Asymmetry:** his **left arm is still armoured knight**; his **right arm is overgrown stone**, ending in a huge fist made of a broken pillar capital (this is the slam arm).
- **Tattered tabard / cape** hanging to the knees, torn into strips. It gives movement and makes the back view different from the front.
- **The bell on his back:** a small cracked bronze bell chained between his shoulder blades. It ties to the Eclipse Bell and makes the back view instantly readable.

## Details
- **Helm:** a closed great-helm with a tall narrow visor slit. Two pale gold points of light inside. No face.
- **Chest:** the breastplate is split open down the middle; inside is the **eclipse core**: a black disc with a thin gold-red ring of light around it (an eclipse, not a gem).
- **Stone growth:** grey cathedral stone creeping over the armour from the right side: carved fragments, a bit of gothic tracery, a stone gargoyle head on the right shoulder pauldron.
- **Armour:** blackened iron with worn gold trim and the Order's sigil (keep it simple: a circle with a vertical line through it).
- **Weaponless:** he fights with his fists and stone; no sword. (Optional: a broken sword hilt fused into the stone arm.)

## Colours
- Armour: blackened iron, very dark blue-grey. Trim: dull worn gold.
- Stone: cool mid-grey with darker cracks.
- Cloth: deep wine red, faded and torn.
- Light: the core is a gold-red ring; eyes pale gold. Nothing else glows.
- Keep it **darker than the floor** with **gold accents**, so he reads clearly on the cathedral tiles.

## Phase 2 ("Unbound")
- The core cracks open: red light spills through cracks across the chest and the stone arm.
- The crown spires glow faintly at their broken tips.
- Same model; this can be done with a second texture or in code (as the stand-in does).

## Model specs (for Meshy / Tripo / anything else)
- **Format:** GLB (one file, textures embedded).
- **Pose:** A-pose or T-pose, facing forward, arms clear of the body, feet apart. This is what Mixamo needs to rig him.
- **Size:** 10k-40k triangles is plenty. He is baked down to small pixel sprites, so fine detail is lost; **big shapes matter more than detail**.
- **Smooth shading** is fine (the Fortnite look); the bake adds the pixel edges and outline.
- **Separate pieces are fine** (cape, bell) as long as it is one file.

## Animations (from Mixamo, or any source)
He needs these, each a short loop or one-shot. The game maps them onto his existing moves:
| Game row | What it looks like | Mixamo search ideas |
|---|---|---|
| idle | heavy breathing, slight sway | "Idle", "Breathing Idle" (big character) |
| move | slow heavy walk | "Mutant Walking", "Zombie Walk" (heavy) |
| slam | both fists raised overhead, then smashed down | "Mutant Jump Attack", "Zombie Attack" |
| swipe | wide backhand with the stone arm | "Mutant Swiping", "Standing Melee Attack Backhand" |
| charge | head down, shoulder charge | "Mutant Run", "Shoulder Charge" |
| cast | arms spread, chest thrust out (core flare) | "Roar", "Mutant Roaring" |
| leap | crouch, jump, crash landing | "Mutant Jumping", "Jump Attack" |
| stagger | knocked back, off balance | "Hit Reaction", "Stunned" |
| death | falls to his knees, then forward | "Dying", "Kneeling Death" |

Not all are required for a first try: **idle, move, slam and death** are enough to prove it. The rest can stay on code poses.

## Image prompt (for an image generator, to feed into image-to-3D)
Image-to-3D tools work best from **one clean full-body image, plain background, A-pose, front view**.

> Full-body character concept of a towering fallen knight-lord partly overgrown by gothic cathedral stone, standing in an A-pose, front view, plain light grey background. Closed great-helm with a narrow glowing gold visor slit and a crown of broken stone cathedral spires. Blackened iron armour with worn gold trim, the breastplate split open revealing a black eclipse disc with a thin glowing gold-red ring of light. Left arm armoured, right arm grown into cracked grey stone ending in a massive fist made from a broken pillar capital, a stone gargoyle head on the right shoulder. Torn deep wine-red tabard to the knees. Heavy, imposing, dark fantasy, stylised game character, clean readable shapes, no weapon, no background scenery.

Then a second image of the **back view** with the same prompt plus "back view, small cracked bronze bell chained between the shoulder blades, torn cape strips", if the tool accepts multiple views.

## When it's ready
Drop the GLB in `art/models/warden.glb` (and any separate animation GLBs/FBXs next to it). Claude then swaps `w3dGolem` for a loader that bakes the real model through the same pipeline.
