# Maple-Automated-Lab: annotation dataset summary

Source: 191 frames, 1280 x 720, MapleStory GMS (map: Maple Road, Snail Hunting Ground I). Format: YOLO.

## Object counts per class

| ID | Class | Boxes | Images containing |
|---|---|---|---|
| 0 | player | 189 | 189 |
| 1 | monster | 676 | 182 |
| 2 | ladder | 614 | 191 |
| 3 | meso | 69 | 52 |
| 4 | item | 8 | 7 |

Total boxes: 1556. Images with no target objects: 0.

## Annotation conventions

- Boxes are tight to the visible sprite pixels. Name tags, damage numbers, HP bars, shadows and skill effects are excluded.
- `ladder` covers both rope ladders and hanging ropes (every climbable). Boxes are clipped at the frame edge and at the opaque status bar. Slivers under 8 px wide at a frame edge are skipped.
- `monster` is the Snail (the only monster type in this footage). The NPCs Sam and Aperella and the other player 9527MM are excluded.
- `item` is the snail-shell drop. `meso` is the coin, including edge-on spinning coins.

## Images requiring manual review (36)

| Image | Reason |
|---|---|
| frame_000135.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_000315.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_000735.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000750.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000825.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000840.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000855.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000870.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_000885.png | item_drop: snail shell drop labelled as item, confirm class |
| frame_001110.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001140.png | fast_camera_move: camera jump, check ladder/rope alignment |
| frame_001155.png | no_player_detected: player not visible or not identifiable, check manually; fast_camera_move: camera jump, check ladder/rope alignment |
| frame_001170.png | no_player_detected: player not visible or not identifiable, check manually; fast_camera_move: camera jump, check ladder/rope alignment |
| frame_001185.png | fast_camera_move: camera jump, check ladder/rope alignment |
| frame_001200.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001320.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001335.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001755.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001830.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001845.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001860.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001890.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_001920.png | edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_001995.png | edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002025.png | edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002040.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_002085.png | overlapping_snails: touching snails were split automatically, check box split; edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002130.png | overlapping_snails: touching snails were split automatically, check box split; edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002190.png | edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002235.png | edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002265.png | overlapping_snails: touching snails were split automatically, check box split; edge_on_meso: spinning coin seen edge-on, narrow box |
| frame_002295.png | overlapping_snails: touching snails were split automatically, check box split |
| frame_002775.png | player_under_effect: level-up or skill effect covers player, box edges approximate |
| frame_002790.png | player_under_effect: level-up or skill effect covers player, box edges approximate |
| frame_002805.png | player_under_effect: level-up or skill effect covers player, box edges approximate |
| frame_002820.png | player_under_effect: level-up or skill effect covers player, box edges approximate |

## Comparison with the 8 seed labels supplied

Every seed object was matched by a box of the same class (IoU 0.42 to 0.92, median about 0.66). The seed boxes carry about 3 to 8 px of padding, while these boxes are tight. Re-pad all boxes if the loose style is preferred.
