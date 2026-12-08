# Combat set: YOLO annotation summary

Selected and annotated: 40 of 66 frames (1280 x 720), chosen to cover every area of the map, ropes and ladders, other players, drops, and combat.

| ID | Class | Boxes | Images containing |
|---|---|---|---|
| 0 | player | 40 | 40 |
| 1 | monster | 112 | 36 |
| 2 | ladder | 123 | 36 |
| 3 | meso | 15 | 11 |
| 4 | item | 6 | 6 |

Total boxes: 296.

## Conventions (same as the first batch)

- Boxes are tight to the sprite. Name tags, damage numbers, HP bars and skill effects are excluded.
- `ladder` covers rope ladders and hanging ropes, clipped at the frame edge and the opaque status bar.
- The other player (NaluckyTtemo), other players (verybased, the player at bottom right), the NPCs (Robin, Aperella, Sam), the pet, and all UI are excluded.
- `item` is a snail-shell drop.

## Frames flagged for manual review (15)

| Image | Reason |
|---|---|
| frame_000300.png | two snails overlap behind player attack; split by eye |
| frame_000720.png | snail partly hidden by minimap |
| frame_000840.png | snail under hit effect; box approximate |
| frame_001560.png | player overlapped by snails and meso; tag partly hidden |
| frame_001620.png | snail mostly hidden behind another player; three snails cut off at top edge (bottom ~12 px visible) |
| frame_001800.png | possible fading snail behind damage number at ~1060,540 left unlabelled |
| frame_002880.png | snail shell drop labelled item |
| frame_003000.png | snail shell drop labelled item |
| frame_003120.png | snail shell drop labelled item |
| frame_003240.png | snail under hit flash; snail shell at right edge labelled item |
| frame_003300.png | snail under hit flash; partial shell at right edge labelled item |
| frame_003360.png | partial shell at right edge labelled item |
| frame_003480.png | snail fading out (dying) labelled monster |
| frame_003720.png | snail knocked into the air beside player, overlapping a meso |
| frame_003840.png | player standing in front of ladder top |
