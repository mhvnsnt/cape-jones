# Raw-alpha regen ROUND 6 ib-291 ONLY (4 attempts, cap reached, att4 SAVED)

Single A-anchor ref only (y348.75 p-45), magenta cowl-flattened refs only, cape pure black, dense ink. SINGLE-PANEL 800x1200 identity tan/white+purple V/black cape/white eyes no pupils centered margin>0. Cowl prompted muted plum RGB(90,30,90) green=30 red=blue, slightly lighter than round5 att2 (82,26,77), NO bright/violet. ONE magenta key (R>140,G<90,B>100 -> alpha0). NO palette/smooth/resample/warp/flood/crossfade/hand-fill. Gate staged gate.py+sidecar. Save ONLY GATE PASS + ahash dist>2 both + visually midway registration.
Target: head y~190 height~973 width~700 (A head143 h1014 w659; B head236 h932 w736). Prior round5 att2 visual midway head219 h923 w769 cowl (82,26,77) blue delta13 fail by1; att1 head143=A.

| att | gate | speckle | cowl (delta) | head-y / height / width | margins L/T/R/B | ahash A/B | saved | verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | PASS lap3245.9 | 0.0130 | (90,29,84) [0,1,6] | 143 / 1012 / 598 | 101/143/101/45 | 22/38 | no | head=A exactly, w598 too narrow |
| 2 | PASS lap2843.2 | 0.0000 | (94,31,86) [4,1,4] | 288 / 840 / 724 | 40/288/36/72 | 43/25 | no | B-overshoot past B236, shrunk |
| 3 | FAIL cowl blue delta13, lap3150.0 | 0.0314 | (90,27,77) [0,3,13] | 144 / 1012 / 693 | 54/144/53/44 | 25/39 | no | GATE FAIL by1 + head=A (w693 on target) |
| 4 | PASS lap3057.3 | 0.0218 | (96,27,87) [6,3,3] | 167 / 965 / 745 | 29/167/26/68 | 35/25 | YES | visually midway: small distant head, intermediate soles/cape/foreshortening, h965~973 |

Saved: att4 -> assets/inbetween-raw/ib-291.png (sha256 2dc3828f..., re-gated PASS on saved path; prior file 8ebcbe03... gate-FAIL cowl delta16 + speckle 0.0646). Honest flags on saved: head167 vs target190 (23px high, still between A143/B236), width745 vs ~700 cap (cape tips; margins 29/26). Rejects att1-3 (png+sidecars) in rejects/, strips strip-291-attN.jpg (A/att/B), qc.json, refs/gen/staging/process.py here. No overload, no exact retries.

— Muse Cape (raw-alpha regen lane)
