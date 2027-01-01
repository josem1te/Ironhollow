# Character style: one look for every character

§49a, 2026-12-30. **Status: approved by Alonzo 2026-12-30 ("I like it") for Vael and the Hollow Warden, and live for players since v2.24. The rest of the cast followed one by one, and since v2.44 (2027-01-01) everyone except the souls at the fire is in the style.** Wren, Isolde and Ashka were approved the same day and are live since v2.26. The Magma Colossus was approved the same day and is live since v2.28. The Pale Wraith was approved 2026-12-31 and is live since v2.30.

Looks only. Moves, timings, damage, health, parry windows, warning shapes, saves, grades, fragments and locks are not touched by anything here.

## Why the cast looked clunky (measured)
| | Vael before | Warden before | Both now |
|---|---|---|---|
| Size of one block | .04 (0.6 screen pixels, so about 4 in 10 of his pixels were dropped and he shimmered when moving) | .138 (2 screen pixels) | **.08 (just over 1 screen pixel)** |
| Outline | 1 of his small pixels | a quarter of a block | **one block** |
| Edge light | none in fights | bright, twice as thick as his outline | **one block, same side** |
| Scanlines | none | strong | **the same light ones** |
| Colour under red arena light | kept his own | went pink | **both keep 80% of their own** |
| Standing pose | 5 a second | smooth, 60 a second | **6 a second** |

## The spec
Sizes are in world units. A hero is about 2.7 tall and a phone in portrait shows about 15 pixels per unit.

1. **Block:** .08 for everyone, however big they are. A big boss gets more blocks, not bigger ones.
2. **Outline:** one block thick, near-black `#07050a`, all the way round, against any floor.
3. **Palette:** blackened iron first (`#15151b #25262f #3c3e4b #626776 #a0a6b6`), then dark cloth (`#1a1119 #2b1a25 #402633`) and dull bronze (`#33261a #6a4a2c #a8763c`). **One bright accent per character.** Saturated red belongs to attack warnings and nothing else: not cloth, not eyes, not phase 2.
   - Vael: pale gold (visor and the crown on his cape). The Warden: the amber eclipse in his chest; in phase 2 it burns white-gold.
4. **Shape:** head with crown or helm 25 to 33% of standing height. Shoulders 45 to 55% of height. A held weapon 50 to 60% of its owner's height.
5. **Edge light:** from the upper left of the screen, one block, in the arena's tone, full strength (half on a fallen boss).
6. **Body light:** 80% the character's own colours, 20% the arena's. Brighter toward the upper left and on top faces, in 10 steps rather than a smooth blend.
7. **Shadow on the floor:** soft oval, 1.4 times the shoulder width, 77% as deep as it is wide, 64% dark, square to the camera.
8. **Movement:** standing 6 poses a second, walking and running 12. **Attacks, stuns and deaths keep their full rate**, because players time parries by them.
9. **Scanlines:** every other line 12% darker, the rest 4% lighter.
10. **Thin parts** (antlers, halo, stakes; added v2.25): no edge light where a part is less than about four blocks thick, only its dark outline, and gaps between two points stay open. Without this they turn into pale blobs.
11. **Colours that lean toward iron** (added v2.25): each hero's own cloth and armour moves 20 to 30% toward blackened iron at the same brightness. Colours picked in the Armory are never changed.

All numbers live in `STY` in `game/index.html`.

## Rules that could not be applied
- **Weapon length, on the Warden.** He holds no weapon; his stone fist is it. The rule is left off him rather than bent to fit. Any boss without a held weapon will be the same.
- **Block size, exactly .08, on the Warden in fights.** The harder tiers make him bigger on purpose and his blocks grow with him: .075 on the easiest tier, .084 in the middle, .091 on the hardest. Fixing it exactly would mean a separate set of blocks per tier.
- **Edge light at one block, on the Warden's legs and right side.** Light from the upper left doesn't reach them, so against dark floor only his outline marks that side. That follows the spec; it is a little less bright than the all-round edge he has today.
- **Isolde's halo** keeps its ring and main points, but the finest shards on one side run together at this block size.
- **Head size on Wren, Isolde and Ashka**. Antlers, halo and stakes are part of their outline, so measured with them their heads are over the 33% limit. Without them they look about right, but I judged that by eye, not by measuring.
- **Weapon length on Isolde and Ashka**. They cast with their hands and hold nothing at rest.
- **Shoulders on the Magma Colossus**. They are 68% of his height, over the 55% limit. That width is his approved shape, so it stays.
- **Head size on the Magma Colossus**. His face is 30% bigger, about 24% of his height with the hood above it. Any bigger and it covers the furnace.
- **Weapon length on the Magma Colossus**. He fights with his fists.
- **Iron and cloth shades on the Pale Wraith**. She is pale by design, so her robe, veil and hands use their own linen and bone shades (five each). Only her coffin lid uses the shared iron.
- **Iron and cloth shades on the Demon King** (approved 2026-12-31, live since v2.32). His hide, fur, claws and robe use their own ashen, grey, bone and dark violet shades (five each, four for the robe). His crown uses its own near-black iron with a bronze band.
- **Iron and cloth shades on Ser Caspian** (approved 2026-12-31, live since v2.40). His plate is pale silver by design, so it uses five silver shades of its own, with slate hair, an ivory mask and linen cloth. The suit under the plate uses the shared iron.
- **Exact block size on the painted side bosses and the drawn knights** (approved 2027-01-01, live since v2.44). They are flat pictures, so a block is two picture pixels: .059 on the Acolyte, .066 on the Toll Collector, .069 on the Choir, about .1 on the drawn knights.
- **Head size and proportions on the painted side bosses.** The spec's bigger heads would need new paintings, so theirs stay as painted.
- **Pale edge light on rags and spears of the painted side bosses.** Left off thin parts, or the whole figure turns into white crumbs.
- **Iron and cloth shades on Elian, the Kite Knight, the Slag Hound, the Drowned Hart and the Gravedigger** (approved 2027-01-01, live since v2.44). Each has its own materials (linen, wing skin, mane, moss and bark, felt) with a few shades each.
- **Iron and cloth shades on Ser Fenwick** (approved 2026-12-31, live since v2.42). His plate is storm navy by design, so it uses five dark navy shades of its own, with worn silver edges, a navy plume and a navy cloak with ash-grey strips. The suit uses the shared iron.
- **Iron and cloth shades on the Crimson Seraph** (approved 2026-12-31, live since v2.34). Her feathers use five bone shades, her ribbons run from ash black to pale linen, and her trim stays gold.
- **No red in phase 2, on the Crimson Seraph.** Her soaked wings are Alonzo's pick and her name, so they stay, in a dull dark crimson that is darker than any warning.
- **Iron and cloth shades on the Storm Wyrm** (approved 2026-12-31, live since v2.36). His wing skin uses five slate-blue shades of its own, and his horns, neck plates and claws four old bone shades. His hide is the shared iron.
- **The Oath Unbroken** (approved 2026-12-31, live since v2.38). Shared iron and bronze, a violet-black cloak, and aged gold (the Seraph's trim shades) for the crown only, plus a dim version on his sword hand. His crown and eyes are built separately on his head, on the same block grid.
- **Head size on the Storm Wyrm.** Only 12% bigger, because the model's head was already enlarged when he was built.
- **Head size on the Crimson Seraph.** Only 12% bigger, because her helm was already about a quarter of her height.
- **Clean silhouette on the Pale Wraith**. Her hem keeps breaking into loose blocks, because that is her approved look.
- **Shoulders on Vael.** His cape hides them from most angles, so his cape width counts as his shoulder width (51%).

## What changes about looks already approved
- The Warden's **red tabard is now dark wine**, and his **phase 2 is white-gold instead of red** (rule 3).
- The Warden's **head is 25% larger** (rule 4: it was 22% of his height, now about 26%).
- Vael loses some **fine detail in his armour** in exchange for a steadier, bolder shape (rule 1).

## Pictures
`art/reference/style-lock-colour.png` (before on top, after below), `style-lock-grey.png` (the same in greyscale), `style-lock-fight.png` (portrait lineup and a real fight). Wren, Ser Caspian and the Magma Colossus are untouched in all of them.

## See it on the phone
All four heroes wear it everywhere and the Warden wears it in his fights. To compare: Settings, Developer mode on, then Cast lineup, **Style proof**: "Colour" turns colour off, and the Settings switch below brings back the old look. The switch is "Character style (heroes and the Warden)" in Settings.

In the painted hub rooms the heroes keep the blocks and outline but not the edge light, scanlines or shadow rules: those rooms light them from their own fires.
