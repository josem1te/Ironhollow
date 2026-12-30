# The drowned forest: brief

Status: **approved by Alonzo 2026-12-28 with all four recommendations** (the Drowned Hart; it carries her sister's bow, unexplained; it opens after the Storm Wyrm; the falling fire first). The falling fire is built as a test (v1.97). Step 1, the tree test (v2.00), and step 2, the arena (v2.01), are built in Developer mode; on step 2 he said "It's good for now" (2026-12-29). Step 3 started 2026-12-29: Alonzo approved using Meshy, limit 75 credits. Picture 1 is `art/reference/drowned-hart-picture-1.webp` (9 credits; he asked for a real tree crown). Picture 2 is `drowned-hart-picture-2.webp` (9 credits, 18 spent so far): the tree now grows out of his shoulders behind the antlers, but its top is cut off by the frame. Picture 3 is `drowned-hart-picture-3.webp` (9 credits, 27 spent so far): the whole tree fits, with fewer, thicker boughs. Alonzo then asked for more moss, a lamp hanging from a branch and a more torn up face: "Think knight that was consumed by it!" Picture 4 is `drowned-hart-picture-4.webp` (9 credits, 36 spent so far): broken helm grown into the skull, armour and an empty arm swallowed by the shoulder, heavy moss, the lamp. Plan: paint the lamp out before the model and build it in code so it swings (plain old iron, not Dain's lantern); recolour the reddish rust brown. Alonzo again (2026-12-29): darker, two heads, armour more ripped ("Think Scar"), attacked by some animal, the knight consumed and merged with the elk, as if the elk had rested for a couple of thousand years; "Think Bloodborne"; he loves the tree. Picture 5 is `drowned-hart-picture-5.webp` (9 credits, 45 spent so far): elk skull plus the knight's screaming head, both arms, claw-torn armour, ragged hide, dark moss. To fix in code: the reddish claw marks on the haunch and legs go black, the lamp becomes a swinging gothic one. Who the knight was is not decided: story text needs Alonzo. Alonzo raised the limit to 80 and approved the model (2026-12-29). Model made from `drowned-hart-model-input.webp` (picture 5 without lamp and red): 30 credits, 75 of 80 spent; `art/models/hart-150k.glb` and `hart-20k.glb`, preview `drowned-hart-model-preview.png`. All in one piece; both arms are free of the front legs, but the cloak runs down against them. Skeleton done (5 credits, 80 of 80 spent, no more planned): Meshy couldn't read the full model as a four-legged animal (refunded), so `art/pipeline/hart_stag.py` builds a plain stag on the same joints, Meshy rigged that (`hart-stag-*.glb`), and `art/pipeline/hart_rig.py` puts the skeleton on the real Hart (`hart-walk.glb`, `hart-run.glb`, preview `drowned-hart-rig-preview.png`). Next: build him for the Cast lineup, waiting for Alonzo's yes. The knight's head and arms, the jaw and the boughs get their own bones in the builder. The 75-credit limit still needs its own yes at step 3. From his idea: "a forest battle where the trees break in half and the boss can use it as a weapon". Built for the Cast lineup in v2.12 (`art/reference/hart-lineup-preview.png`), waiting for his approval. The Hart's look was approved 2026-12-29 (v2.12). Step 4, the fight, is built in Developer mode (v2.13), approved 2026-12-29. Step 5, the map, lines and reward, is live since v2.14 (`docs/HART-TEXT.md`). All five steps are done.

Picture: `art/reference/drowned-forest-plan.png` (rough plan of how the trees work, not the final look).

## In one line
A flooded dead forest where every tree can be broken, and whoever breaks it first gets to use it.

## Why it belongs here
- **It shapes the battlefield**, which is Ironhollow's signature. Today you raise walls. Here the cover is already standing, and both sides spend it.
- **It is already in the story.** The approved lore says Wren hunted in the river woods, the storm drowned the forests, and her sister was taken in the first storm.
- **It fits the bargain.** Nobody in Ironhollow can die, so these trees drowned and are still standing.

## The place
- Black trunks in ankle-deep, still water. Fog between them, and pale light from the eclipse. Roots, a sunken hunters' shrine, old hunting charms hanging from branches.
- Water doesn't slow you (changed in v2.22 at Alonzo's word: the three deep pools do, the rest of the floor still doesn't). It shows ripples where things move, including the boss in the fog.
- **One accent colour:** a pale yellow-green rot-glow (foxfire). No other boss has it. Attack warnings stay the only red.

## The trees
Nine trunks stand on the floor. The rest of the forest is scenery beyond the edge and can't be broken.

| | Rule (first numbers, to be tuned by play) |
|---|---|
| **What breaks one** | One charged heavy, two normal heavies, or one boss charge. Light attacks only chip bark. |
| **Which way it falls** | The way it was hit, so you choose. |
| **Warning** | A red line shows where it will land, for 0.9 seconds. |
| **It lands on you** | 20 damage. Rolling avoids it. |
| **It lands on the boss** | He is pinned for 2.5 seconds, at most once every 12 seconds. |
| **Afterwards** | The top half lies there as cover for 12 seconds, then sinks. The stump stays as a low block. |
| **Cover** | A lying trunk stops a charge and thrown things. You can roll over it, so you can never be boxed in. |

The falling and rolling use the same kind of physics as the storm's stones. **What decides a hit is always the red line, never the loose physics.** That keeps it fair and the same every time.

## The boss uses them
1. **Rip:** he hooks a trunk or a broken half and tears it free. It takes 1.2 seconds. Hit him hard enough during it and he drops it.
2. **Sweep:** two wide swings with the trunk. Long reach, slow, and safe right beside him.
3. **Throw:** he hurls it along a red line. It breaks whatever tree it hits, and that one falls too.
4. **Charge:** antlers down. Stand in front of a tree and step aside, and he brings it down on himself.

**Phase 2: the forest won't stay dead.** He drives his antlers into the water, and four stumps grow back, thorned and glowing. So breaking everything early isn't free, and the fight never runs out of trees. A thorned trunk pins him for longer and hurts you more.

## The boss
**The Drowned Hart** (approved 2026-12-28). A stag the size of a cart, long dead and still walking, with a tree grown up through its antlers. Water runs from it all the time, and foxfire glows in its ribs and eyes. It is an animal, so it isn't cruel: it guards the last wood because nobody told it to stop.

Shape for the phone: a tall, wide crown of branches on thin legs. No other boss has that outline. It also echoes Wren's own antlers, so the two look like they come from the same place.

## Seeing the fight
This is the biggest risk, because our camera looks down from an angle and trees are tall.
- On the fighting floor the trunks are bare and snapped off at about twice the hero's height. No leaves, no crowns.
- Any trunk between the camera and you, or the boss, fades to a thin outline.
- Trunks stand at least four steps apart, so there is always room to roll.
- Tall trees only at the back, behind the fight.

## Where it goes
- **A hunt, outside the six chapters.** It opens on the map after the Storm Wyrm is redeemed: the storm that drowned the forest is gone, so the water has sunk enough to walk in.
- It doesn't count toward either ending, and it isn't one of the seven fragments. Both already work, and this shouldn't lock anyone out.
- Any hero can go. Wren gets a line or two of her own.
- **Reward:** a bow for Wren made from its antler. It would be her first weapon won from a hunt of her own. It does nothing for a player who never uses her, so the hunt also pays embers like a side boss.

## Left out on purpose
Swimming, stealth, burning the forest with the fire path, more than one creature, climbing, and breakable trees in the other arenas. Any of these can come later if the forest works.

## Build order
Each step stops for your approval.

1. **Tree test.** Grey trunks on a plain floor in Developer mode, with the Slag Hound standing in as the boss. No credits. **If breaking trees isn't fun here, we stop, and nothing else was spent.**
2. **The forest.** The arena, water, fog and sound. All made in code, no credits.
3. **The Hart.** Picture, model, skeleton, then the Cast lineup. The last two four-legged bosses cost 44 and 53 Meshy credits, so I'd set the same limit as the Wyrm: **75**. Asked for separately when we get there.
4. **The fight**, with rip, sweep, throw and phase 2.
5. **The map, the lines and the reward.** All new story text comes to you first.

This is the biggest single addition since the Descent. It should not run beside another big pass.

## What I'll test
- Every attack can be avoided by every hero, with all nine trees up and with none.
- You can't be trapped between trunks, stumps and the edge.
- Both phone layouts, with trees in front of you and the boss.
- Smoothness with every tree broken at once. A real phone check is yours.
- Echoes: a ghost can fight here and be taken by a falling tree.

## Decisions for you
1. **The boss.** The Drowned Hart, or another creature? *I recommend the Hart.*
2. **Wren's sister.** (a) The Hart carries her hunting bow tangled in its antlers, and nobody explains it. (b) The Hart *is* her. (c) No link. *I recommend (a): it hurts more when the player works it out, and it leaves her fate open.*
3. **Where it opens.** After the Wyrm, or earlier? *I recommend after the Wyrm, because the story gives it a reason.*
4. **The order.** The falling fire in the Wyrm's arena first, or this first? *I recommend the falling fire first. It is small, and it proves that things falling on you feel fair before a whole fight depends on it.*
