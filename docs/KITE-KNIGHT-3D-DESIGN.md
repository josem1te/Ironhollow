# The Kite Knight: 3D model and fight brief

Chapter 6's side boss (Stormcrown Ruins), as a live 3D model through the same pipeline as the Warden, the Oath and the Gravedigger.

## Status (2026-12-27)
Alonzo: "start on the Kite Knight next". The build method is decided; the fight below is a **proposal** until Alonzo approves it.

## Who the rider is (lore bible)
"The Kite Knight rides the storm's edge." Beating them gives the fragment "A storm-rider's tether": frayed leather with one name written on it many times, each fainter, until the last is only a mark. The Storm Wyrm eats names; this rider kept writing theirs down so they wouldn't lose it. No pronoun is set in the story, so the game text says "the rider" or "they".

## What carries from the concept (`art/reference/kite-knight-concept.webp`)
- Blackened, layered plate; horned helm with nothing but dark inside.
- Two huge torn wings, half bat wing and half ripped kite cloth, with blue lightning crawling along the edges.
- Ragged cape in the same torn cloth.
- A long, broad curved greatsword with lightning in the blade.
- Always half in the air, leaning into the wind.

## Who makes what
| Part | Who | Why |
|---|---|---|
| Body: armour, horned helm | Alonzo, in Meshy | needs a proper sculpt |
| Wings | Claude, in code | a Mixamo rig has no wing bones; built here they get their own, so they can beat, fold, spread and tear |
| Torn cape | Claude, in code | hangs from the shoulders and moves with the wind |
| Greatsword | Claude, in code | bound to one hand bone, so it can't go floppy |
| Lightning, eyes | Claude, in code | flickers and brightens before attacks |

## The picture Meshy needs
The concept can't be used as it is: wings, cape and sword would fuse to the body. Make a new image from it with this prompt:

> Full body character, front view, neutral A-pose, arms held away from the body, empty open hands, feet apart. A knight in blackened, battle-worn layered plate armour with heavy ridged pauldrons, a closed helm with two long curved horns sweeping up and back, black emptiness inside the visor. Slim waist, long legs, armoured boots. No wings, no cape, no weapon, nothing in the hands. Plain grey background, even lighting, no ground, no particles, no lightning, no glow.

Check before making the model: hands empty, both legs fully visible, nothing hanging from the back.

## Meshy settings
- Remesh to about **10,000 triangles** (the Gravedigger's count; the wings add more), **with texture** if possible.
- Auto-rig and export as with the Gravedigger (Mixamo, FBX in a zip).

## Animations
**Needed: the rigged model with any one clip.** The rig's bone names match the Oath's and the Gravedigger's, so their clips can be carried over for a first version, and the dive and hover poses can be made in code.

Better with their own, in this order:
| Use | What it should look like | Search words |
|---|---|---|
| hover | floating, legs trailing | "float", "fly", "hover" |
| sword combo | two or three big one- or two-handed cuts | "weapon combo", "slash" |
| death | falls and stays down | "dead", "dying" |
| hit | knocked out of the air | "falling", "hit reaction" |
| walk or run | light and quick | "run", "sword walk" |

## Colours
Near-black steel with cold grey edges, brightened for the Stormcrown's dark sky. Lightning is **blue-white**. Never red: red on the floor means "attack coming" in every arena, and the Wyrm's warnings there are red.

## The fight (proposal)
Fast and light, about **height**: in the air the rider is hard to reach, and you win by bringing them down. Kept apart from Ser Fenwick (three lightning dashes) and the Storm Wyrm (thunder rings), who share this chapter.
- **Falling blade:** the rider climbs out of sight and a shadow follows you, then stops. They drop on it sword first, and the blade sticks in the stone. That is the big opening.
- **Passing cut:** a low swoop straight across the arena along a marked line. Parryable; a perfect parry knocks the rider out of the air.
- **Storm cuts:** two quick sword swings on the ground, both parryable.
- **Wing beat:** a gust that shoves you back, dangerous near an edge. Roll through it, or raise a wall and stand behind it.
- **Signature, the Kite Line:** the rider hooks a leather tether to you and climbs like a kite. Lightning gathers at the top and runs down the line after about three seconds. **Raise an earth wall between you to cut it**, or run in close so the line goes slack. The first attack in the game that your walls answer directly.
- **Low health:** the storm tears a wing off. No more flying, but on the ground they are faster, chain three cuts, and the blade leaves sparks on the floor.

## When it's ready
Send the zip. Claude adds a bake page, exports `game/kiteknight3d.json` and builds the fight (`SIDES` entry `kite`, now `soon:1`). That makes six of the seven fragments; only the Slag Hound is left before the Last Bell can be reached.
