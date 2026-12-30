# §48 — Living World: boss and world out to get the player

Vision (Alonzo, Dec 29, 2026): fully immersive — chains rattle
when hit, lava/water cause movement issues, trees bosses throw
at player. Boss and world both hunting the player.
Builds on §47 arenas. Sequence after §47a proof; proof slice
§48a Cathedral chains first, then terrain, then throwable props.

## Design rules
1. **Everything interactive is readable.** If it can hurt, slow,
   block, or be thrown, it looks like it: distinct silhouette,
   subtle idle motion/glow, red telegraph before damage.
2. **Boss uses world, player can too.** Every boss-environment
   move has a counter: bait, dodge, parry the prop, break it
   first, turn it back. No unavoidable combos: boss cannot
   chain env-hit into unparryable while player is staggered
   by terrain.
3. **Terrain changes movement, never steals control.** Slow
   zones telegraphed by texture/color, entry splash/steam cue,
   dodge still works (shorter), exit restores speed instantly.
   No random slips/stuns.
4. **Sound sells it.** Chain rattle, wood crack, water splash,
   lava hiss, bell toll — spatial-ish volume by distance,
   respects mute/comfort. Haptics light, only on player impact.
5. **Performance:** props are pooled, physics is fake (scripted
   arcs, no rigid-body engine), particle budget capped,
   breakables reset per attempt, no first-trigger hitch.

## Interactive systems
### A. Reactive props (touch/hit feedback)
- Chains: sway + rattle when player/boss passes or weapon hits;
  hanging bells toll softly; lanterns swing, light flickers;
  banners tear; candles gutter when boss roars/slams.
- Breakables: pews, coffins, crates, statues, ice/stone pillars
  crack then shatter from boss slams/player attacks; debris
  stays as floor dressing, visual only unless marked hazard.

### B. Terrain movement effects
- **Water/flooded (Vale, Stormcrown puddles deepened):** wading
  slows move ~25%, dodge shorter + splash, lightning conducts:
  standing in water during lightning trap = bigger ring.
- **Lava/magma (Molten):** shallow lava channels burn over time
  with red edge telegraph, steam + hiss on entry; slag crust
  islands safe but crack after standing 2s (visual crack first).
- **Ash/mud/snow drifts:** slow + leave footprints; boss charge
  plows a furrow that becomes fast lane.
- **Ice (future/frost):** slide momentum, dodge cancels slide.
- **Oil (Lantern Street):** slick + ignitable by lantern trap.

### C. Boss weaponizes environment (signature per boss)
- Warden/Aldric: slam rings the great bell (trap), rips chain
  and swings it in arc (red arc telegraph, parryable).
- Colossus/Branna: scoops lava and throws it (red landing
  circles), slams vent to erupt line of slag.
- Wraith/Gravedigger: coffins burst, dead trees uprooted and
  thrown (shadow + red circle, breakable mid-flight by attack),
  fog hands grab (red grave glow, dodge breaks).
- Demon King/Dain/Toll: lanterns torn down and hurled, street
  signs ripped as shields, drain grate steam jets.
- Seraph/Elian/Choir: stained glass shatters into falling
  shards (red markers), organ pipes blast soundwave rings.
- Wyrm/Fenwick/Kite: lightning called to rods, trees/spires
  toppled across arena (red fall line, becomes cover/ramp),
  wind gusts push player + ash (banner/rain cue first).
- Oath Unbroken: oath chains erupt and bind a floor zone,
  throne steps crack, eclipse light beam sweeps.
- Forest idea (Alonzo): any wooded arena (Vale edge / future
  chapter) — boss uproots tree, throws it; player can parry
  trunk, hide behind standing trees (boss attacks break them),
  fallen tree becomes bridge/cover. Trees are cover that dies.

### D. Player counterplay (agency, not just danger)
- Bait boss slam into bell/vent/tree to stagger him.
- Parry thrown props back for posture damage.
- Break lanterns/coffins first to deny boss ammunition.
- Stand in water to ground lightning safely outside ring /
  lure Slag Hound into water to cool/stagger.
- Kick oil barrel / light oil slick when boss crosses.

## §48a — Cathedral chains proof (paste-ready slice)
Branch + tag. Toggle Classic/§48, default Classic. Preserve
movesets/timings/damage/HP/parry/telegraphs/saves/Dev mode.
Requires §47a arena; if not landed, STOP and report.
Report compromises. Stop for approval after.
1. Hanging chains + great bell react: sway/rattle/toll when
   player or boss passes under, weapon hits chain, or boss
   slams. Sound volume by distance; mute/comfort respected.
2. Aldric/Warden chain-swing: boss rips one marked chain,
   red arc telegraph, parryable, cooldown, never chains into
   unparryable during player stagger. Chain regrows next attempt.
3. Breakable pews/rubble: crack then shatter on boss slam,
   debris dressing, reset per attempt, no collision change.
4. Candle gutter on boss roar/slam; ash burst on impacts.
Acceptance: clip/frames chain rattle + chain-swing telegraph,
parry check, hitch report, Classic unchanged with toggle off.
Out of scope: terrain effects, other chapters, new bosses.

## Rollout
§48b terrain (Molten lava + Stormcrown/Vale water) →
§48c throwable props (Vale trees/coffins proof) →
§48d boss-env signatures remaining chapters, one boss at a
time, approval each → §48e epithets/named attacks (below). Forest arena chapter is a future-content
decision, not part of §48 proof.

## §48e — Epithets, named attacks, phase renames (folded in Dec 29, 2026, Alonzo's call)

Source: Hunter into the Abyss reel. Arena identity is not
only props and terrain — it is names. Folded into §48
rather than a separate pass; build after §48d signatures,
or earlier as a pure-UI slice if Alonzo promotes it, since
it touches no combat numbers.

- **Boss title cards with epithets:** name + epithet on
  first entry and in the journal/Cast ("Aldric, Keeper of
  the Tolling Bell" style — final epithets are Alonzo's
  lore call, draft until he approves; do not copy the
  reel's names).
- **Named-attack callouts:** signature moves get names;
  callout text appears on first use per attempt and on
  phase change only, never every cast. Small, phone-
  readable, fades fast, never covers telegraphs or boss.
  Env moves from §48c/§48d get names too (chain-swing,
  tree throw) so the world-hunting-you moves are quotable.
- **Phase-form renames:** phase 2 changes the displayed
  name/epithet; redemption restores the true name in hub/
  journal. Fallen name in fight, true name when freed —
  the lore loop doing UI work.
- **Anti-example:** the reel's effect density. Callouts
  add information, not particles; telegraphs stay the
  only saturated red and render above effects/text.
- Acceptance: title card + one named env move + phase
  rename readable in phone screenshots; Classic toggle
  hides callouts; no timing/damage/save changes.

---

# Review against the game (Claude, 2026-12-30, v2.14)

Above: Alonzo's document as he sent it. Nothing here is built or approved yet.

## Blocked as written
§48a says to stop if the §47a arena isn't in. There is no §47 document or arena in this repo. The Cathedral has its own living layers (v0.68) and landmark (v2.05), so chains could go straight into that one, if Alonzo agrees.

## Conflicts
1. **The bell.** Section C has the Warden's slam ring the great bell, and A and §48a let it toll. The lore bible says the bell must not ring: the Warden and Aldric exist to keep it silent, and the secret ending is Vael ringing it. That is why the Shrine bell (v1.61) and the Warden's bell (v1.62) were silenced. Better: his slam makes the bell sway and strain, chains groan, dust falls, and it never sounds. If it is held back in every fight, ringing it at the end means more. (Aldric's own hand bell stays as it is.)
2. **Slipping.** Rule 3 forbids random slips. Ice that slides the hero should not be built. The ice path's skid only affects bosses, so it's fine.
3. **Three chapters of terrain at once** is the stacked-pass trap. One arena at a time.

## Already in the game
- Trees that break, get thrown, block the player and can be felled by the player: the Drowned Hart (v2.00 to v2.14).
- Candles gutter, banners whip and dust falls on a slam in all six arenas (v0.68, v0.69).
- Falling fire that hurts hero and Wyrm (v1.97, Developer mode only), stones that roll and burn (v1.96, looks only).
- Wading ripples and splashes in the forest (v2.01, looks and sound only).
- Lightning drawn to ice walls; the Colossus drinking fire walls; the Demon King throwing the player's wall (v1.80).
- Boss titles on the intro card and in the Journal (v0.53). So most of §48e's first bullet is done.
- Dain's soul has a lantern; the Demon King's street has gas lamps nobody uses yet.

## Suggested order
1. **Cathedral chains (§48a):** hanging chains that sway and rattle, the Warden ripping one down for a red, parryable arc, pews that shatter. The great bell strains silently.
2. **Attack names (§48e), small:** a signature's name on its first use in an attempt. New names need Alonzo's approval.
3. **Water that slows (§48b), in the drowned forest first:** it already has water and wading. Deep patches only, because the whole floor is water. Then Stormcrown's puddles with the lightning.
4. **Lava channels in Molten Deep.**
5. **One signature per boss (§48d),** one at a time.
6. **Phase 2 names:** a lore question first, since the redeemed names aren't written.
