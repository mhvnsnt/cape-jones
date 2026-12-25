# Raw-alpha GATE-FAIL regen ib 14,15,16,17 — single-panel 800x1200
Method: magenta-composited anchor refs (refs/), one single-panel generation
each (gen/), ONE magenta-dominance key only (key.py: g<90 & r>g+80 &
b>g+60 & r>110, alpha binary, RGB untouched), no other processing.
Gate: gate.py per staging file (sidecar copied from assets/inbetween-raw).

- ib-014 (y129.375 p+75): GATE FAIL sharpness lap=201.0<400 (was 313.8).
  Cowl mode (89,29,88), speckle 0.0138, bbox x51-699 y78-1076.
  ahash16 dist to anchors 4/8. NOT saved; old file untouched.
- ib-015 (y140.625 p+75): GATE FAIL sharpness lap=214.1<400 (was 367.5).
  Cowl mode (88,25,90), speckle 0.0159, bbox x57-683 y89-1078.
  ahash16 dist 15/11. NOT saved; old file untouched.
- ib-016 (y151.875 p+75): GATE PASS lap=696.5, cowl mode (90,24,90)
  delta [0,6,0], speckle 0.0228, bbox x63-685 y103-1070 (margins >=63).
  ahash16 dist 15/14. SAVED to assets/inbetween-raw/ib-016.png,
  re-gated PASS at final path.
- ib-017 (y163.125 p+75): GATE PASS lap=719.1, cowl mode (90,28,90),
  speckle 0.0184, ahash16 dist 10/21 — BUT left margin 36px < 40px spec
  (bbox x36-703 y127-1058). NOT saved (spec violation, no shift/crop
  allowed under raw-alpha law); staging file kept here for verdict.
  Old assets file untouched.

Gate PASS != owner approval.
— Muse Cape (raw-alpha regen ib14-17 lane)
