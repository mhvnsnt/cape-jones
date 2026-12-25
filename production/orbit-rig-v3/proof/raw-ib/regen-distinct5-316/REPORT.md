# Raw-alpha regen distinct5 ib-316 ONLY (A-only anchor ref tactic)

Not saved: **ib-316**. Existing `assets/inbetween-raw/ib-316.png` unchanged (sha fc8cdeda…, margins 117/74/101/32, ahash16 da8/db1). Anchors A y270 p-60 margins 92/48/92/32, B y281.25 p-60 margins 101/74/100/32; midway head top ~61, cape narrows slightly, tan face visible.

- Att1 (A-only, rotate-forward half-step): GATE FAIL sharpness lap219.9, cowl (88,34,84) delta [2,4,6], speckle 0.0036, margins 178/48/92/32, ahash da2/db9 — head 48 = A exact, cape far too narrow. Reject.
- Att2 (A-only, ink-heavy reword): GATE FAIL palette cowl (96,58,96) delta [6,28,6] + speckle 0.0754, lap928.9, margins 94/48/93/34, ahash da2/db9 — head = A, cowl green/speckle. Reject.
- Att3 (A-only, color-flat + foreshorten): GATE FAIL sharpness lap234.6, cowl (85,31,84) delta [5,1,6], speckle 0.0022, margins 159/49/112/32, ahash da12/db13 — distinct but figure shrunk/narrow, head 49 not midway. Reject.
- Att4 (A-only, dense ink + flat cowl + full-width): GATE FAIL palette cowl (121,55,116) delta [31,25,26], lap695.9, speckle 0.0063, margins 94/48/93/33, ahash da1/db8 — near-copy of A, head = A. Reject.

Method: A-ONLY anchor ref (`refs/ib-316-a-magenta.png`, magenta ref cowl flattened RGB(90,30,90) / cape pure black refs-only; B never passed), prompt rotate forward half-step 5.625° toward y281.25, head top lowers 48→~61, cape narrows slightly, tan face still visible, dense hard ink, muted plum cowl RGB(90,30,90) green=30, single-panel 800x1200 identity tan white+purple V black cape white eyes no pupils centered, ONE magenta key (R>140,G<90,B>100→alpha0), no palette/smooth/resample/warp/flood/crossfade/hand-fill, gate staged gate.py+sidecar, prompts varied. Save rule (gate PASS + ahash16 dist>2 both + visually midway) never met together in 4/4; head top never lowered (48–49 all attempts). Rejects/gen/refs/staging/strips/qc.json in this folder.

— Muse Cape (raw-alpha regen lane)
