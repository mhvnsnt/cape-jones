# Raw-alpha regen ib-282/283/284/287

Single-panel 800x1200 gens, both anchors as refs on solid magenta (inset-padded, cowl flattened to RGB(90,30,90) in refs only; all anchors already on-target). ONE magenta key only (R>140,G<90,B>100 -> alpha0). No palette correction/smoothing/resample/warp/flood-key/crossfade/hand-fill on outputs. Gate staged with asset .gate.json sidecar copied next to staged ib-XXX.png; final gate re-run on saved assets: GATE PASS all 4.

| ib | attempts | saved att | speckle | cowl mode | margins L/T/R/B | ahash16 dist A/B | gate |
|---|---|---|---|---|---|---|---|
| 282 | 1 | 1 | 0.0089 | (90,29,93) | 90/121/98/118 | 51/31 | PASS |
| 283 | 1 | 1 | 0.0023 | (99,28,97) | 104/111/106/104 | 23/39 | PASS |
| 284 | 3 | 3 | 0.0046 | (86,35,86) | 102/103/101/90 | 14/24 | PASS |
| 287 | 2 | 2 | 0.0088 | (87,36,87) | 95/158/101/88 | 16/38 | PASS |

Rejects in rejects/: ib-284 att1 palette (103,1,124) FAIL, att2 palette (108,51,118) FAIL; ib-287 att1 gate PASS but face turned away (visual reject). All saved visually midway/distinct vs anchors (final-contact-A-saved-B.jpg). Saved figure heights 954-1007px vs anchors ~1080-1120 (inset-ref shrink; within prior saved range), no edge touch.

Saved: assets/inbetween-raw/ib-282.png, ib-283.png, ib-284.png, ib-287.png (sidecars unchanged).

— Muse Cape (raw-alpha regen lane)
