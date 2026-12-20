# The Oath Unbroken: 3D model design brief

The finale boss as a live 3D model, through the same pipeline as the Hollow Warden (v1.22: Meshy model, Mixamo-named rig, `B.exportLive()` on the bake page, drawn live in the fight).

## Decision (2026-12-20)
Alonzo chose **art/reference/voxel/vael-voxel-concept.webp** as the Oath's design (the crowned dark knight with the sword and torn red cape), coloured **black and gold**, as the story says ("the King's black and gold"). Earlier this image was set aside as "too Vael-like" for the Warden; for the Oath the likeness is the point: Vael's own vow, crowned and turned against him.

**Gold versions (2026-12-20):** `oath-gold-front-concept.webp` (smooth render, hands resting on the planted sword) and `oath-gold-back-concept.webp` (voxel, sword held at his right side) are the colour and detail target. The front pose can't be rigged as it is (the planted sword joins his hands and legs into one shape), so the Meshy source needs the back view's sword pose seen from the front.

**Meshy source (2026-12-20):** `oath-3d-model-source.webp`: front view, sword in his right hand point down and clear of his leg, arms off the body, feet apart. Use this one for image-to-3D.

## Who he is (from the lore bible and `STORY`)
**The Oath Unbroken / What Vael Swore · Finale.** Not a person: the vow Vael made to the King, given a body. He fights like a knight because Vael does. Dying line: "We meant it. Didn't we?" Fought in the sky arena (v1.16), with the falling floor in phase 2 (v1.17).

## What carries from the concept
- **Crown of broken spires** on a closed great-helm, two points of light in the visor. Echoes the Warden's crown: first and last boss share it.
- **Spiked layered pauldrons**, plated knight body, chains crossed at the waist.
- **A long straight greatsword** held low in his right hand, gem in the guard, a glowing crack down the blade.
- **Torn cape** sweeping behind and to his left.
- About 2.5x the hero's height, like the Warden (`W3L.sc` per model).

## Colours (done in code, like the Warden: Meshy's free tier gives no texture)
- Armour: blackened iron. Trim, crown edges, guard and gem: **gold**.
- Cape: deep **royal black-gold**: black cloth with a gold-lined edge (not red).
- Light: eyes and the blade crack **pale gold**. The concept's red becomes gold everywhere.
- Phase 2: the light turns **eclipse white-gold** and brightens; the sky arena's dawn does the rest. No red, so his warnings stay readable.

## For Meshy
- Image-to-3D from `vael-voxel-concept.webp`. Same settings as the Warden's third try: **remesh to about 20,000 triangles**.
- **Sword:** keep it in his hand in one mesh. If the rig fuses it to his leg (it hangs close), regenerate from an arms-out pose.
- **Cape:** check the walk preview for stretching between his legs, as with the Warden's tabard.
- **Rig:** Meshy auto-rig with Mixamo bone names (as the Warden), so any Mixamo clip downloaded "Without Skin" fits.

## Animations
| His move | What it should look like | Mixamo search ideas |
|---|---|---|
| idle | upright, sword low, slow breath (not a crouch) | "Sword And Shield Idle", "Great Sword Idle" |
| walk | measured knight walk | "Great Sword Walk", "Sword And Shield Walk" |
| swipe | wide one-handed slash | "Great Sword Slash", "Sword And Shield Slash" |
| slam | sword raised two-handed, driven down | "Great Sword Jump Attack", "Two Hand Sword Attack" |
| dash | lunge forward, thrust | "Great Sword Run", "Stable Sword Lunge" |
| leap | jump, crash down | "Great Sword Jump Attack" |
| nova / cast / omens | sword raised, power gathers | "Great Sword Casting", "Power Up" |
| stagger | knocked back | "Great Sword Impact", "Hit Reaction" |
| death | falls to his knees | "Great Sword Death", "Kneeling Death" |

First proof: **idle, walk, swipe, slam and death**. The rest borrow until they arrive.

## When it's ready
Send the remeshed, rigged FBX and the clip FBXs. Claude adds an `oath` model to the bake page, exports `game/oath3d.json`, and generalises the Warden's live 3D code (`W3L`) to a second boss. Meshy credit already noted for the game's credits.