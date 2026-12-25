# Raw-alpha regen distinct2 ib-316 ONLY

Not saved: **ib-316** (4/4 attempts). Existing `assets/inbetween-raw/ib-316.png` unchanged (sha fc8cdeda…, ahash16 da8/db1).

- Att1: GATE FAIL sharpness lap 233.5 (<400), cowl 87,33,83, margins L/T/R/B 149/46/104/32, ahash 14/15 — cape too narrow/pointed, soft ink. Reject.
- Att2: GATE FAIL palette cowl 82,48,76 delta [8,18,14], lap 1295.7, margins 95/48/92/34, ahash 3/10 — dense ink works, cowl desaturated. Reject.
- Att3: GATE FAIL sharpness lap 189.0, cowl 89,30,84, margins 100/49/103/50, ahash 5/12 — visually midway, soft/flat. Reject.
- Att4: GATE PASS lap 1265.5, cowl 94,36,88 delta [4,6,2], speckle 0.0190, margins 95/48/93/34, ahash **2/9** — da not >2, A-copy silhouette. Reject. (One att4 generation call was interrupted by a service restart, produced no file; reworded retry is staged att4.)

Pattern: dense-hatch prompts give lap >1200 but silhouette stays A (da 2–3, head top 48); clean-cel prompts give midway/distinct (da 5–14, db 12–15) but lap 189–234. No attempt satisfied gate PASS + dist>2 both + midway together.

Method: A-only single-panel 800x1200, magenta A ref cowl-flattened RGB(90,30,90)/cape pure black refs-only at full anchor scale, halfway landmarks + dense hard ink in varied prompts, ONE magenta key (R>140,G<90,B>100→alpha0), no palette/smooth/resample/warp/flood/crossfade/hand-fill. Rejects/gen/refs/staging/strips/qc.json in this folder.

— Muse Cape (raw-alpha regen lane)
