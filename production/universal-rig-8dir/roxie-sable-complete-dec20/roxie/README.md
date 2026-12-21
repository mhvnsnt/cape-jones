# Roxie spherical 40 cells — spy-catsuit variant (NOT APPROVED, pending owner verdict)

40/40 present, 0/40 missing. 8 yaw (front, 3q-front-right, side-right, 3q-back-right,
back, 3q-back-left, side-left, 3q-front-left) x 5 pitch (+60 top-down, +30 high, 0 level,
-30 low, -60 bottom-up). Per pitch 8/8, per yaw 5/5. See proof/gate.json.

OUTFIT VARIANT (honest note): all 40 cells wear the approved full-coverage spy catsuit
(orange tiger, long sleeves, full-length legs; outfit swap approved Dec 20 16:55) + gold
pendant + pink platform heels. Cold-open orange tiger two-piece generation was
media-safety-blocked twice; the two-piece exists as approved golden front
(refs/approved-front-ref.jpg) and the prior 1/40 pack in cape-spherical-all-dec20.
This catsuit pack is internally consistent across all 40 cells. Identity held: fair skin,
long red hair, blunt bangs covering eyes (eyes never shown), red lips, tallest build.

Route: 2 generated identity-locked sheets (sheets/, 5 yaw x 3 pitch + 5 yaw x 2 pitch),
eye-checked standalone, silhouette-component cut (no square crop), clean alpha border 0
all cells, canonical figure height 1400px similarity-only scale, left yaws baked
vertical-axis mirrors of right yaws (never runtime negative scale). GP color overlays
skeleton/full-linework/combined per cell (gp/, 120 files; pose landmarks 23/23 valid
every cell, rtmlib lightweight wholebody). Proof: proof/roxie-spherical-40cell-chart.jpg,
proof/roxie-spherical-40cell-gp-chart.jpg, proof/roxie-spherical-turntable.mp4
(720x960, 4fps, 44 frames: yaw tour at every pitch + chart hold). Build: build_roxie.py
(run with cape-measure-dec20-venv python; ROXIE_ROOT env overrides output root).

Defects (eye-checked): +30 and -30 rows read mild (pitch separation from level subtle);
-60 pink platform heels oversized in foreground; +60 side/back and +30 3q/back feet in
slight stepping offset, not perfectly symmetrical neutral; proportions slightly fuller
than approved front ref.
