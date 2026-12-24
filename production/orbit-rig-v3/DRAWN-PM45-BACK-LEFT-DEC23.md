# Drawn p-45 back-left y168.75/y180, y191.25 MISSING (Dec 23)

Generated ONE AT A TIME serially, viewed after each, newly drawn,
identity-locked to SAME-YAW p-30/p-60 neighbors (y168.75 drawn
pm30/pm60-back; y180 spherical anchors, no drawn cells at that yaw;
y191.25 drawn pm30/pm60-back-left intended). NO warp/composite/
transform/sheet/git. Magenta flood key, clean alpha, cowl (90,30,90).
Raw 1280x1920 resized once LANCZOS to 800x1200. Enclosed magenta
pockets keyed 414 / 10 px.

**y191.25 MISSING 2/3**: generation returned service_overloaded and
was not retried in this lane; parent to re-dispatch that single cell.

Scale lock (alpha bbox h vs mean same-yaw p-30/p-60):
y168.75 h1105 vs 1114 (-0.81%, no register);
y180 measured h1068 vs 1116 (-4.3% >3%, uniform-registered 1.0449
single resample from raw, final h1116 top53).

Strip viewed: both NEW read pitch-halfway (head/cape hem/boot-sole
size intermediate p-30 -> p-45 -> p-60). FLAG y168.75 steep bias
(ahash 28 vs p-60 / 43 vs p-30). y180 balanced (45 vs p-30 / 40 vs p-60).

- y168.75 p-45 — nearly straight back, no face, image-left arm a
  touch more visible, large boot soles, low -45 (steep bias flagged)
- y180 p-45 — straight back symmetric, no face, both arms equal,
  symmetric cape hem, medium-large boot soles, low -45
- y191.25 p-45 — MISSING, see above

Cells: assets/cells354-drawn/pm45-back-left/ (800x1200 RGBA, 2 cells)
Strip: proof/drawn-pm45-back-left/strip-pm45-back-left-pitch.png
(per yaw p-30 | p-45 NEW yellow | p-60; y191.25 row MISSING box)
Proofs: proof/drawn-pm45-back-left/proof-cell-y*_p-45.png
Audit: proof/drawn-pm45-back-left/audit-pm45-back-left.json
ahash16 pitch (vs p-30 / vs p-60): y168.75 43/28, y180 45/40, 0 identical.
Yaw neighbor y168.75 vs y180: 20.
Palette before modes (88,26,95)/(100,29,117), after (90,30,90) both,
semi-transparent purple 0 px (process_pm45_back_left.py).
Unsharp RGB-only percent60 x3.
GATE PASS 2 cells + strip + 2 proofs (gate.py --lane drawn-pm45-back-left
exit 0; sharpness lap 1998.7/1211.5 floor 400, halo 0).

— Muse Cape
