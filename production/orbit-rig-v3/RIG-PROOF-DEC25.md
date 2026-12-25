# Rig Proof — 8 Directions (Dec 25)

Owner challenge: 3Q/back/side assemblies look like sheets, not puppet rigs; pupils present; prove movement + eye swap or admit sheet.

## Method
For each direction: pieces in `assets/pieces-<dir>/` composited at template-matched offsets (RGB diff 0.0 at fixed y-bands for most pieces), then forearm, shin, and head rotated on pivots over 24 frames. GIFs in `proof/rig-proof/<dir>-rig-proof.gif`.

## Verdict per direction
| Direction | Pieces | Moves? | Clean puppet rig? | Eyes |
|---|---|---|---|---|
| front | 12 | yes | closest — pivots measured, eye swap works | all-white bank piece `eyes-default-blank.png` (450×222) swaps onto head exact |
| 3q-front-right | 12 | yes | NO — band-sliced extracts, straight cuts reveal on rotation | pupils baked into head piece; no per-angle eye bank |
| 3q-front-left | 12 | yes | NO — mirror of right, same cuts | pupils baked in |
| back | 12 | yes | NO — cape/shin mismatch, shin pieces don't match sheet (diff 73/198) | no face |
| side-right | 8 near-side only | yes | NO — far limbs missing, straight cuts | pupil baked in |
| side-left | 8 near-side only | yes | NO — mirror of right | pupil baked in |
| 3q-back-right | 12 | yes | NO — band cuts, thigh_L fill 0.008 (near-empty) | no face visible |
| 3q-back-left | 12 | yes | NO — mirror, thigh_R near-empty | no face visible |

## File evidence
- Pieces exist and move — not flat sheets. Piece alpha area / sheet alpha area = 1.13–1.47 (overlap/completion present).
- BUT most pieces match the direction sheet at RGB diff 0.0 at fixed y-bands (head 7, torso 207, upper_arm 270, forearm 529, pelvis 627, thigh 704, shin 977): they are band-sliced extracts of the sheet, not drawn separate symbols. Rotation reveals straight/square cut edges and torso chunks inside forearm pieces.
- Left/right directions are pixel mirrors (head mirror-identical verified side + 3Q).
- Pupils: baked into 3Q/side head pieces. Eye bank is front-canvas only (450×222); front swap proven in front GIF, per-angle eye pieces do not exist yet.
- Pack approval: NOT APPROVED pending verdict (cape-jones-v2); front likeness approved only.

## Honest conclusion
Owner substantially right: assemblies presented were sheet images; underlying pieces move but are not golden-method puppet rigs except front approaching it. Owed: drawn complete pieces per direction, per-angle eye/expression swaps, far-side limbs for side rigs.

— Muse Cape (rig proof lane)
