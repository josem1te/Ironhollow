# §46 — Boss/Arena Review Fixes (from Dec 28 live dev-mode inspection)

Context for Claude: Muse enabled Dev mode on the live build and
entered all 20 Descent bosses. No crashes. Findings below are
observed, ranked. Run phases IN ORDER, one at a time, stop for
Alonzo's approval after each. Branch + tag before Phase A.
Preserve throughout: movesets, timings, damage, HP, parry windows,
telegraph shapes/timings, saves, grades, fragments, progression
locks, Dev mode practice behavior. Presentation/readability only
unless a phase says otherwise. Report compromises each phase.
Design pillars apply: silhouette-first, phone-readable, one accent
per character, telegraphs own saturated red, blackened iron,
anti: red-on-red, generic knight, smooth-and-clean, scope creep.

---

## §46a — Intro framing + stale hints + dev QoL (paste first)

Fix boss intro presentation and hint bugs. Do not change fights.

1. Boss intro camera: frame the WHOLE boss silhouette, front
   three-quarter view, for every boss. Currently cropped: Hollow
   Warden, Toll Collector, Choir of Two heads, Crimson Seraph
   wings, Storm Wyrm (mostly legs). Scale camera distance by boss
   bounds; name + one-line epitaph visible; never show boss from
   behind in intro.
2. Stale hint text: hint/tutorial text from a previous fight
   carries into the next fight's intro (observed: Branna hint in
   Slag Hound, Kite Knight hint in Storm Wyrm, wrong hint in
   Elian). Clear/reset hint state on fight exit and intro start.
3. Hint boxes must not obscure arena center during early fight
   moments; move to edge or fade after first input.
4. Dev mode QoL: leaving a practice fight returns to the Descent
   map, not the hub. Normal (non-dev) flow unchanged.
5. War table: prompt appears when standing beside it, not only
   when overlapping; knight collides with table instead of
   clipping into it.

Acceptance: screenshot intros of Warden, Toll Collector, Choir,
Seraph, Wyrm — full silhouettes visible. Enter three fights in a
row via dev mode; each shows its own hint. Report compromises.
Stop for approval before §46b.

Out of scope: sprite redesigns, arena art, balance, new content.

---

## §46b — Boss readability: rim, accent, grounding

Worst observed contrast: Pale Wraith (pale teal on teal Vale
floor — lowest in game), Dain (dark on Lantern Street tiles,
lantern barely visible), Hollow Warden (grey merges with
pillars), Oath Unbroken (black body sinks into brown finale
tiles), Squire (dark, small, only blue shield reads), Aldric
(black body merges with pillars; bell/candles carry him).

For these six first, then check the rest of the roster:
1. Rim light or lifted blacks so silhouette separates from floor,
   pillars, and backdrop at phone size.
2. Accent glow strengthened on the signature item only (Wraith
   scythe edge, Dain lantern, Warden eclipse core, Oath crown/
   blade crack, Squire shield, Aldric bell) — one accent each.
3. Contact shadow under every boss (soft ellipse, follows boss,
   scales with height for hovering bosses). Fix player hub shadow
   (currently an elongated detached slab).
4. Player must never be fully hidden behind a boss: if boss
   overlaps player, player renders with outline/ghost on top.

Acceptance: side-by-side screenshots, each of the six in-arena at
phone scale, boss identifiable in one glance. Telegraphs still
above sprites. Stop for approval before §46c.

Out of scope: remodels, new animations, arena repaint.

---

## §46c — Danger-color audit (telegraphs own red)

1. Molten Deep: orange danger rings/pools on orange-brown floor
   beside lava decoration — hazard vs decoration ambiguous.
   Danger telegraphs become saturated red (ring + fill pulse);
   lava decoration desaturates/darkens so it cannot be mistaken
   for a telegraph. Same check for Magma Colossus furnace chest
   vs danger color.
2. Crimson Seraph sword-rain markers: currently gold, readable
   but break red=danger. Red ring each marker (gold sword can
   stay). Seraph halo lime-green clashes with Crimson identity:
   change to gold/white-gold.
3. Stormcrown puddles: must not read as danger zones — lighten/
   desaturate or add ripple so they read as decoration.
4. Audit every chapter: list each telegraph color vs floor color;
   flag any non-red danger or red decoration. Fix flags only.

Acceptance: screenshots Molten Deep fight + Seraph sword rain;
danger readable with colorblind-safe shape+color. Report audit
table. Stop for approval before §46d.

Out of scope: telegraph shapes/timings, boss movesets.

---

## §46d — Arena identity + unfinished-looking elements

Observed: every chapter is the same circular tiled platform, two
black pits, floating side discs; palettes differ, layout doesn't.
Black pits look like decals; flat panels look like missing
textures (beige rectangle behind Toll Collector, black blocks in
Vale, red/blue striped bars in Cathedral).

1. One backdrop signature silhouette per chapter (backdrop only,
   no layout/collision change): Cathedral bell-tower/eclipse
   window, Molten Deep furnace arch, Vale coffin stacks/gate,
   Lantern Street lit street facade, Sanctum stained-glass rose,
   Stormcrown broken crown spires.
2. Pits: modeled edge (rim, inner shadow gradient, debris) so
   they read as holes in the platform, not decals. Same hazard
   behavior as now.
3. Replace missing-texture-looking panels/blocks with intentional
   props or remove them. Floating discs/slabs: ground them with
   supports/shadow or remove.
4. Finale arena: distinguish from Ch.1 beyond palette (broken
   eclipse, throne silhouette, or ash fall) — it is the Oath's
   arena, it should feel final.

Acceptance: one screenshot per chapter arena; chapters tell apart
by silhouette with color removed (grayscale test). Performance:
no new hitches on phone. Stop for approval before §46e.

Out of scope: arena layout/mechanics changes, new chapters.

---

## §46e — Portrait/sprite mismatch (one proof first)

Biggest mismatches: Caspian (elegant silver duelist portrait vs
generic bulky grey cloak sprite), Fenwick (storm-knight portrait
vs beaked/comical sprite), Elian + Branna (sprites far darker/
boxier than portraits).

Proof first: Caspian only. Bring in-arena sprite to portrait:
slim duelist silhouette, white/silver armor, cracked half-mask,
cyan eyes, tattered cape, rapier visible. Use existing pipeline
(voxel/pixel-bake or sprite route as current build dictates —
report which). Cast lineup approval beside Aldric/Branna before
wiring into fight. Preserve moveset/timings/parry/hitbox feel;
report if hitbox must change.

Acceptance: Caspian portrait vs sprite side-by-side, phone scale,
same character at a glance. Stop for approval; Fenwick next,
then Elian/Branna, one at a time, only after Caspian passes.

Out of scope: other bosses in this pass, new moves, balance.
