# Echoes of your deaths: brief

Status: **approved by Alonzo 2026-12-28, with all three calls.** Step 1 (Vael against the Warden, Developer mode only) was approved ("Feels like me"). Step 2 (all heroes and foes, still Developer mode only) is built in v1.65. Step 3 is done: Alonzo said "Turn Echoes on" (2026-12-28), and players have them since v1.66. Costs no Meshy credits.

## What it's for
Dying to a boss should give you something back. Your last try stays behind as a ghost, an Echo. Next time, you can wake it and it fights beside you, once, until it falls the way you fell.

It fits the lore bible: "in a land where nothing ends, your failed attempts linger and can be called to fight beside you."

## How it plays
1. **You die.** The game remembers that try: hero, weapon, helm, cape and colours, how you moved around the boss, which attacks you used, and what killed you.
2. **You come back.** A pale mark waits near where you start. It is the same spot as your dropped embers when you have some, so one touch does both.
3. **You choose when.** Walk over the mark to wake the Echo. No new button. Use it early, or save it for the second phase.
4. **It fights.** It keeps to the side of the boss you kept to and swings in the order you swung. The boss turns on it now and then, which gives you a moment to heal or land a heavy.
5. **It falls to the same attack that killed you.** You see that attack from outside, with its warning, and see what you should have dodged. That is the "death teaches" pillar as a picture.

There is one Echo per foe, always from your latest death there. It is gone once you beat that foe.

## One change from the roadmap
The roadmap says the ghost "replays what you did". An exact replay would look broken: the boss won't be standing where it stood last time, so the ghost would swing at empty air. Instead it repeats your **habits** (distance, side, combo, rhythm) around where the boss is now. It should still feel like you.

## Keeping fights hard
Starting numbers, to tune by playing:

| | Initiate | Knight | Hollow |
|---|---|---|---|
| Most damage it can do, of the boss's full health | 12% | 8% | no Echo |
| Longest it stays | 20 s | 14 s | |
| Boss attacks it can draw | 3 | 2 | |

- It can't land the killing blow, stagger the boss or trigger bleed and other effects.
- It gives you no fury and no weapon-ability progress.
- Dying many times doesn't make it stronger.
- A win with an Echo can earn at most an A. An S stays yours alone.
- No Echo in the Squire's fight, the Pilgrimage, Purist, or practice and trial fights.

## How it looks and sounds
- Your own hero's sprite, washed pale and see-through, with ash drifting off it. Never red.
- Its hits show pale marks and no damage numbers, so the screen stays readable.
- It always draws under attack warnings.
- It wakes with a breath and a low note, and falls into ash with a soft one. No bell.

## Three calls for Alonzo
1. **How you call it.** Recommended: walk over the mark, so you pick the moment. Other way: it joins by itself at the start, which is simpler but wastes it.
2. **The finale.** Recommended: no Echo against the Oath. That fight is already Vael against himself, and he should face it alone.
3. **After the Last Bell.** Recommended: no Echoes in that world. Everything that couldn't end has ended, so nothing lingers. After the Long Night they still come.

One new line, a draft, from the Ashkeeper the first time you return with an Echo waiting: *"You left some of yourself down there. It hasn't stopped fighting."*

## Steps, each shown before the next
1. **Test:** Vael against the Warden only, in Developer mode. This answers the big question: does it feel like you, or like a random helper?
2. **All heroes and foes:** the other three heroes, the other main bosses, gatekeepers and side bosses. The Choir of Two and the flying Kite Knight need extra care.
3. **On for players,** behind one switch so it can be turned off.

## Risks
- **Screen clutter in portrait.** Three figures on a small screen. If the hero or a warning is harder to spot, the Echo gets fainter or stays further away.
- **Too easy.** The cap limits its damage, but drawing attacks may matter more. That is what the boss-attacks limit is for.
- **Speed on phones.** One more sprite and no download, so it should be small, but it needs a real phone check.

## Pass bar for step 1
- Across test fights, it never goes over its damage cap or lands the kill.
- With the Echo awake, the hero and every warning stay clear in both phone layouts.
- It falls to the attack that killed you, or, if that attack doesn't come before its time is up, it fades out.
- Alonzo says it feels like his last try.

## Not in this pass
Several ghosts at once, other players' ghosts, upgrades for the Echo, new currency.
