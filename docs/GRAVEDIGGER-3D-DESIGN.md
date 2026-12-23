# The Gravedigger: 3D model and fight brief

Chapter 3's side boss (Vale of the Dead), as a live 3D model through the same pipeline as the Warden (v1.22) and the Oath (v1.23).

## Status (2026-12-23)
Alonzo chose "a missing side boss" as the next 3D boss. The Gravedigger is Claude's pick of the three; the fight below is a **proposal** until Alonzo approves it.

**Why him first:** his concept already exists (`art/reference/gatekeepers/gravedigger-concept.webp`), and he stands on two legs, so Meshy's auto-rig and Mixamo clips fit. The Slag Hound has four legs (Mixamo is humanoid only). The Kite Knight flies and has wings that a humanoid rig has no bones for.

**Model (2026-12-23):** Alonzo's textured Meshy model has empty hands; Claude builds the spade and coffin in code (`art/pipeline/gravedigger3d_bake.html`). Hands are mirrored from the concept: spade right, coffin left, to fit Mixamo's clips. Preview: `art/reference/gravedigger-3d-preview.png`.

## Who he is (lore bible)
He "digs graves that won't stay closed". The Mother of Graves sealed every grave in the vale on the night of the bargain; he keeps digging anyway. Beating him gives the fragment "A spade that never dulled" (already written in `STORY`).

## What carries from the concept
- Huge, stooped body in a rotted long coat, rope and chains across the chest.
- Wide torn hat with the face lost in shadow, two pale green eyes.
- **Coffin** with an iron cross on his right arm (left side of the picture), carried like a tower shield.
- **Broad rusted spade** in his left hand (right side of the picture), a long haft and an axe-wide blade.
- Small green grave-lantern at the belt.

## The picture Meshy needs
The concept can't be used as it is: the coffin covers his arm and leg, and the spade rests against his boot, so both would fuse to his body. Make a new image from the concept with this prompt:

> Full body character, front view, neutral A-pose, both arms held well away from the body, feet apart. Huge gravedigger in a rotted long coat with rope and chains across the chest, wide torn brimmed hat, face in black shadow. His left hand holds a long broad rusted spade upright, clear of the leg and body. His right forearm carries a tall wooden coffin with an iron cross like a shield, held out to the side with a clear gap between coffin and body. Coat ends at the knee, both legs fully visible. Plain grey background, even lighting, no ground, no particles, no glow.

If the coffin still fuses to him, make the image **without the coffin** and make the coffin as a second small Meshy model (about 2,000 triangles). Claude can attach it to his forearm in the bake.

## Meshy settings
- Remesh to about **20,000 triangles**. No texture needed.
- Auto-rig, as with the Oath. Floppy spade or coffin is fine: the bake ties each one rigidly to a single bone.

## Colours (done in code)
Grave-soil brown coat, grey-brown wood, dull iron, rust on the spade. Eyes and lantern pale green. Keep the green small: the Vale is lit teal, and bright pale shapes there read as attack warnings.

## Animations
| Use | What it should look like | Search ideas |
|---|---|---|
| idle (needed) | heavy, stooped, slow breath | "Zombie Idle", "Great Sword Idle" |
| walk (needed) | slow trudge | "Zombie Walk", "Great Sword Walk" |
| overhead (needed) | spade raised and driven into the ground | "Great Sword Attack", "Axe Attack Downward" |
| swing (needed) | wide flat sweep | "Great Sword Slash", "Axe Spin Attack" |
| death (needed) | drops to his knees and falls | "Kneeling Death", "Falling Down" |
| dig (bonus) | digging stroke | "Digging", "Dig And Plant Seeds" |
| guard (bonus) | arm up behind a shield | "Shield Block", "Block" |
| stagger (bonus) | knocked back | "Hit Reaction" |

## The fight (proposal)
Slow and heavy, about control of the ground. Same health band as the other side bosses.
- **Spade slam:** slow overhead. It sticks in the soil for a moment, which is the big punish window.
- **Sweep:** wide flat swing, parryable.
- **Coffin guard:** he plants the coffin and takes very little damage from the front. Get round him, or kick to break it.
- **Signature, Open Graves:** he drives the spade in and three graves open, one after another, the first under the hero. Each is marked before it opens. Standing in one when it opens hurts and holds the hero briefly.
- **Low health:** the coffin breaks. No more guard, but he swings faster.

## When it's ready
Send the rigged FBX and the clips. Claude adds a bake page, exports `game/gravedigger3d.json`, and builds the fight (`SIDES` entry `grave`, now `soon:1`). Meshy credit is already noted for the game's credits.
