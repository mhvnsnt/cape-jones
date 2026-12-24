# p+0 front-left → front drawn fills (y326.25 / y337.5 / y348.75)

Gap y315 front-left 3/4 → y0 front, eye-level. Generated ONE AT A TIME
(1280x1920, magenta), identity-locked to anchors cell-y315_0_p+0 +
cell-y0_0_p+0 each call. Large arm image-RIGHT consistent with y315
anchor, shrinking toward equal at y0; no side flip. Purple cowl, tan
jaw, solid white eyes no pupils, white suit + emblem, black cape, full
body fills height. Magenta flood key incl. enclosed pockets (signature
mean r>120 g<12; y326.25 pocket 912px), palette correction to cowl
(90,30,90), alpha restore, scale lock, unsharp RGB 60x3. Process adapted
from proof/drawn-p30-front (process_p0_front.py, build_proofs.py), plus
transparent-RGB zeroed before scale/unsharp so magenta/green fringe
cannot bleed into opaque edges. NO warp/composite/transform. No sheet,
no git.

## Takes
- y326.25: c7c9720a kept (front-left 3/4 toward front, far-eye sliver,
  emblem left of center, large arm image-right).
- y337.5: 39b21511 REJECTED (ahash16 dist 1 from y315 anchor,
  near-duplicate/too turned, narrower than y326.25); retake e7b82a03
  kept (halfway, both eyes wide, emblem slightly left of center).
- y348.75: b62b4ecc kept (nearly front, both eyes wide solid white,
  emblem almost dead center, arms almost equal).

## Scale lock (alpha bbox height, lock 1090-1120; anchors h1120 top48)
- y326.25: h1120 top49 — in lock, no registration
- y337.5: h1156 → registered uniform scale 0.9559 to h1105 top52
- y348.75: h1103 top53 — in lock, no registration

## Strip check / honest flags
- Side progression monotonic correct: large arm image-RIGHT at
  y315 → 326.25 → 337.5 → 348.75, shrinking toward equal at y0.
  No flip, no drift, eyes solid white throughout.
- FLAG angle quantization: body steps uneven. y326.25 reads wide
  (dist 20 from y315) and y337.5 is only dist 9 from y326.25
  (dist 13 from y315), so 326.25/337.5 body turn is close; head/eyes
  progress (far-eye sliver → both wide → nearly symmetric). Owner
  verdict owed before counting all three clean uniques.

## Neighbor ahash16 distances
315→326.25: 20 · 326.25→337.5: 9 · 337.5→348.75: 19 · 348.75→0: 27
(see audit-p0-front.json)

## Gate
gate.py PASS (exit 0) on all 3 cells + proofs + strip: palette cowl
mode (90,30,90) delta 0, semi-transparent purple 0/255/0, sharpness
3691.9 / 4538.8 / 3414.8, halo 0/143px/0.

Cells: assets/cells354-drawn/p0-front/ · Strip/proofs/audit/doc:
proof/drawn-p0-front/

— Muse Cape
