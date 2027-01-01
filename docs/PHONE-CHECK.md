# Phone check (2027-01-01, for Alonzo)

One run of five fights, about 15 minutes. Developer mode on (Settings), sound on. Losing is fine: every fight counts.
The phone measures smoothness by itself (v2.55); "Copy test log" on any end screen has the numbers.

| # | Fight | Where | The one question |
|---|---|---|---|
| 1 | The Squire | Descent map, top: The first fight | Does he read as a skeleton? |
| 2 | Ser Aldric | Map, chapter 1 gatekeeper | Is the Toll (his bell waves) fair? |
| 3 | Magma Colossus | Map, chapter 2 boss | When the lava walls rise, can you still see what will hurt you? |
| 4 | The Drowned Hart | Settings > Fight the Drowned Hart (test) | Is he too busy to read? |
| 5 | Crimson Seraph, to her second half | Map, chapter 5 boss | Do her red wings ever look like a warning? |

Then: Copy test log, paste it in the chat with the five answers.

What the numbers mean: 55 to 60 frames a second is smooth; under 45, or more than 10% slow frames, gets a smoothness pass for that fight first. A phone in Low Power Mode may cap at 30, so switch that off.

The older, smaller checks stay in `START_UP.md`. These five cover the heaviest fights; if they run well, the lighter knights very likely do too.

## Results
- 2027-01-01, first log: Ser Aldric 60 frames a second, 0% slow, longest hitch 33 ms, upright. The other nine fights in that log have no smoothness numbers, so they were most likely played before v2.55. Still to play: Squire, Colossus, Hart, Seraph.
