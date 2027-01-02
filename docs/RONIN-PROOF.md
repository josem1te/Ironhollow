# The ronin proof (§52), v2.69, 2027-01-02

**Status: live since v2.70 as the second Hunt (Alonzo: "As a hunt").** Not in the hub yet. What follows describes the v2.69 proof.

To fight him: Settings, Developer mode, "Fight the Masterless (test)".

The picture `ronin-gatekeeper-concept.webp` was not in the first message, so v2.69 was built from the written brief alone. It arrived on 2027-01-02 (`art/reference/ronin-gatekeeper-concept.webp`); his look after it is live since v2.72.

## Names and lines (DRAFT, need Alonzo's approval)
| What | Draft | Other choices |
|---|---|---|
| Fallen name | The Masterless | The Quiet Blade; The Unsworn |
| Epithet | He Who Waits to Draw | Last Courtesy of the Ford |
| Phase two | The Cut Without End | The Unsheathed |
| First draw | One Clean Death | The Courtesy |
| True name (hub, not wired) | Ser Corwen of the Reeds | Ser Ansel of the Ford |
| Place | The Reed Ford | The Last Crossing |
| Card line | "He swore no oath and served no king. The dying used to ask for him by name." | |
| Dying line | "There. That one... was clean." | |

## Where he belongs
The six vows, bosses and fragments lock together, so he can't be a seventh gatekeeper on the vow path. He fits as a **Hunt** (`CHAPTERS-PLAN.md`): he swore nothing, so no vow covers him.

## The fight
- He walks with the sword sheathed. Only a draw hurts, and a glint at the hilt marks the moment to parry.
- **One Clean Death:** he holds the draw for one of three lengths, never the same twice running. This punishes early parries.
- **Step-draw:** a fast line toward you. **Two cuts:** a draw and a wider return cut.
- **Half health, every difficulty:** silence, he twists out of shape against the eclipse, seven blades open behind him, and the bar takes his second name.
- **The Cut Without End (phase two):** five cuts across the floor, one after another. Dodge these; they can't be parried.
- Death: dying line, then his soul leaves and he comes apart into pale gold blocks.

## Reused
Parry, perfect parry, riposte, poise, red warnings, the hush and its name change, name cards, soul release, the knights' packed 3D format and player, the shared character style, practice mode, the v2.57 toughness rule.

## Built new
His model (made in code, no Meshy credits), four moves and the change, the Reed Ford arena (flowing channel, 558 reeds that bend and can be cut, swaying lanterns, rags and chains, 20 candles that can be cut, ash, a silent bell, the eclipse), the come-apart effect, a quiet music theme and three sounds.

**Why 3D and not a sprite:** every other gatekeeper is now a 3D model drawn as cubes, and the phase-two twist needs real joints.

## Compromises
- His mask is plain and small in the fight. It reads as a pale shape.
- With the phone sideways, the eclipse rim passes behind his name for about a second during the change.
- The flowing water is scenery and does not slow you.
- The Echo does not know his moves. Practice fights have no Echoes; this is needed before he goes on the map.
- Hub body, journal entry, map place and rewards are not built, as asked.

## Checked
Full scripted fights as all four heroes, on Initiate, Knight and Hollow, at 390x844, 844x390 and 740x360. Parry on every draw. Retry, losing, quitting during the change, breaking his stance during the change. The button is hidden with Developer mode off. All 18 existing foes: health, poise, speed, wind-ups and warnings identical to v2.68. No page errors. His scene draws fewer triangles than the Drowned Forest (about 131,000 against 344,000).

**Not checked:** a real phone, how he sounds, and whether the three draw lengths feel fair to a person.

## Files
`game/index.html`, `game/ronin3d.json`, `game/ronin3d_rp.bin`, `art/pipeline/ronin_build.py`, `art/reference/ronin-proof/`, this file.

## Addendum §53, animation principles (v2.72, Developer mode only)
| Rule | Before | Now |
|---|---|---|
| Wind-up | sank slowly the whole time | sinks in the first third, then holds still |
| Strike, freeze | no freeze | blade held at full stretch for 0.14 s |
| Follow-through, return | there | kept, same length of opening |
| Cloak lag | swung with the body | 3 to 5 frames behind at 60 frames a second, more toward the tips; still moving in the freeze |
| Slash arc = hitbox | thin arcs, gold one slightly narrow | the exact sector that hurts; the passing cut is as wide as its warning |
| Flash | red burst on the hero | white and gold. The hero still turns red and the damage number stays red, as in every fight |
| Dash-in | walked in | one dash before the first draw, then the normal wind-up |
| Stillness | circled you | stands still between exchanges |
| Shadow | faint on this floor | darker. No reflection: the floor is dry stone |
