# Ironhollow — sprite art prompts for Claude

Attach the two reference images (the dark knight sprite + the eclipse cathedral scene) to the first prompt.

## 0. Order to run these — don't paste them all at once

Each pass touches different systems, and stacking them makes bugs impossible
to trace. Run one, playtest on your phone, then move on:

1. **Back up the current working build first** (keep the original zip untouched).
   Every pass below rewrites the single HTML file.
2. ~~**§1 Vael sprite proof**~~ — done Dec 15. Verdict: reads too flat/2D,
   sword barely animates.
3. ~~**§7 Route B test**~~ — tried Dec 15. Verdict: 3D knight (and the other
   characters) read clunky. Direction pivoted Dec 15 to **everything
   code-drawn 2D, HD-2D style** (§9/§10). §7/§8 stay in the pack as the
   revert path only — don't run them unless the 2D direction fails.
4. ~~**§10 Phase 1 — all four heroes**~~ and ~~**Phase 2 — all six bosses**~~
   — done Dec 15 (v0.13, 2,385 lines, Cast lineup viewer, Bosses 2D/3D
   toggle). Claude's own compromises: telegraphs render under sprites,
   sprite sheets build on first appearance (~0.5s hitch, Wyrm ~1.5s),
   bosses face left/right only, Seraph's giant avatar still 3D. Alonzo's
   verdict: Storm Wyrm and Crimson Seraph designs aren't clean yet.
5. **§11 Fix pass (current step)** — telegraphs above everything, preload
   all sprite sheets at the menu, Wyrm + Seraph redesigns. Approve both
   in Cast lineup before anything else. Don't paste §12 in the same breath.
6. **§13 Demon king swap + boss movement** — demon king replaces the Ashen
   Beast (Alonzo's call, Dec 15), boss back views / fluid 2D movement,
   Wraith scale-down, landscape menu. Run after §11, *before* §12, so the
   lore bible is written for the final six-boss roster and Claude doesn't
   invent lore for a Beast who's already cut. Attach
   `concepts/demon-king-concept.webp`.
7. **§12 Story — lore bible only, before Phase 3.** Get the 1–2 page lore
   bible proposed and approved *before* the worlds are dressed, so each
   arena's landmark/props encode the story (the eclipse bell, what each
   boss guards) instead of getting lore bolted on after. No code in this
   step — if Claude starts building delivery systems, stop it.
8. **§10 Phase 3 — six worlds**, one arena at a time, each with its own
   backdrop/props/fog/light/particles, now informed by the approved lore.
   Floor stays 3D. Lantern Street is now the demon king's arena — let the
   lore bible decide whether it stays a foggy Victorian street or goes
   darker (burned, molten cracks in the cobblestone).
9. **§12 delivery systems** — boss intro cards, item lore, death screen,
   memory fragments, NPC echoes, opening panels. Only after Phase 3, so
   story code doesn't interleave with world code in the same outputs.
10. **§4 Game-feel pass** — Vael first, config block, then per-hero
   identities, once the cast and worlds are the ones you're keeping.

If a pass breaks something, you still have the backup and you know exactly
which prompt did it.

## 1. Master prompt — art direction + implementation

```
I'm attaching two reference images for the art direction I want for Ironhollow.
The look: detailed dark-fantasy pixel art, Terraria-vanity-item level of detail —
chunky visible pixels, near-black desaturated armor with subtle rim light, tattered
capes, one saturated accent color per character (crimson for Vael), gothic eclipse
mood. Palette anchors from the game: background #120c14, gold #e8c25a,
Vael crimson #e0404e.

Right now the heroes are 3D Three.js models. I want to switch hero rendering to
2D pixel-art sprites inside the existing isometric arena:
- Each hero is a sprite sheet with animation rows: idle (4 frames), run (6),
  attack combo (3 swings), charged heavy (3), dodge roll (4), hurt (2), death (4).
- Render as camera-facing billboards (THREE.Sprite or a plane that copies camera
  quaternion) standing on the arena floor, with a soft blob shadow under each.
- Flip horizontally based on movement/facing direction instead of separate
  left/right art.
- Nearest-neighbor filtering everywhere (texture.magFilter = THREE.NearestFilter)
  and image-rendering: pixelated so pixels stay chunky, never blurry.
- Keep all existing combat, hitboxes, HUD, bosses and arenas untouched — this is
  a rendering swap for the heroes only. Bosses stay 3D for now.
- Scale sprites so a hero is roughly the same on-screen height as the current
  3D model, feet anchored at floor level.

For the sprite art itself: if you can't generate images, draw each frame
programmatically on an offscreen canvas from pixel maps (string arrays + palette)
at a base resolution around 64x80 per frame, then upscale with nearest-neighbor.
Prioritize silhouette readability at small size: crown/hood/hat shape, cape or
cloak mass, oversized weapon. Detail comes from 3-4 shade steps per material,
not noise.

Start with Vael only, wire him in fully, and show me before doing the other three.
```

## 2. Per-hero sprite prompts (use after Vael works)

Vael — fallen knight:
```
Vael sprite sheet, same style/palette as the reference knight: blackened plate
armor, spiked crown fused to the helm, long tattered dark cape, oversized
greatsword with a crimson glowing edge. Accent color #e0404e only on the blade
edge and a faint chest glow. Rows: idle 4, run 6, attack 3 swings, charged
heavy 3, dodge roll 4, hurt 2, death 4. Transparent background, consistent
64x80 frames, feet on the same baseline in every frame.
```

Wren — storm ranger:
```
Wren sprite sheet, same dark pixel-art style: hooded tracker in deep green-black
leathers (#2c4a36), weathered cloak, longbow with a faint storm-blue string
glow, quiver on her back, lightning-scar accent. Accent: electric blue-white.
Same rows/frame sizes/baseline as Vael.
```

Isolde — frost mage:
```
Isolde sprite sheet, same dark pixel-art style: exiled frost mage in deep
indigo robes (#1f2c6a) with pale ice trim, tall pointed hat or hood, staff
topped with a frozen shard, frost trailing from her hem. Accent: pale ice
#9fe6ff. Same rows/frame sizes/baseline as Vael.
```

Ashka — fire mage:
```
Ashka sprite sheet, same dark pixel-art style: ash-born mystic in charred
black-red robes (#1c1216 / #c8321e), ember cult mask or hood, staff or censer
with live embers, hem smoldering. Accent: ember orange-red. Same rows/frame
sizes/baseline as Vael.
```

## 3. Boss pass (later, once heroes look right)

```
Now apply the same sprite treatment to the bosses, one at a time, starting with
The Hollow Warden: massive stone golem in the reference style — cracked dark
stone, eclipse-red core glow, gothic cathedral motifs carved into the body.
Boss frames ~160x160, rows: idle 4, walk 6, each attack telegraph + strike,
stagger 2, death 6. Keep poise bar, HP bar and attack patterns exactly as-is;
only the rendering changes.
```

## Tips

- Always re-attach the reference images in a fresh chat — Claude drifts without them.
- If sprites look blurry, say: "nearest-neighbor only, no smoothing anywhere."
- If frames jitter, say: "lock the feet baseline and frame size across every row."
- One hero per message. Reviewing four at once is how style drift sneaks in.

## 4. Game-feel pass — clean, responsive, per-hero identity

```
The heroes feel clunky right now. I want a clean, fluid feel — Hades-level
responsiveness with Souls weight where it counts. Do a game-feel pass:

Responsiveness:
- Input buffering: queue attack/dodge inputs pressed up to 150ms early so
  combos never drop inputs.
- Dodge cancels attack recovery (not the swing itself), has i-frames, and can
  be buffered out of hitstun after a short lockout.
- Movement: fast acceleration, slight deceleration slide, no ice-skating.
  Turning is instant; facing follows movement or aim, whichever is newer.

Weight and juice:
- Hitstop: 40-70ms freeze on landed hits, longer on charged heavies and poise
  breaks. Screen shake scaled to hit size, never on whiffs.
- Attack lunges: each swing steps the hero forward slightly so combos flow
  toward the boss instead of swinging at air.
- Squash and stretch on dodge and landing; cape/cloak lag behind movement.
- Particles stay minimal and readable: hit sparks in the hero's accent color,
  dust on dodge, nothing that hides boss telegraphs.

Per-hero feel identity (same controls, different feel):
- Vael: heavy and committal. Slower swings, big hitstop, armored charged
  heavy, short dodge with long i-frames.
- Wren: fast and slippery. Quick shots, dodge reloads/cancels freely, small
  hitstop, highest move speed.
- Isolde: floaty glide movement, casts while drifting, slow but huge AoE,
  dodge is a blink with a frost trail.
- Ashka: aggressive and rhythmic. Attacks build ember stacks, dodge leaves a
  burning trail, finishers consume stacks for burst.

Clean look rules while you do this: one accent color per hero, silhouettes
readable at a glance, telegraphs always drawn above particles, no visual noise
that doesn't communicate state.

Tune numbers in one config block at the top so I can tweak feel myself.
Change one hero at a time, Vael first, and tell me what values you picked.
```

## 5. Flight pass — Storm Wyrm + Crimson Seraph

```
The Storm Wyrm and Crimson Seraph are supposed to fly but they just hover.
Give them real flight:

Wing animation:
- Wings flap on a cycle synced to vertical motion: the body rises on the
  downstroke and settles on the upstroke — never bobbing independently of
  the wings. Flap speed increases when climbing or accelerating, slows into
  a glide when descending or circling.
- Wings fold/tuck during dives, flare wide to brake before attacks.

Flight physics:
- Altitude is a real value with velocity and gravity-ish easing: climbs take
  effort (faster flapping, slight pitch up), dives accelerate (pitch down,
  wings tucked), turns bank into the turn like a bird, not a helicopter.
- Movement follows smooth curved paths (steering toward target points with
  max turn rate), never instant direction changes or straight-line sliding.
- Takeoff and landing are animated states: crouch, wing burst, dust ring on
  landing, brief grounded vulnerability window.

Readability (this is a boss fight, players must read position):
- Blob shadow on the floor directly below, shrinking/fading with altitude,
  so players can judge where the boss actually is.
- Dive attacks telegraph with a screech/pose + a target marker on the floor,
  then commit — no homing after the dive starts.
- Wing buffets: landing or low passes push dust and knock the player back
  slightly if they're underneath.

Per-boss character:
- Storm Wyrm: serpentine body wave trailing behind the head, heavy slow
  wingbeats, lightning crackling along the wings at altitude, dive = sweeping
  strafing pass across the arena.
- Crimson Seraph: multiple wings flapping in offset rhythm, graceful and
  eerie, mostly hovers high to cast, then sudden silent dives. Feathers shed
  during dives and turns.

Keep HP, poise, damage and attack patterns the same — this changes how they
move and read, not how hard they hit. One boss at a time, Storm Wyrm first.
```

## 6. Fix pass — Vael too flat, sword needs animation

```
Vael's sprite works but reads very flat/2D, and the sword barely animates.
Fix both without going back to a 3D model:

Sword animation (biggest issue):
- Give each swing real poses: windup (sword pulled back, body coiled),
  strike (full extension, body rotated into it), follow-through (sword past
  the target, cape whipping after). No swing should look like the idle pose
  with the sword moved.
- Add smear frames: 1-2 frames per swing where the blade is a translucent
  crimson arc streak instead of a solid sword — classic 2D animation trick,
  sells speed instantly.
- Add a 3D sword-trail ribbon in world space that follows the blade tip
  during swings and fades over ~120ms, crimson, additive. This gives the
  swing volume in the arena even though Vael is a sprite.
- Charged heavy: longer windup with blade glow building, then a bigger arc
  + ground crack decal where it lands.

Faking depth on a billboard:
- 8-direction facing: at minimum front, back, and side variants (flip side
  for left/right), crossfade or snap by movement angle so he turns instead
  of sliding sideways everywhere.
- Layered sprite: draw cape, body, and sword as separate layers with slight
  parallax offsets based on camera/movement, cape lagging behind turns.
- Dynamic rim light: tint the sprite's edge light toward the arena's key
  light color (eclipse red in cathedral, magma orange, pale green in vale).
- Contact shadow that stretches away from the arena light source, plus a
  faint reflection/glow pool under him on polished floors.
- Subtle idle breathing and cape sway so he never looks like a cardboard
  cutout standing still.

Keep frame size, baseline, palette and combat timing identical. Vael only.
```

## 7. Alternative: true 3D with pixel-art look (test before committing)

Three real routes, in order of how well they fit Ironhollow:

A) HD-2D (Octopath style) — keep sprite heroes, upgrade the 3D arenas:
   dynamic lighting, fog, god rays, depth of field, reflective floors.
   The contrast of flat detailed sprites in a rich 3D world IS the look.
   Cheapest route, you already have the sprites started.

B) Low-poly models + pixel-art textures — build Vael as a low-poly mesh,
   paint his armor/cape/blade as pixel-art textures on canvas, nearest-
   neighbor filtering, flat shading, dark outline pass. True 3D rotation,
   real sword arcs, cape as cloth-ish segmented mesh. This is the
   "3D but looks like the reference" route. Think Crow Country / Signalis.

C) Voxel models — hero built from tiny cubes with the reference palette.
   Chunky and charming, rotates in true 3D, but fine detail (crown spikes,
   cape tatters) gets muddy at playable sizes and animation is stiff.

Test prompt for route B (Vael only, compare against the sprite version):

```
Build an alternate Vael as a low-poly 3D model with pixel-art textures, and
let me toggle between sprite Vael and 3D Vael with a debug key so I can
compare in the arena:
- Procedural low-poly mesh from primitives: helm with crown spikes, pauldrons,
  cuirass, tattered cape (segmented plane, vertex-animated sway), greatsword
  with crimson emissive edge.
- All surfaces textured from canvas-painted pixel art in the reference palette
  (near-black armor ramp, cape ramp, crimson accent), NearestFilter, flat
  shading, no smooth gradients. It should look hand-pixeled, not low-res 3D.
- Dark outline via inverted-hull or postprocess, 1-2px.
- Animate procedurally: idle breathing, run cycle with cape lag, 3-swing
  combo with real sword arcs + trail ribbon, dodge roll, charged heavy.
  Anticipation and follow-through on every swing.
- Same scale, hitbox, timings and palette as sprite Vael. Arena, bosses,
  combat untouched.
```

### Route B standalone prompt (paste-ready, with revert safety)

```
I want to test an alternate Vael: a low-poly 3D model with pixel-art textures,
in the style of my reference images (attaching them again). Dark-fantasy,
near-black desaturated armor, tattered cape, spiked crown helm, oversized
greatsword with crimson glowing edge. Palette: background #120c14, gold
#e8c25a, Vael crimson #e0404e, armor ramp #17131c / #27222e / #3a3443 /
#5a5368, cape ramp #0d0a10 / #1a141f / #29202e / #3a2e40.

Safety first: do NOT delete or overwrite the current sprite Vael. Keep both
implementations in the file, add a debug toggle (key T and a small on-screen
button) to switch between sprite Vael and 3D Vael live in the arena, and
default to whichever I used last. If the 3D version doesn't work out I want
to revert by flipping the toggle, not by restoring a backup.

Build 3D Vael procedurally:
- Low-poly mesh from primitives, stylized proportions: big pauldrons, narrow
  waist, long cape, oversized sword. Silhouette first — crown spikes, cape
  mass and blade shape must read at phone size.
- Cape as a segmented plane with vertex animation: sway at idle, lag and
  whip behind movement, turns and swings. Tattered bottom edge via alpha
  texture.
- Every surface textured from canvas-painted pixel art (armor plate lines,
  scratches, cloth weave, blade fuller) in the palette above. NearestFilter
  on all textures, flat shading, no smooth gradients, no PBR shine. It must
  look hand-pixeled, not like a low-res 3D model.
- Dark outline pass (inverted hull or postprocess), 1-2px, so he pops from
  the arena like the reference sprite does.
- Crimson emissive only on the blade edge and a faint chest glow, matching
  sprite Vael.

Animate procedurally, same timings as sprite Vael:
- Idle: breathing, cape sway, sword resting point-down or on shoulder.
- Run: leg/arm swing, body lean into movement, cape streaming behind.
- Attack combo: 3 swings with anticipation, strike and follow-through,
  body rotating into each swing, crimson sword-trail ribbon in world space.
- Charged heavy: long windup, blade glow builds, overhead slam with ground
  crack decal and hitstop.
- Dodge roll: full body roll, cape wrapping, i-frames unchanged.
- Hurt flinch and death collapse.

Constraints: same scale, hitbox, speed, damage and timings as sprite Vael.
Arena, bosses, HUD and combat code untouched. Tell me the toggle key and
anything you had to compromise on.
```

## 8. Fix pass — 3D characters look clunky (all heroes)

```
The 3D characters look clunky. Do a visual polish pass on all heroes, Vael
first, using the reference images as the target. The usual culprits, fix all:

Proportions and silhouette:
- Heroic stylized proportions, not realistic and not chibi: broad pauldrons,
  tapered waist, long legs, head slightly small. Compare silhouette against
  the reference knight — crown spikes, cape mass, oversized sword.
- No raw boxes. Taper everything: cylinders with different top/bottom radii
  for limbs, lathe/cone shapes for torso and helm, beveled edges on armor
  plates. If a part reads as "a box" or "a cylinder," reshape it.
- Layered armor: overlapping plates on pauldrons, faulds at the waist,
  greaves and sabatons with points — depth comes from layers, not bulk.
- Joints hidden: spheres or overlapping plates at shoulders, elbows, knees
  so limbs don't look glued on.

Surface and texture:
- Texture resolution up (128px per major part minimum), painted detail:
  plate seams, rivets, scratches, edge wear in a lighter tone on every
  armor edge — edge highlights are what make low-poly read as "detailed."
- 3-4 shade steps per material baked into texture, darkest in crevices
  (fake AO under pauldrons, inside cape, under chin).
- Cape: darker than armor, tattered alpha edge, subtle vertical fold stripes
  in texture so it reads as cloth, not a board.

Lighting and presentation:
- One strong key light + colored rim light per arena, characters slightly
  brighter than the background so they pop.
- Outline thinner and dark brown-black, not pure black, 1px at phone size.
- Contact shadow under every character, always.

Animation polish (clunky is often motion, not model):
- No linear interpolation: ease in/out on every swing, idle sway, run bob
  with slight forward lean, head/torso counter-rotation when running.
- Cape and any cloth/hair lag 2-3 frames behind body motion.
- Weapon always has a trail during swings; idle pose has character (sword
  resting, weight shifted), never T-pose-adjacent stiffness.

Apply the same proportion/texture/lighting system to Wren, Isolde and Ashka
so all four look like one game's cast: shared proportions and outline,
individual silhouette + accent color. Show me Vael before rolling to others.
```

## 9. Full sprite conversion — everything code-drawn 2D (HD-2D)

```
New direction: make EVERYTHING the way we did Vael's 2D sprite — code-drawn
pixel art with shaded primitives and palette ramps, nearest-neighbor, one
consistent style across heroes, bosses and arena dressing. This is HD-2D:
sprites living in the 3D isometric arena with real lighting and shadows.

Keep the current build intact behind the existing toggle. New sprite versions
alongside, revert by flipping back. Phases, playtest between each:

Phase 1 — heroes: Wren, Isolde, Ashka get the Vael treatment (same frame
sizes, rows, baseline, palette-ramp system, one accent color each). Add the
sword-animation fixes: windup/strike/follow-through poses, smear frames,
3D trail ribbons. 8-direction facing at minimum front/back/side.

Phase 2 — bosses: one at a time, Hollow Warden first. Bigger frames
(~160x160), rows: idle, move, each attack telegraph + strike, stagger,
death. Storm Wyrm and Crimson Seraph get flight rows: flap cycle synced to
vertical bob, glide, dive tuck, landing. Blob shadows scale with altitude.
HP/poise/damage/patterns unchanged — rendering swap only.

Phase 3 — arena dressing: pixel-art props and backdrop layers per arena
(cathedral pillars, eclipse, lava falls, dead trees) as billboards and
parallax backdrop planes, palette-matched to each arena. Floor stays 3D
for readability; add painted floor decals (cracks, runes, scorch marks).

Consistency rules across everything:
- Shared palette ramps and outline color; one accent color per character.
- Same pixel density everywhere — a boss pixel equals a hero pixel.
- Rim light tinted per arena; contact shadows under everything that stands.
- Telegraphs always drawn above sprites and particles.

Start with Phase 1 and show me all four heroes in the arena together before
touching bosses.
```

## 10. Full conversion prompt — all heroes, all bosses, distinct worlds

```
Full art direction change for Ironhollow, based on my reference images
(attaching them again): everything becomes code-drawn pixel art the way Vael's
2D sprite was made — shaded pixel primitives, palette ramps, nearest-neighbor,
chunky visible pixels, near-black desaturated base colors with ONE saturated
accent per character. HD-2D: sprites in the 3D isometric arena with real
lighting, fog and contact shadows.

Safety: keep the current build behind the existing toggle. Sprite versions
alongside, revert by flipping back. Combat, hitboxes, HP/poise, damage,
timings, HUD untouched — this is rendering and world dressing only.
Work in phases and show me each phase before continuing.

PHASE 1 — ALL FOUR HEROES (same frame size/rows/baseline as Vael: idle, run,
3-swing combo with windup/strike/follow-through + smear frames, charged
heavy, dodge, hurt, death; 8-direction facing front/back/side with flip;
3D trail ribbons on weapons):
- Vael, fallen knight: blackened plate, spiked crown helm, tattered cape,
  greatsword, crimson accent #e0404e.
- Wren, storm ranger: hooded deep green-black leathers #2c4a36, weathered
  cloak, longbow, quiver, electric blue-white accent, lightning scar.
- Isolde, frost mage: indigo robes #1f2c6a, pale ice trim, tall hood/hat,
  staff with frozen shard, frost trailing her hem, ice accent #9fe6ff.
- Ashka, fire mage: charred black-red robes #1c1216/#c8321e, ember mask,
  censer/staff with live embers, smoldering hem, ember orange accent.
Shared proportions and outline; silhouette + accent make each readable at
phone size. Idle breathing and cloth sway on all four — nobody stands frozen.

PHASE 2 — ALL SIX BOSSES (~160x160 frames, rows: idle, move, telegraph +
strike per attack, stagger, death; same pixel density as heroes):
- The Hollow Warden: cracked stone golem, eclipse-red core, cathedral
  carvings in the body, moss and candle stubs in the cracks.
- The Magma Colossus: black volcanic rock plates over molten seams that
  brighten before attacks, lava dripping from fists.
- The Pale Wraith: tattered burial shroud, hollow mask, scythe, lower body
  dissolving into mist, burrow emergence animation.
- The Demon King (replaced the Ashen Beast, Dec 15 — see §13): towering
  spiked crown helm, jagged fanged maw, massive gnarled arms, molten
  crimson glowing chest and cracks through blackened flesh-armor.
- The Crimson Seraph: multiple wings flapping in offset rhythm, crimson and
  bone-white, halo of thorns, flight rows — hover-cast, glide, silent dive
  with feather shed, landing.
- The Storm Wyrm: serpentine body wave, heavy wingbeats synced to vertical
  bob, lightning along wings, flight rows — flap, glide, strafing dive,
  landing with dust ring and grounded vulnerability window.
Flying bosses: blob shadow scales with altitude; dives telegraph with floor
markers and commit, no homing.

PHASE 3 — SIX WORLDS, each visually original, not palette swaps. Each arena
gets: parallax backdrop layers, pixel-art props as billboards, painted floor
decals, its own fog color, key/rim light colors, ambient particles, and a
signature landmark. Floor stays 3D for readability.
- Eclipse Cathedral (Warden): gothic spires, red eclipse in a torn sky,
  stained glass glowing faintly, candle clusters, hanging cages, ash motes.
- Molten Deep (Colossus): lava falls and rivers at the edges, black glass
  rock, heat shimmer particles, ember rain, cracked glowing floor seams.
- Vale of the Dead (Wraith): dead trees, tilted gravestones, ground fog
  layers, pale green wisps, a drowned moon.
- Lantern Street (Demon King): crooked Victorian street, gas lanterns
  flickering amber, wet cobblestones with reflections, fog, shuttered
  windows. (Re-theme darker if the lore bible makes him the source of the
  tragedy — burned street, molten cracks in the cobblestone.)
- Sanctum of Embers (Seraph): white marble ruins, crimson banners, falling
  feathers and embers, god rays through broken arches.
- Stormcrown Ruins (Wyrm): shattered mountaintop towers, storm clouds below
  the arena edge, lightning flashes, wind-blown debris, rain streaks.

Consistency rules: shared palette-ramp system and outline color across
everything; same pixel density heroes/bosses/props; rim light tinted per
arena; contact shadows under everything that stands; telegraphs always
drawn above sprites and particles; ambient particles never hide gameplay.

Start with Phase 1. Show me all four heroes standing in Eclipse Cathedral
together before Phase 2.
```

## 11. Fix prompt — telegraphs, preload, Wyrm + Seraph redesign

Attach the approved concept targets with this prompt:
`concepts/crimson-seraph-angel-concept.webp` (Alonzo approved this one —
"Love that", Dec 15) and `concepts/storm-wyrm-concept.webp`.
`concepts/pale-wraith-concept.webp` also exists if the Wraith needs a pass.

```
Phase 2 review fixes before Phase 3, in this order:

1. Telegraphs above everything: floor markers, dive targets and AoE rings
   must render above boss sprites, hero sprites and particles. A boss must
   never hide its own telegraph. Keep markers readable on every arena floor.

2. Preload sprite sheets: build all hero and boss sprite sheets during the
   menu/loading screen with a simple "Forging..." progress indicator, cache
   them, and never build a sheet mid-fight. No first-appearance hitch.

3. Storm Wyrm redesign — cleaner silhouette:
   - Sleeker serpentine body: tapered segments that narrow to the tail,
     smooth ripple, no boxy sections. Head with swept-back horns and a
     defined jaw; storm-blue accent along spine and wing bones.
   - Wings: large, bat-like, membrane with visible finger bones; folded
     wings wrap the body like a cloak on the ground — no comb look.
   - Wingbeat stays synced to flight rise/fall; glide pose wings locked
     wide; dive wings swept back along the body.

4. Crimson Seraph redesign — match the attached angel concept:
   - More angel than knight: halo, three pairs of long layered wings,
     bone-white leading edges, crimson feathers darkening toward the tips.
     Offset rhythm stays, smaller amplitude so it reads elegant, not busy.
   - Slender robed figure, face in shadow with two pale eyes, divine glow.
     Long trailing robe ribbons instead of legs.
   - Dive: wings fold into a spear shape, feather trail; landing flare
     wide with a ring of shed feathers.

Same frame sizes, pixel density, palette system and timings. Show me the
Wyrm and Seraph in Cast lineup before I approve Phase 3.
```

## 12. Story prompt — Souls/Bloodborne narrative, 2D presentation

```
I want Ironhollow to have a story told the Souls/Bloodborne way — cryptic,
environmental, pieced together — presented in our 2D pixel-art style. Help
me write it and build the delivery systems. First propose the lore bible
for my approval before implementing anything:

Lore bible (1-2 pages, for approval):
- What Ironhollow is: the place, what fell, why four heroes are here, why
  bosses guard what they guard, what winning actually means. One central
  tragedy everything connects to, the way Bloodborne's hunt does.
- Each hero: who they were, what they lost, why they fight, one secret.
- Each boss: who they were before, what they became, their title. Final
  roster is six: Hollow Warden, Magma Colossus, Pale Wraith, Demon King
  (Lantern Street — he replaced the Ashen Beast; the Beast is cut, write
  no lore for it), Crimson Seraph, Storm Wyrm.
- The six arenas as chapters of one descent, not six random rooms.
- Two endings minimum, one hidden/secret condition.

Delivery systems to build after approval:
- Boss intro cards: name + title in Cinzel over a darkened arena, one
  cryptic line each ("The Hollow Warden — Keeper of the Eclipse Bell").
- Item descriptions: every item/relic gets 2-3 lines of lore in the
  Souls voice — concrete detail first, implication last, never explaining
  the whole truth.
- Death screen: a single word/phrase in the Bloodborne style, plus a
  rotating lore fragment or hero memory line.
- Memory fragments: collectible lore pickups hidden in arenas, readable
  in a journal menu, pixel-art icons.
- NPC echoes: ghostly figures in arenas who speak 1-2 cryptic lines,
  sprite-drawn, no quest markers.
- Opening cinematic: 4-6 pixel-art panels with narration text, skippable,
  drawn in our sprite style with parallax layers.
- Victory/defeat text per boss that changes slightly on repeat kills.

Tone rules: archaic but readable, no exposition dumps, every proper noun
earns its place, sadness under the horror. Vael's line "Sworn to a throne
that no longer stands" is the voice — match it.

Propose the lore bible first. No code until I approve the story.
```

## 13. Prompt — demon king boss swap, boss back views + fluid 2D movement, wraith scale, landscape menu

Attach the concept target with this prompt:
`concepts/demon-king-concept.webp`.

```
Four changes, in order. Attach the demon king concept image.

1. NEW BOSS — the demon king REPLACES THE ASHEN BEAST. Keep the Beast's
   arena slot (Lantern Street) and fight structure, new identity. The
   Beast's quadruped moves (gallop/pounce/howl) become the demon's:
   lunge, overhead slam, roar. Remove the Beast from Cast lineup and
   the boss rotation.
   Match the attached concept: towering spiked crown helm, jagged fanged
   maw, massive gnarled arms, molten crimson glowing chest and cracks
   through blackened flesh-armor.
   Full sprite set like the other bosses: idle, move, wind-up + strike per
   attack type, stagger, death. Give him a provisional name/title only —
   the lore bible (§12, next step) finalizes who he is, so don't invent
   his backstory in code or comments yet.

2. BOSS BACK VIEWS + FLUID 2D MOVEMENT — bosses only facing left/right
   makes fights feel awkward when they turn or move away. Fix properly:
   - 8-direction facing for all bosses like the heroes: front, back, side
     (mirrored), and diagonals approximated by front/back + flip. Back
     views are designed, not guessed: same silhouette, palette and accent,
     face details removed, signature features carried over (Warden's
     arches become cracked stone + moss, Seraph's wings/halo dominate,
     Wyrm's spine glow runs down the back, demon king's crown spikes and
     molten cracks wrap around).
   - Direction changes blend: quick 2-3 frame turn transition, no instant
     sprite pop. Bosses turn toward their movement/attack direction with
     easing, and strafing keeps facing the player.
   - Fluid motion in 2D: sub-pixel position interpolation, squash/stretch
     on steps and landings, bob synced to move cycle, cloth/mane/wing lag,
     anticipation before direction changes. Movement should feel like
     weight shifting, not a sprite sliding.

3. PALE WRAITH SCALE — she's too big. Scale her sprite and hitbox down to
   roughly 75% of current size, keep her speed and damage. She should feel
   gaunt and quick, not towering.

4. LANDSCAPE MENU LAYOUT — in landscape the customization menu is cramped
   and hard to use: character preview is small, options stack below and
   get cut off. Redesign for landscape:
   - Split layout: character preview on the left half (bigger, centered on
     its platform), tabs + option list + description scrollable on the
     right half. Back/Confirm pinned top corners, always visible.
   - Respect safe areas (notch/home indicator), touch targets at least
     44px, no horizontal scrolling to reach options.
   - Portrait layout stays as-is. Test both orientations and the rotate
     transition — no layout jump or lost selection.

Show me in Cast lineup: demon king, one boss rotating through all 8
directions, and the Wraith at new scale next to a hero for comparison.
```

## 14. Prompt — parry + riposte

```
Add a parry system for melee heroes (Vael, Wren):
- Dedicated parry button (mobile) / key. Active window ~180ms, recovery
  ~350ms if whiffed. Parrying a parryable attack: boss staggers, poise
  breaks, 2.5s riposte window — next heavy attack is a critical with
  bonus damage, unique animation, hitstop and screen shake.
- Telegraph parryable attacks: brief white glint on the weapon/claw at
  wind-up end. Unparryable attacks (grabs, AoE, projectiles) glint red
  or not at all — consistent rule, taught in first fight.
- Successful parry: spark burst, metallic clang, slow-mo 0.3x for 200ms,
  haptic pulse. Failed parry = normal damage taken.
- Bosses resist chain-parries: after a riposte, poise threshold rises
  for 10s. Mages (Isolde, Ashka) get a short blink instead of parry.
```

## 15. Prompt — boss phase 2 transformations

```
Every boss gets a phase 2 at 50% HP, triggered once with a roar, arena
darkening and name-card flash ("The Hollow Warden — Unbound"):
- Warden: eclipse core cracks open, red light spills, faster combos,
  ring attacks split into two waves.
- Colossus: plates split, molten seams white-hot, lava pools linger on
  the floor as hazards.
- Wraith: shroud tears, visible ribcage, faster burrows, leaves mist
  clones that dissolve on hit.
- Demon king: chest splits wider, crown spikes ignite, slam leaves
  burning cracks, roar summons falling embers.
- Seraph: halo cracks, wings go full crimson, dive chains twice,
  feather storms as area denial.
- Wyrm: storm breaks — rain, lightning telegraphs strike the arena,
  wingbeats push the player.
Palette shift + accent intensify on existing sprites, 2-3 new attacks
each, existing attacks speed up ~15%. No HP refill, no cutscene longer
than 2 seconds, player keeps control after the roar.
```

## 16. Prompt — hub, currency, upgrades

```
Add a hub and progression loop:
- THE HOLLOW REST: a quiet bonfire room between fights, pixel-art,
  parallax, one NPC echo (the Ashkeeper) with rotating cryptic lines.
  From here: choose boss, read memory fragments, spend currency, change
  loadout. Death returns you here, not to a menu.
- Currency: EMBERS from boss kills (more for no-hit/fast kills). Death
  drops half your carried embers at the boss door; recover by reaching
  it again, lose them if you die first.
- Spend embers on exactly three things: flask charges (max +3), weapon
  infusion level (+damage, visual glow tier), and relic slots. Prices
  scale. No crafting, no stats screen, no skill tree.
- Save progress in localStorage: bosses beaten, embers, upgrades,
  fragments, endings seen.
```

## 17. Prompt — sound design (Web Audio, no files)

```
Add synthesized sound with Web Audio API, no audio files:
- Combat: sword whoosh (filtered noise sweep), hit thud, parry clang
  (metallic FM bell), riposte crunch, dodge whoosh, flask sip.
- Bosses: roar per boss (pitch/formant variants of one synth growl),
  wingbeats, dive screech, death dissolve.
- Ambience per arena: low drone + signature layer (cathedral bells far
  away, lava rumble, wind in the vale, rain on Lantern Street, choir pad
  in the sanctum, thunder in Stormcrown).
- Music: sparse dark strings/piano motif in hub; boss fights add a pulse
  layer that intensifies in phase 2. Generated notes, minor key.
- Mute toggle, volume slider, respect phone silent switch where possible,
  start audio only after first user tap.
```

## 18. Prompt — haptics, grades, boss rush mode

```
Polish systems:
- Haptics (navigator.vibrate): short pulse on taking damage, double
  pulse on riposte, long rumble on boss death and phase 2 roar. Toggle
  in settings.
- Kill grades: S/A/B/C per boss based on time, damage taken, parries
  landed. Shown on victory screen, best grade saved per boss, shown in
  Cast lineup.
- BOSS RUSH mode: all six bosses back-to-back, one flask refill between
  fights, total timer, grade at the end. Unlocks after beating all six.
- Settings: screen shake slider, hitstop toggle, damage numbers toggle,
  colorblind-safe telegraph color option.
```

### Run order for §14-18
Parry (§14) and phase 2 (§15) first — they change every fight.
Hub/currency (§16) after lore bible so the Ashkeeper's lines match.
Sound (§17) and polish (§18) last, before game-feel pass.
