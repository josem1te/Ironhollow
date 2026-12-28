# The Storm Wyrm: 3D model brief

## Status (2026-12-28)
**Approved by Alonzo ("Approve with the names")**: the design, the names on the wings, and a limit of 75 Meshy credits. Spent so far: 53. Sketch: `art/reference/wyrm-names-sketch.webp` (his approved concept with the wing idea drawn on it, for free; the bottom row is phone size).
- Picture 1: `art/reference/wyrm-picture-1.webp` (nano-banana-pro, 9 credits, Meshy task `01a2be85-caac-7708-a0fa-675617b895f1`). Awaiting review. Right build for a model: four clear legs, tail held out, jaw open. Wrong creature: ram horns and a thick body make it a dinosaur, the tail is short, and big spikes sit where the wings must go. Alonzo: "like it tbh, maybe a longer neck dragon but over all the head shape is good". **The head, ram horns included, is his pick over the concept's: keep it.**
- Picture 2: `art/reference/wyrm-picture-2.webp` (9 credits, Meshy task `01a2be89-76a2-72f2-bf01-8190ee2e825f`), made from picture 1: same head, longer neck, longer tail, bare shoulders. Awaiting review. Rough mock-up with wings and game colours: `art/reference/wyrm-picture-2-mockup.png`. To handle in the build, no credits: the neck and tail can be stretched a little further by their bones; the tail curls up at the tip and must be straightened; small spikes remain on the elbows.
- Picture 2 approved ("Make the model").
- Model: done (30 credits), Meshy task `01a2be8c-0e45-76f3-8487-a543410e684c`. Awaiting review. Preview: `art/reference/wyrm-3d-preview.jpg`; thinned for free to `art/models/wyrm-150k.glb` and `wyrm-20k.glb`. One solid piece, four clear legs, smooth back between two rows of spines for the wings, horns and jaw survive at 20,000 triangles. To fix in the build, no credits: far too pale (darken to near black), the head is small from the front (enlarge it a little), the tail bends to one side and curls at the tip.
- Model approved ("Rig the Wyrm").
- Wings: built in code (v1.93, `art/pipeline/wyrm_build.py`), Cast lineup only. Approved ("Approve the wings"). Preview `art/reference/wyrm-wings-preview.png`.
- Body: jaw, throat light, walk, every attack, flight and death built (v1.94), Approved ("Approved"). Preview `art/reference/wyrm-lineup-preview.png`.
- Real fight: since v1.95. Preview `art/reference/wyrm-fight-preview.png`. Left: his playtest, then remove the painted sheets.
- Rig: done (5 credits), Meshy task `01a2be90-4c43-7623-892e-f62fce21c7f7`, four-legged, with a walk (0.67 s) and a run (0.38 s). Approved ("Build the wings"). Files: `art/models/wyrm-rigged.glb`, `-walk.glb`, `-run.glb`; preview `art/reference/wyrm-rig-preview.jpg`. 44 bones. Tested in seven poses (rest, bite, head turned, head drawn back, tail sweep, legs tucked, crouch): nothing tears, and the neck and tail bend cleanly (99% of edges stretch under 1.25 times, 1.44 with the legs tucked). The skull turns on `neck2`, not on `head` (that bone only holds the nose); `neck_04` holds nothing. No jaw or wing bones: Claude adds them. The walk crouches and pulls the neck low, so it needs the neck raised and its steps slowed for his weight. No more credits are planned.

Chapter 6's main boss (Stormcrown Ruins), and the last main boss that is still a flat painted sprite. This changes how he looks. His fight stays as it is.

## Who he is (lore bible, approved)
"The Storm Wyrm, Eater of Names. Born in the eye of the storm when the Eclipse came: the bargain's collector. It takes names, which is why the hollow forget themselves."

- Fenwick: "The Wyrm collects what the bargain is owed. Names, mostly. It starts with yours."
- After it falls: "Fenwick. I remembered it this morning, all on my own."

So he is **a debt collector the size of a church**: patient, thorough, not angry.

## What's good and what's wrong today
Alonzo's concept (`art/reference/storm-wyrm.webp`) is strong: near-black hide, bone horns and claws, torn wings, blue lightning down the spine. **All of that stays.**

- He is a dark shape in a dark arena. When he flies he almost vanishes against the ruins.
- He is always drawn from the same side. His tail sweep hits *behind* him, but you can't see which way behind is. His back view is a stand-in.
- His breath is orange fire, though he is a storm dragon with a blue throat.
- Nothing about him says he eats names.

## The design
One line: **a black iron dragon with the names it has taken written across its wings in light.**

- **Shape:** as in the concept: long neck, horned head, four legs, two huge torn wings, long tail.
- **Hide:** blackened iron, bone horns, claws and back spines. Lightning runs down the spine to the tail tip.
- **Wings:** the struts are curved like cathedral arches. Between them, rows of short broken marks glow like lines in a ledger. In phase 1 most are dim and a few bright. The marks are not real letters.
- **One accent colour:** pale blue-white. Attack warnings stay red.
- **Breath and flight fire:** the same flames in blue-white. Only the colour changes.

### Phase 2
Every name lights at once and lightning jumps between the wing tips.

### One detail that needs a yes: the names
**The names he has eaten are written on his wings, and when he dies they lift off and leave.** It shows his title without any text, it sets up Fenwick getting his name back, and it lights the wings in a dark arena. It is new story, so it goes in only if Alonzo wants it. Without it the wings get glowing struts and no marks.

### Looking like others
- **The Seraph** also has big wings. Hers are feathers, solid and pale; his are dark skin with light on it.
- **The Kite Knight,** in the same chapter, has kite wings and lightning, but is a small man on foot.
- **The Slag Hound** also has four legs and a glowing tally, in orange and on its flank.
- **The ice path** is pale blue too. His light must stay thin lines and sparks, never solid blocks, so nobody mistakes it for an ice wall. To be checked in a fight with ice up.

## The fight: no changes
Same moves, damage, timing and hit area. The model has to cover: walk, bite, tail sweep, breath, calling the storm, wing blast, the lightning rings, stun and death, plus the whole flight: take-off, climb, glide, the hang before the strafe, the strafing run, and landing.

- The game already tracks his wing beat, banking and pitch in flight for the hidden old 3D figure. The new model can use those directly, so he will lean into turns.
- The breath must leave his real mouth, whichever way he faces.
- The tail sweep will finally be a real tail swinging round. The warning on the floor still decides where it hits.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body, neck, head, legs, tail | Meshy | needs a proper sculpt |
| Skeleton for the legs, body and jaw | Meshy's four-legged rig | worked for the Slag Hound |
| Extra bones along the neck and tail | Claude, in code | a hound's rig has too few to coil and sweep |
| Wings and the names | Claude, in code | Meshy would make one lump that can't fold |
| Lightning, eyes, throat | Claude, in code | must brighten with each attack |
| All poses | Claude, in code | timed to the hits |

## The picture Meshy needs
> Full body creature, a huge wingless dragon made of blackened iron scales, standing square on all four legs, seen from the front at a three-quarter angle, all four legs clearly separated, long neck raised, horned head facing forward, jaw slightly open, long thick tail stretched straight out behind and held off the ground, bone-coloured horns, claws and back spines, plain smooth shoulders. Gothic, ancient, solemn. No wings, no lightning, no glow, no rider, no smoke. Plain grey background, even lighting, no ground.

Check before making the model: four separate legs, tail clear of the legs, jaw open, shoulders bare for the wings, head big enough to read at phone size.

## Cost
Balance checked 2026-12-28: **3,164 credits.**

| Step | Credits | How sure |
|---|---|---|
| Picture | 9 | paid this for the last four bosses |
| Second picture, if the first misses | 9 | same; all of the last four bosses needed one, and the Colossus took three |
| Textured model | 30 | paid this for the last four bosses |
| Four-legged rig | 5 | paid this for the Slag Hound |
| **Expected** | **about 53** | 44 if the first picture is right |

**Limit: 75 credits in all.** Each step is shown before the next one is paid for. These are prices already paid, not a new quote.

## Risks
He is the hardest of the six.

- **The rig may not understand him.** A dragon's neck and tail are far longer than a wolf's. If it fails, Claude builds the skeleton in code, as for the Seraph's wings and the Wraith's robe: no more credits, more work.
- **Wings as thin skin** can tear or flicker when turned to cubes. They get shown first, still, folded and beating, before anything else.
- **The names can turn to noise.** The sketch says big, few and in rows works, and that on a phone they read as rows of light, not as writing.
- **Size.** With wings open he may push the camera back or slide under the name bar. Wings half folded on the ground, open only in the air and for the wing blast.
- **Weight on the phone.** He is the biggest model yet, so he needs the tightest limit on cubes. Measured against the Seraph's 14,535.

## Loading
His two sheets are 1.67 MB today. The other 3D bosses are 134 to 222 KB each, plus a small still as backup, so players should download over 1 MB less.

## Order of work
1. Alonzo approves this brief and says yes or no to the names.
2. The picture, then the model, then the rig, each shown first.
3. The wings on his body, shown first. **Approval.**
4. All of him in the Cast lineup, both phases, with a small file. **Approval.**
5. His real fight, tested in both layouts.
6. The old sheets are removed.
