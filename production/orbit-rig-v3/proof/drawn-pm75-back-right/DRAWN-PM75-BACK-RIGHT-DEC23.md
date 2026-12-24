# Drawn p-75 worm's-eye right profile → back-right in-betweens (Dec 23) — COMPLETE 3/3

Gap y90 p-75 (right side profile, worm's-eye) to y135 p-75 (back-right
3/4, worm's-eye). Generated ONE AT A TIME, newly drawn, identity-locked
to both anchors cell-y90_0_p-75 + cell-y135_0_p-75 (retry cells also
+ drawn y123.75), viewed after each generation. Purple cowl, white
suit, black cape, solid magenta background. NO warp / composite /
transform. NO sheet / git this lane.

STATUS: COMPLETE 3/3, GATE PASS. y123.75 landed in the prior lane
(y101.25/y112.5 then service_overloaded). Retry lane Dec 23 generated
y101.25 then y112.5 serially, one at a time, NO overload this time.
y101.25 (raw 5e67abf8) landed first try. y112.5 attempt1 (ec8df314,
measured w611) and attempt2 (5cf02f74, w400) were superseded on
measured width; attempt3 (7c8b20ed, w597) used. Superseded raws stay
in proof/drawn-pm75-back-right/raw/, documented, not used as cells.

Process: proof/drawn-pm75-back-right/process_pm75_back_right.py —
magenta flood key, enclosed magenta pockets keyed (y101.25: 229 px,
y112.5: 0, y123.75: 0), despill, measured palette correction to cowl
target (90,30,90) with 0.25 shading retention, alpha restored 255 on
cowl/emblem, mild unsharp RGB-only radius2 percent60 x3. Raw 1280x1920
resized once (LANCZOS) to 800x1200. Existing y123.75 cell was NOT
reprocessed in the retry lane (sha256 unchanged
6ca0d5ca3974a2110b2bdb5f59ba7552834a7bdcb4ff18274e6260e4d5ea87a8).
Scale lock: anchors alpha bbox h1009 top129 bottom1137 (y90 w449,
y135 w712); register only if height deviation >3% — none registered
(y101.25 h996 top133 dev 1.29%, y112.5 h993 top137 dev 1.59%,
y123.75 h992 top140 dev 1.68%).

Strip viewed (y90 → y101.25 → y112.5 → y123.75 → y135): turn read
monotonic — white torso/arm on the left shrinking from full profile
to arm sliver, cape covering more of the back and symmetrizing from
pointed diagonal to trapezoid, enormous soles rotating from
horizontal/diagonal to vertical ovals, separating and equalizing,
skin sliver vanishing by y123.75. HONEST FLAG: measured widths
449 → 494 → 597 → 575 → 712 — one width inversion y112.5 → y123.75
of 22 px (y112.5 cape-corner flare), despite two narrower redraw
attempts (w611, then w400 overshoot). Heights 1009/996/993/992/1009,
tops 129/133/137/140/129. ahash16 neighbor distances 29/33/12/41,
0 identical (y112.5 vs y123.75 = 12, closest pair, silhouettes
similar; arm sliver, cape point and head offset still distinct).

- y101.25 p-75 — mostly right profile beginning to turn back-right,
  tiny tan skin sliver, white torso/arm left, cape widening right to
  a point, enormous diagonal unequal soles, worm's-eye
- y112.5 p-75 — halfway right-profile to back-right, pinpoint
  skin/eye sliver at cowl edge, cape majority asymmetric trapezoid,
  moderate white arm sliver left, both enormous vertical soles
  unequal and separated, worm's-eye
- y123.75 p-75 — mostly back-right, no skin/eyes, cape near-full
  asymmetric trapezoid, larger white arm sliver at left cape edge,
  both enormous vertical oval soles unequal, worm's-eye

Cells: assets/cells354-drawn/pm75-back-right/ (800x1200 RGBA, 3/3)
Strip: proof/drawn-pm75-back-right/strip-pm75-right-to-back-right.png
Individual proofs: proof/drawn-pm75-back-right/proof-cell-y*_p-75.png
Audit: proof/drawn-pm75-back-right/audit-pm75-back-right.json
Palette: after_mode y101.25 (90,30,89), y112.5 (90,30,90),
y123.75 (90,30,90) pre-unsharp; gate cowl modes (90,30,89) delta
[0,0,1], (90,30,90) delta [0,0,0], (96,36,96) delta [6,6,6] vs
target (90,30,90); cowl-alpha-interior 0 semi-transparent px each
(proof/drawn-pm75-back-right/palette-correction.json).
GATE PASS all 3 cells + strip + 3 proofs (gate.py, exit 0; cell
sharpness lap y101.25 2361.3 / y112.5 2038.5 / y123.75 978.2, strip
2415.9, floor 400; halo 0 everywhere).
Cell sha256: y101.25
6f755855f8056b32c3a6a37e937218a29857251c53040272aa251ab9e3e1380a,
y112.5 5a18e5153ae7ae4b64e87710311c2402e2676b759664ab25daf3f0bd9c2c6db2,
y123.75 6ca0d5ca3974a2110b2bdb5f59ba7552834a7bdcb4ff18274e6260e4d5ea87a8.

— Muse Cape
