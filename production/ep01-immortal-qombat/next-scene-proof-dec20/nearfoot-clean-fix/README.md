# Ep01 near-foot clean-alpha fix (Dec20 17:54 CST, NOT APPROVED pending verdict)

Owner: little square crop on the foot closest to Pantera cutting off part of
the toe; clean alphas only.

Root cause measured: rig piece Leg_Back.png (168x637) toe reaches x166,
1px right margin, 37-row straight vertical alpha run = square-cut toe in
the source slice. Existing Leg_Back_GRAFTED.png carries the full toe in
exact leg coordinates (anchor unchanged) but the rig still pointed at the
cropped slice.

Fix only: fixed piece Leg_Back_NEARFOOT_CLEAN.png = grafted full-toe piece
padded right/bottom (234x647, margins 20/10, border alpha 0, toe straight
run 4 rows). No other piece, pose, placement, scale or timing changed.
Ep01 8s proof rebuilt from fight-v2 builder with only that piece swapped.
Gate: proof/gate.json. Before/after + zoom eye-checked: full rounded toe,
no flat cut, rest of figure unchanged.
