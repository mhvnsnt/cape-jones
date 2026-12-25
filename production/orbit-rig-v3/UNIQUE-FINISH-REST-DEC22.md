# Unique drawn finish batch 2 — lane unique-finish-rest (Dec 22)

Scope: remaining transform cells pitch +75(1) +30(2) +15(3) 0(3) -15(4) -30(3) -45(10) = 26.
Pitch +60/+45 untouched (batch 1). Claim: lane-claims.json `unique-finish-rest`.

Method: 4 identity-locked media.image_gen magenta sheets (master
`assets/master/MASTER-figure-front-nopupils-native.png` + drawn/source anchors),
matrix grids with neighbour anchor panels (not installed). Magenta-keyed clean
alpha, registered 800x1200 to prior transform bbox, one LANCZOS resample,
replaced cells archived `assets/superseded-do-not-use/unique-finish-rest/`.
All-white eyes NO pupils. Script + report:
`assets/generated-drawn/unique-finish-rest/process_unique_finish_rest.py`,
`install-report.json`. Proof: `proof/sheets354-unique/finish-rest.png`.

## Honest count: installed 11/26, rejected 15 kept transform
Installed: y11.25_p-15, y11.25_p-30, y123.75_p-45, y236.25_p-30,
y180.0_p-45, y191.25_p-45, y303.75_p+75, y303.75_p+30, y303.75_p+0,
y292.5_p-15, y292.5_p-30. Opaque magenta px 0 all; max halo 0.376%.

Rejected (kept existing transform cell, NOT flipped — flipping would be
transform-derived, not unique drawn):
- Sheet A all 10 targets (y213.75/225/236.25 at +15/0/-15/-45): mirrored back
  quadrant, arm image-left/cape right, reads yaw ~135 quadrant.
- y202.5_p-45, y247.5_p-45, y258.75_p-45: same mirrored quadrant (sheet C bottom row).
- y11.25_p-45: feet clipped at sheet bottom edge.
- y292.5_p+30: round white dot eye defect.

Remaining in these rows: 15 transform cells. Next pass should prompt the
213-258 back quadrant explicitly as "white arm on image-RIGHT, cape on
image-LEFT" with a y225_p+30-style anchor as first reference.

— Muse Cape
