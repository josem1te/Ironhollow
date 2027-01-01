# Ser Aldric: the bell that ate him (brief, 2027-01-01, WAITING FOR ALONZO'S APPROVAL)

Alonzo: "Make his head a bell, like he's been consumed by it, also I feel like sound should be one of his abilities".

## Look
- Picture 2 (`art/reference/aldric-picture-2.webp`): a cracked bronze bell in place of his head, eyes in the crack, bronze growing into the armour.
- The great bell on his back goes: one bell, and it is him. He keeps the mace, the bell shield and the torn cloak.
- His freed soul at the fire keeps the man's own helm. The bell lets go of him when he falls. No new story text.
- His portrait painting still shows the old helm. It needs a repaint before or with his live release (separate approval).

## New attack: the Toll
1. He stops, bows, and strikes his own head with the mace. Warning about 1.2 s: red circle at his feet, the music drops away.
2. Waves of sound roll out across the floor, one beat apart: two above half health, three below.
3. Answers, all readable with the phone muted:
   - **Roll** through each wave.
   - **Stand behind a raised wall:** sound breaks on it. Each wave cracks the wall.
   - **Parry** a wave as it reaches you: it goes back and staggers him a little.
- Damage starts at 14 a wave (a normal shockwave is 20). At most once every 12 s, never with his omen or another wave attack.
- His early-ring fake (`kbell`) stays as it is.

## Rules it keeps
- The great bell stays silent until the secret ending. His is small, cracked and dull, and must not sound like it.
- Waves are red with a pale edge (`dRing`). Reduce flashing and high-contrast zones apply.
- It teaches walls right before the Hollow Warden, whose charge is beaten by walls.
- `ok:false` removes it. Developer mode first, then live after approval. Needs a case in `ecTick` if an Echo can copy it.

## Order
1. Model and skeleton (about 35 credits, 53 of 60 in all).
2. Aldric in the Cast lineup. 3. The Toll in Developer mode. 4. Both live after approval.
