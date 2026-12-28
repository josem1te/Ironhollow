# The world after an ending: brief

Status: **approved by Alonzo 2026-12-28, with all three story calls.** Step 1 (the hall at dawn, v1.57): "Looks good". Step 2 (the Long Night hall, v1.58): "It's amazing". Step 3 (v1.59) is built in Developer mode and waits for his look before it goes on for players (`AFTER_LIVE`).

## What it's for
Today both endings drop the player back into the same hall, with the same fire and the same knights. The Last Bell even says the knights walked into the light, and then there they are. The hub should remember what the player did.

The rule: **the same rooms, changed by the choice.** No new places, fights or systems.

## The Long Night: the hall after Vael takes the throne
*The player has fewer than seven fragments. This world should feel like an unfinished job.*

- **Fire:** burns low and cold, as the ending says. Fewer embers, longer shadows.
- **Windows:** the stained glass goes dark. Every other candle is out.
- **Music:** the hub theme, slower and thinner, with the bell taken out.
- **The knights stay,** because nothing can end. Each has one new line (drafts):

| Knight | Line |
|---|---|
| Aldric | "Still quiet up there. I only asked for one ring." |
| Branna | "I keep feeding the fire. It doesn't take." |
| Caspian | "You said the vows again. I heard them from here." |
| Dain | "I told you not to sit in it." |
| Elian | "I've gone back to the first verse. There isn't a last one now." |
| Fenwick | "You climbed with pieces missing. Go back for them." |

- **War table:** the finale says how many fragments are still missing. That is the way out of this world.

## The Last Bell: the hall at dawn
*The reward for all seven fragments. This world should feel empty, warm and finished.*

- **Light:** morning comes through the stained glass in long gold shafts. It's the first sunlight since panel 1 of the opening.
- **Fire:** out. Grey ash and a thread of smoke.
- **The knights and the Ashkeeper are gone.** Each left one thing by their place. Walking up to it shows a line where "Talk" used to be (drafts):

| Whose | What's left | Line |
|---|---|---|
| Aldric | A small bronze bell | "The cloth is gone from the clapper." |
| Branna | Her gloves | "The stone under them is still warm." |
| Caspian | A white ribbon, folded | "The kind they tie on a grave." |
| Dain | His lantern | "He put it out himself." |
| Elian | A feather | "The song had a last note after all." |
| Fenwick | A strip of sailcloth | "A name is stitched on it. His own." |
| The Ashkeeper | A thin old crown in the ashes | "Too small to have been the King's." |

- **The Forge:** the First Smith is gone and his sword lies on the anvil, finished. Line: "Finished."
- **Sound:** no music at first. Birds, wind, then the Hollow motif once, slowly, in a major key. The bell never rings again: once was enough.
- **War table:** its prompt becomes "Remember the Descent". The fights are memories now, which explains why dead bosses can still be fought.

## What never changes
- Every station, fight, upgrade and save keeps working in both worlds.
- If a player never chose a knight's weapon or armour, the thing that knight left behind offers the same choice.
- The Shrine's Watcher stays as it is. The lore bible doesn't say what it is, so this brief doesn't guess.

## How it plays
- The hall changes when the player comes back from the ending. The latest ending decides which world it is.
- The Journal gets an "Endings" part: rewatch each ending seen, and choose which world the hall shows, including the hall as it was.
- A save that finished the game before this update gets the world of the best ending it has seen.
- One switch in the code turns the whole thing off.

## How I'd make it
In code, on the paintings already in the game, at no credit cost. The two hard parts are both in the dawn hall:
1. **Turning a night painting into morning.** The dark and the firelight are painted in.
2. **Removing the Ashkeeper and the flames.** The tool that took the knights out of the Shrine and Forge paintings can do this, but it left small smudges there.

So the dawn hall is built **first and shown alone**. If it doesn't hold up, the fallback is a new dawn painting of the same hall: Alonzo's own, or one from Meshy at about 9 credits, which needs its own approval. A new painting would have to match the old one closely, or the furniture and the walking area won't line up.

## Order of work, one approval each
1. The Great Hall at dawn, in Developer mode: light, cold fire, empty chairs, the seven things left behind.
2. The Long Night hall and the knights' lines.
3. The Forge, light in the other rooms, music, the Journal part. Then on for everyone.

## Calls only Alonzo can make
1. **The Ashkeeper's crown.** The strongest hint yet that she was the Queen. It never says so. Recommendation: keep it, since only players with all seven fragments see it.
2. **The Smith's finished sword.** The bible says it is never finished, because nothing ends. After the Last Bell, things end. This is new story. Recommendation: keep it.
3. **"Remember the Descent".** Treating later fights as memories is new story too. Recommendation: keep it.

## Not in this pass
A harder second playthrough, new rewards, endings for Wren, Isolde and Ashka, and drawn panels for the endings themselves (they are text on black today; the opening's towers at sunrise would be a good last picture later).
