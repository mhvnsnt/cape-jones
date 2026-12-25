# Raw-alpha regen distinct4 ib-316 ONLY (both-anchor landmark)

Not saved: **ib-316**. Existing `assets/inbetween-raw/ib-316.png` unchanged (sha fc8cdeda…, margins 117/74/101/32, ahash16 da8/db1). Anchors A y270 p-60 margins 92/48/92/32, B y281.25 p-60 margins 101/74/100/32; midway head top ~61, cape width ~607, tan face visible.

- Att1 (refs A,B): GATE FAIL sharpness lap161.5, cowl (85,34,83) delta [5,4,7], speckle 0.0, margins 93/48/92/32, ahash da4/db7 — head/cape = A exact. Reject.
- Att2 (refs A,B, ink-heavy reword): GATE PASS lap899.8, cowl (85,34,81) delta [5,4,9], speckle 0.0017, margins 101/74/101/32, ahash da6/db3 — but margins = B exact, head 74 not midway. Reject.
- Att3 (refs B,A, percentage landmarks): GATE FAIL palette cowl (86,43,83) delta [4,13,7] (green 1 over tol), lap702.3, speckle 0.0028, margins 96/56/97/33, ahash da4/db7 — geometry midway (width 607, head 56, tan visible), cowl green too high. Reject.
- Att4 (refs B,A, color-first reword): GATE FAIL palette cowl (70,35,67) delta [20,5,23], lap827.5, speckle 0.0, margins 89/44/89/29, ahash da5/db6 — cowl too dark, head 44 above A, cape pointed overshoot. Reject.

Method: BOTH anchor refs, explicit landmark midway (head top 61, cape edges x~96/704 halfway), dense hard ink, muted plum cowl RGB(90,30,90) green=30, magenta refs cowl-flattened/cape pure black refs-only, single-panel 800x1200 identity tan white+purple V black cape white eyes no pupils centered, ONE magenta key (R>140,G<90,B>100→alpha0), no palette/smooth/resample/warp/flood/crossfade/hand-fill, gate staged gate.py+sidecar, prompts varied (no exact retry). Save rule (gate PASS + ahash16 dist>2 both + visually midway tan visible) never met together in 4/4. Rejects/gen/refs/staging/strips/qc.json in this folder.

— Muse Cape (raw-alpha regen lane)
