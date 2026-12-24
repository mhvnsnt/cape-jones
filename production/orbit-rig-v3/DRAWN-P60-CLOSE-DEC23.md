# p+60 row close + scale redraws (Dec 23)

Owner go Dec 23 evening. Clean 100 -> 103 -> 106/360, p+60 high-angle row
complete all 32 yaw. Pending owner verdict on the six new + two redraws.

## Scale redraws (likeness + scale lock)
- y202.5 p+60: was h1026 (-8% vs neighbors ~1105). Redrawn one cell,
  identity-locked y180/y225 anchors + approved front, palette cowl
  (90,30,90), registered h1105 top52. Old archived
  assets/superseded-do-not-use/scale-drift-y202_5-p60/.
  Neighbor ahash16 strip: 32/58/28/20, 0 identical.
- y337.5 p+60: was h983 (~-9% vs neighbors ~1079), flagged in prior doc,
  caught in QC. First redraw read too three-quarter (rejected, raw kept);
  second redraw identity-locked y326.25/y348.75 + front, registered
  h1079 top61, cowl (90,30,90). Old archived
  assets/superseded-do-not-use/scale-drift-y337_5-p60/.
  Neighbor ahash16 strip: 29/26/15/53, 0 identical.
- Process: proof/process_redraws_dec23.py, audit proof/redraw-scale-dec23.json.
  Magenta flood key, measured palette correction, uniform scale
  registration only, NO warp/composite/transform of anchors.

## Sheets rebuilt
clean-97/100 sheets were rendered before approved cell-89 redraw replaced
the file, so they showed the disapproved 89. Rebuilt 97/100/103/106 from
manifests (approved 89 hash 1ac59f38, redraws included). GATE PASS all.

## Next six QC (y270->315->360 p+60)
Cells pre-existed local unapproved; QC'd visually + metrics:
likeness PASS, palette (90,30,90), neighbor distances front-left
7/27/24/33 (y281.25 close to y270 anchor, near-profile step, flagged),
front 29/26/15/53. y337.5 scale FAIL -> redrawn above. Strips:
proof/drawn-p60-front-left/strip-p60-left-to-front-left.png
proof/drawn-p60-front/strip-p60-front-left-to-front.png
Sheets: proof/clean-103-sheet.png, proof/clean-106-sheet.png
GATE PASS cells/strips/sheets.

Auto-continue sixes authorized with likeness+scale lock, 3QC strip+sheet
each three, stop on FAIL. Next row p+30.

— Muse Cape
