# Raw-alpha regen ROUND 5 ib-291/300 ONLY (2 attempts each, cap reached)

TACTIC single-anchor A only both attempts. Single-panel 800x1200, identity tan/white+purple V/black cape/white eyes no pupils, centered margin>0. Muted flat plum cowl RGB(90,30,90) green=30 prompted; magenta ref cowl flattened refs only; cape pure black. ONE magenta key (R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate staged gate.py+sidecar. Save ONLY GATE PASS + ahash dist>2 both + visually midway + scale/registration close.

Targets: 291 (y348.75 p-45 -> y0 p-60) head~190 feet~1163 height~973; 300 (y90 p-60 -> y101.25 p-60) sole ~30deg, width~620 (anchors 616/624), razor-sharp dense ink.

| ib | att | gate | speckle | cowl (delta) | head-y / height / width | margins L/T/R/B | ahash A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|---|
| 291 | 1 | PASS lap3184 | 0.0118 | (91,24,86) [1,6,4] | 143 / 1005 / 736 | 32/143/32/52 | 21/39 | no | yaw/soles/cape intermediate but head y143=A, torso A-scale, pitch not midway (47px above target head) |
| 300 | 1 | PASS lap440.5 | 0.0016 | (82,42,78) [8,12,12] | 50 / 1098 / 610 | 118/50/72/52 | 12/20 | YES | sole ~28deg true intermediate, cape midway, w610~620, registration close; lap/cowl marginal but PASS |
| 291 | 2 | FAIL cowl delta[8,4,13] tol12, lap3034 | 0.0000 | (82,26,77) [8,4,13] | 219 / 923 / 769 | 15/219/16/58 | 36/18 | no | best visual midway (small distant head, intermediate soles/cape) but GATE FAIL by 1 on cowl blue; w769 too wide |
| 300 | 2 | FAIL lap158<400 + cowl delta[12,7,16] | 0.0042 | (78,37,74) [12,7,16] | 46 / 1122 / 580 | 110/46/110/32 | 15/23 | no | sole ~30deg, registration good, but blurry GATE FAIL, w580 too narrow |

Saved: ib-300 att1 -> assets/inbetween-raw/ib-300.png (sha256 8efab4ea..., re-gated PASS on saved path). ib-291 unchanged (8ebcbe03...). Rejects (png+sidecars) in rejects/, strips strip-XXX-attN.jpg (A/att/B), qc.json, refs/gen/staging/process.py here.
Learning: 291 single-anchor oscillates head registration A(143) <-> B-leaning(219) around target 190; att2 geometry was right but cowl drifted dark (82,26,77). Next: same framing as att2, cowl brighter toward (90,30,90), width cap ~700. 300 saved; sharpness still marginal (lap440 vs floor400) — owner verdict may still want denser ink.

— Muse Cape (raw-alpha regen lane)
