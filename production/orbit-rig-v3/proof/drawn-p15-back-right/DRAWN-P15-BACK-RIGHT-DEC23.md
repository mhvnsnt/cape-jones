# Drawn p+15 back-right pitch in-betweens (Dec 23)

Pitch halfway between p+0 (eye-level) and p+30 (slightly high) at
y101.25 / y112.5 / y123.75. Generated ONE AT A TIME (3 sequential
calls, no redraws, no reassignment), newly drawn, identity-locked
each call to the same-yaw p+0 + p+30 anchors. NO warp / composite /
transform. Magenta flood key, enclosed magenta pockets keyed
(y101.25: 497 px, y112.5: 362 px, y123.75: 5,125 px), despill,
measured palette correction to cowl target (90,30,90), alpha restored
255 on cowl/emblem, mild unsharp RGB-only radius2 percent60 x3.
Raw 1280x1920 resized once (LANCZOS) to 800x1200.
Script: proof/drawn-p15-back-right/process_p15_back_right.py.
Scale lock: alpha bbox heights 1108 / 1085 / 1112 vs anchor means
1104 / 1093.5 / 1107.5 (deviation 0.36% / 0.78% / 0.41%) — within 3%,
NO registration.

- y101.25 p+15 — just past right profile toward back-right, narrow
  profile face with all-white eye, cape wider on the left, very
  slightly high angle
- y112.5 p+15 — halfway side-to-back-right, profile-leaning, tiny
  eye/cheek sliver at cowl edge, cape wider not yet covering back,
  very slightly high angle
- y123.75 p+15 — nearly back-right 3/4, tiny cheek sliver at cowl
  edge, cape covering most of back, both legs visible, very
  slightly high angle

FLAG — pitch quantization: each p+15 silhouette sits very close to
one anchor (alpha IoU 0.989 vs p+0 at y101.25, 0.992 vs p+30 at
y112.5, 0.995 vs p+0 at y123.75; ahash16 pitch-neighbor distance 0
vs that anchor). Interiors are newly drawn (opaque-union pixel diff
15.0% / 13.4% / 10.0% vs the near anchor), not copies, but the
15-degree pitch step reads subtle. Also pre-existing anchor
inconsistency at y123.75: p+0 near arm right / cape left vs p+30
near arm left / cape center-right; p+15 follows p+0, so the
p+15 → p+30 step there is large (ahash16 75). Owner verdict on
pitch reads.

Presentation this lane per parent direction: separate pitch strip
(per yaw p+0 / p+15 / p+30) + individual proofs. NO sheet / git.

Cells: assets/cells354-drawn/p15-back-right/ (800x1200 RGBA)
Strip: proof/drawn-p15-back-right/strip-p15-back-right-pitch.png
Individual proofs: proof/drawn-p15-back-right/proof-cell-y*_p+15.png
Audit: proof/drawn-p15-back-right/audit-p15-back-right.json
Yaw neighbor ahash16 distances at p+15: 16 / 47.
Pitch neighbor ahash16 per yaw: y101.25 0/7, y112.5 18/0,
y123.75 0/75.
Palette: generated cowl modes (89,29,88)/(89,29,86)/(89,29,90),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p15-back-right/palette-correction.json).
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 3147.7/2684.1/3339.0, floor 400;
cowl mode delta [0,0,0]; halo 0 px).
Strip viewed: identity/palette consistent, monotonic yaw turn at
p+15, pitch step subtle per flag above.

— Muse Cape
