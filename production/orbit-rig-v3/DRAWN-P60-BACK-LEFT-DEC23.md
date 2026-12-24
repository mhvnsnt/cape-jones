# Drawn p+60 back → back-left in-betweens (Dec 23) — COMPLETE 3/3

Gap y180 p+60 (straight back high-angle) to y225 p+60 (back-left 3/4
high-angle). Generated ONE AT A TIME, newly drawn, identity-locked to both
anchors passed each call. NO warp / composite / transform; no
cells354-spherical intermediate warp cells used as sources.
Magenta flood key incl enclosed pockets, clean alpha, palette-locked
PALETTE-LOCK-DEC22 (cowl target (90,30,90)).
Raw generations 1280x1920, resized once (LANCZOS, declared in gate sidecars)
to 800x1200 before key. Enclosed bright-magenta pockets keyed
(y191.25: 9 px, y202.5: 307 px, y213.75: 502 px).

**y213.75 redrawn Dec 23:** its first generation call failed
`service_overloaded` (no file created); redrawn in a single-cell lane,
1 generation, identity-locked to both anchors, reads three-quarters toward
back-left with a small cheek sliver and right arm barely peeking.
Alpha bbox [132,52,665,1152] vs y225 anchor [148,48,650,1167] — scale on
anchor. Reprocessing y191.25/y202.5 from raw reproduced them byte-identical
(sha256 unchanged).

- y191.25 p+60 — nearly straight back, no face, left arm slightly more
  prominent, cape near symmetric, high angle
- y202.5 p+60 — halfway back to back-left, tiny cheek hint, left arm
  prominent, right arm smaller, cape asymmetric, high angle.
  FLAG: alpha bbox [129,76,670,1101] vs anchors ~[.,48,.,1168] — figure
  ~8% smaller scale; angle read correct, owner verdict.
- y213.75 p+60 — three-quarters toward back-left, small cheek sliver
  (less face than y225 anchor), left arm prominent, right arm barely
  peeking behind cape, cape asymmetric to a point, high angle.
  No visible eye/pupil.

Cells: assets/cells354-drawn/p60-back-left/ (800x1200 RGBA, each + .gate.json)
Strip: proof/drawn-p60-back-left/strip-p60-back-to-back-left.png
(5 cells: y180 anchor, y191.25, y202.5, y213.75, y225 anchor)
Proofs: proof/drawn-p60-back-left/proof-cell-y191_25_p+60.png,
proof-cell-y202_5_p+60.png, proof-cell-y213_75_p+60.png
Audit: proof/drawn-p60-back-left/audit-p60-back-left.json
Neighbor ahash16 distances: 32 / 39 / 33 / 20 — 0 identical
(last step smallest, y213.75 sits closest to the y225 anchor, still distinct).
Palette: generated cowl modes (104,25,120)/(98,30,112)/(103,30,116),
measured correction to (90,30,90), after modes (90,30,90)/(90,29,91)/
(90,30,90), cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p60-back-left/process_p60_back_left.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior.
GATE PASS y213.75 cell + 5-cell strip + individual proof (gate.py exit 0;
y213.75 cell sharpness lap 669.0, floor 400; cowl mode delta [0,0,0];
halo 0 px). Prior cells/strip/proofs GATE PASS earlier Dec 23
(cell sharpness lap 713.8/634.4).
Clean sheet: proof/clean-97-sheet.png + proof/clean-97-manifest.json
(94 prior + 3 NEW labelled, slots #51-53 after y180 p+60; prior NEW stripped).
QC re-run Dec 23 evening (independent lane): likeness/proportion vs y180/y225
anchors + front identity PASS y191.25/y213.75; cowl modes (90,30,90)/(90,29,91)/
(90,30,90) palette-lock target, semi-transparent px 0, magenta residue 0,
halo 0, gate.py PASS cells+strip+clean-97 sheet. Neighbor ahash16 32/39/33/20.
FLAG y202.5: scale drift CONFIRMED bbox h1026 vs anchor-interp ~1115 (-8%),
top y76 vs ~50. Redraw attempted Dec 23 evening, image service overloaded
(no file); cell ships PENDING VERDICT with flag, redraw owed before approval.
Note: anchors cowl mode (98,34,119); fills corrected to standing batch target
(90,30,90) per PALETTE-LOCK batch practice — owner verdict.
Clean unique: 94 prior + 3 pending verdict = 97/360.
Owner verdict on angle reads + y202.5 scale flag.

— Muse Cape
