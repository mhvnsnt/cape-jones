# Raw-alpha in-between regen — ib-014, ib-015, ib-020, ib-047 ONLY

Method: single-panel 800x1200 generations, one at a time, both anchors as refs on solid magenta (cowl flattened to RGB(90,30,90) in refs only; ib-047 B anchor cowl was off-target (98,34,119), A on-target — refs flattened, prompt used A cowl color). Inset-padded refs (720x1080 centered) used from ib-014 a3 onward to break anchor tracing. Prompt: midway yaw/pitch, flat cowl RGB(90,30,90) no speckle, tan skin, white suit + purple V, black cape, white eyes no pupils where visible, extra sharp crisp dense ink line detail, centered, no edge touch. Output: ONE magenta key only (R>140,G<90,B>100 -> alpha 0 else 255). RAW ALPHA LAW: no palette correction, smoothing, resample/resize/warp, flood-key repair, crossfade, or hand fill on outputs. Gate: `python3 gate.py` with existing asset `.gate.json` sidecar copied next to staged `ib-XXX.png`. ahash16: composite over (40,40,50), L, resize 16x16, bit>mean; required dist >2 from both anchors.

## Results — all 4 SAVED to assets/inbetween-raw/, final GATE PASS

| ib | attempts | saved attempt | lap (floor 400) | cowl mode | speckle | margins L/R/T/B | ahash dist A/B | visual |
|---|---|---|---|---|---|---|---|---|
| ib-014 (y129.375 p+75) | 4 | a4 | 441.3 PASS | (89,29,90) | 0.0000 | 130/132/131/164 | 19/20 | midway/distinct |
| ib-015 (y140.625 p+75) | 1 | a1 | 444.2 PASS | (89,29,90) | 0.0000 | 91/145/132/132 | 24/25 | midway/distinct |
| ib-020 (y196.875 p+75) | 1 | a1 | 448.2 PASS | (91,29,91) | 0.0004 | 138/52/133/166 | 35/20 | true midway, not B copy |
| ib-047 (y129.375 p+60) | 2 | a2 | 582.4 PASS | (90,27,92) | 0.0000 | 134/176/106/86 | 35/25 | midway width/scale |

## Rejects (kept in staging/)
- ib-014 a1: lap 392.9 FAIL, ahash 0/1 (near-copy; anchors themselves ahash dist 1), margins 100/102/79/115.
- ib-014 a2: lap 468.9 GATE PASS but ahash 0/1 near-copy — rejected.
- ib-014 a3: lap 387.5 FAIL, ahash 18/19, margins 130/131/130/161.
- ib-047 a1: lap 466.4 GATE PASS, ahash 18/54, margins 162/258/140/120 — rejected visually: too small/slim, A-like, off-center.

No rate-limit/overload encountered. 8 generations total.

— Muse Cape (raw-alpha regen lane)
