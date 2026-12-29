# Building paths: brief

Status: **finished in v2.11 (2026-12-29) and on for players.** **approved by Alonzo 2026-12-28, with all four recommendations.** Step 1 (Fire) is built (v1.73; v1.74 opened it to every hero and foe), Developer mode only, waiting for him to try it. (Written after "each wall should be like a path, you could go the earth path or a fire path maybe even an ice one"). Costs no Meshy credits.

## What it's for
Shaping the battlefield is Ironhollow's signature, and today it is one move: every hero raises the same earth wall. Paths turn it into a choice that changes how you fight.

## What the wall does today (read from the code, v1.72)
- One button, 22 stamina, up to three walls standing. A fourth breaks the oldest. Each takes three points of damage, and big blows do two.
- It stops projectiles, the Wyrm's breath and the Kite Knight's lightning line. It stuns the Warden and the Colossus out of a charge, and the Slag Hound out of a pounce.
- It gets in a boss's way when he walks.
- **It does not stop slams or sweeps.** They hit you through it.
- So it matters a lot in some fights and very little in others. Against the Demon King, for example, there is no reason to raise one.

## The three paths
You walk one path at a time, chosen at the Shrine. Same button, same limit of three, no new currency.

| | Earth | Fire | Ice |
|---|---|---|---|
| **You raise** | A stone wall | A wall of pure fire, summoned from the floor (Alonzo, v1.77) | A sheet of pure ice, summoned the same way |
| **Solid?** | Yes | No, everyone can cross it | Yes, but any hit breaks it |
| **Stamina** | 22 | 22 | 16 |
| **Stops projectiles** | Yes | No | One |
| **Boss runs into it** | Charge ends in a stun | He burns, and keeps coming | It shatters, he skids past and recovers slower |
| **Best for** | Waiting for the big opening | Bosses that keep moving | Quick, reactive play |
| **Weak spot** | Only big mistakes are punished | Doesn't protect you | You must keep raising it |

## Three steps on each path
Step 1 comes with the path. Steps 2 and 3 cost embers at the Shrine.

- **Earth:** 1. the wall. 2. *Bounce:* projectiles fly back at the boss. 3. *Shrapnel:* a wall that breaks throws stone at whoever broke it.
- **Fire:** 1. the burning fence. 2. *Fuel:* your own shots and swings through the fence carry fire. 3. *Flare:* parry beside a fence and it erupts.
- **Ice:** 1. the sheet. 2. *Shards:* breaking it chills everything close by. 3. *Black ice:* the ground it stood on stays slick, and a boss that crosses it stumbles.

Bounce and shrapnel were in the roadmap from the start but never built.

## Any hero, any path
The roadmap gave each hero one element. Here every hero can walk all three, and has one they are at home on: **Vael earth, Isolde ice, Ashka fire.** At home, building costs 4 less stamina. That is all, so nobody is punished for mixing. Wren has no home path yet. Lightning rods, from the roadmap, would be hers and a fourth path later.

## How bosses answer
Each main boss reacts in at least one way of his own. No path should be best everywhere.

| Boss | Earth | Fire | Ice |
|---|---|---|---|
| **Warden** | Charge stun | Stone barely burns | Skids on a charge |
| **Colossus** | Charge stun | Immune, and he feeds: the fence burns out as he crosses | Melts within seconds, but the steam chills him (he is weak to frost) |
| **Wraith** | Stops her soul orbs; she drifts through it | She is weak to fire and won't blink across it | Stops one orb |
| **Demon King** | He rips a wall out and throws it | Weak to fire, and he rushes through everything: the best answer to him | Slows the rush |
| **Seraph** | Bounces her swords | Immune | Shards can bring her down when she flies low |
| **Wyrm** | Blocks the breath | Wind from its wings puts it out | Weak to frost; blocks one bolt |

The Demon King's throw is a new attack, so it needs its own warning. It is the one exception to "no new boss moves" here, and it was already in the roadmap.

## Keeping fights hard
Starting numbers, to tune by playing:
- Fire and shrapnel together can do at most **8% of a boss's full health** per fight, and never the killing blow.
- A boss can be stunned or stumbled by building at most once every **8 seconds**. Today's Warden and Colossus stuns have no limit; they keep theirs until we've played it.
- Your own fire and ice never hurt you.
- Purist fights: paths allowed at step 1 only.
- The Pilgrimage: allowed at the steps you own.
- Echoes don't build.

## How it looks and sounds
- **Red and strong orange still mean danger.** Your fire is pale gold, and upright. Boss fire is flat on the ground and orange. The Molten Deep is the hard test.
- Ice is pale blue-white with a dark edge, so it can't be taken for the Wraith's teal attacks.
- Attack warnings always draw on top.
- Each path has its own rise and break: stone grinds, fire catches, ice rings and cracks.
- The button says what you raise: "Raise wall", "Raise fire", "Raise ice".

## Four calls for Alonzo
1. **When paths open.** Recommended: Earth from the start, Fire once Ser Branna's soul is at the fire (chapter 2), Ice once Ser Caspian's is (chapter 3). New toys arrive as you descend. Other way: all three from the start.
2. **Price of the steps.** Recommended: 600 embers for step 2 and 1,200 for step 3, about the same as weapon upgrades. Switching paths at the Shrine is free, and steps you've bought stay bought.
3. **Fire doesn't block.** Recommended, because it makes fire a truly different way to play. Other way: every path blocks, which is easier to learn but makes them feel alike.
4. **Naming.** Recommended: plain *Earth, Fire, Ice* for now. Names with lore would need your yes.

No new story text is needed to build this.

## Steps, each shown before the next
1. **Test Fire:** step 1 only, Vael against the Demon King, in Developer mode. Fire is the riskiest path: it doesn't block and could be mistaken for danger. The Demon King is where today's wall does least. If fire is fun there, the idea holds.
2. **Test Ice (built in v1.78, every hero and foe) and Earth's bounce (built in v1.79):** Vael against the Warden and the Wraith, still in Developer mode.
3. **All heroes, all foes, steps 2 and 3,** including gatekeepers and side bosses, plus how each boss answers (the answers are built in v1.80; the upgrades are not).
4. **The Shrine page, unlocks and prices,** then on for players behind one switch.

The old wall stays exactly as it is until step 4.

## Risks
- **Reading fire as danger.** If you flinch from your own fence in the test, its colour or shape is wrong.
- **Too easy.** Extra damage and stuns add up with fury, bleed and Echoes. That is what the two limits are for.
- **Clutter in portrait.** Three fences, a boss and an Echo is a lot. The limit may drop to two for fire.
- **Speed on phones.** Fences reuse the glow sprites we have, no downloads. It still needs a phone check.

## Pass bar for step 1
- The hero, the boss and every warning stay clear in both phone layouts with three fences up, in Lantern Street and in the Molten Deep.
- The damage limit holds, and fire never lands the kill.
- Damage and timing of the Demon King's own attacks are unchanged.
- Alonzo raises fire on purpose, not just because the button is there.

## Not in this pass
Free-form building, stairs, multi-story arenas, the lightning path, mixing two paths in one fight, new currency, crafting.

**Next after this:** the falling floor (the arena breaks at phase 2 and the fight drops one level). It gets its own brief.

## Ice tomb (built in v1.79 after he said "we might as well run both")
- **Trigger:** three ice walls close around him on different sides, standing or broken in the last 6 seconds.
- **What happens:** he is frozen solid for 2.2 seconds (2.8 if weak to frost). No damage of its own.
- **Limit:** once in each half of his health, like the tornado.

## Fire tornado (Alonzo's idea, 2026-12-28; built in v1.76 with these rules after he said "then the tornado")
His words: "if you make 3 fire walls around the boss it should almost turn into a tornado of fire that deals a decent amount of damage."
- **Trigger:** three fire walls up, close around him on different sides. Generous on purpose, since he keeps moving; a perfect triangle isn't needed.
- **What happens:** the three walls are used up, their fire is pulled in, and it spins around him for about 3 seconds.
- **Damage:** about 10% of his health over those seconds, on top of the walls' own 8% limit. Never the killing blow. It holds him in place for the first second only.
- **Limit:** once in each half of his health, so at most twice a fight.
- **Cost:** three walls cost 66 of 100 stamina, so it is already a commitment.
- **Foes that resist fire:** the Colossus and the Seraph are held but don't burn.
- **Looks:** pale gold, open ribbons of fire, so the boss and the red warnings stay visible through it.
