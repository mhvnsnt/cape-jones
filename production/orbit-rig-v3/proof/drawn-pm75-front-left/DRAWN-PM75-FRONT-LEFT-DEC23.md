# Cape Jones drawn p-75 front-left fills — y281.25 / y292.5 / y303.75

Gap: y270 left profile p-75 to y315 front-left three-quarter p-75 (extreme
worm's-eye, camera far below looking up 75°). Anchors face viewer-left with
cape viewer-right at y270, opening to near-frontal at y315, huge foreground
boot soles, tiny head — fills follow the p-75 anchors.
Generated ONE AT A TIME, separate media.image_gen calls 1280x1920, identity-locked
passing both anchors cell-y270_0_p-75.png + cell-y315_0_p-75.png each call.
Purple cowl, tan jaw, all-white eyes no pupils, white suit, black cape,
solid magenta background. NO warp/composite/transform.
Process adapted from proof/drawn-pm60-front-left/ + pm75-back palette order:
magenta flood key (enclosed pocket px keyed 0 / 0 / 0, mean_g<12 guard),
ONE LANCZOS resample of keyed crop to anchor-interpolated height/top,
despill cap g+30 dilation-3, unsharp RGB 60 x3 BEFORE palette correction,
bounded cowl correction to (90,30,90), alpha restore, non-cowl purple spill
neutralized r=b=g (3287 / 3621 / 3308 px).
GATE-DRIVEN ORDER: first pass (pm60 order, palette at raw then resize/unsharp)
FAILed palette-lock-cowl — modes (108,47,108)/(110,47,109)/(104,45,113),
delta >12, tiny p-75 cowl outvoted by magenta fringe. Reordered as above;
final cowl modes (90,30,90) all three, delta 0.
Process: proof/drawn-pm75-front-left/process_pm75_front_left.py
Proofs/audit: proof/drawn-pm75-front-left/build_proofs.py

## Generation / likeness lock
4 calls, 1 reject.
- y281.25 raw daee016e: near left profile facing viewer-left, chest edge-on
  sliver, one all-white eye, far fist/knee peeking, cape viewer-right with
  tiny tip emerging viewer-left. Accepted. Flag: far boot sole reads small.
- y292.5 raw 042f6595: halfway, chest half-open foreshortened, both
  eyes/arms/knee pads, cape split both sides. Accepted.
- y303.75 first raw 2806e38e: REJECTED — silhouette too close to y292.5 and
  dark-magenta background (key risk vs cowl). Archived
  raw/rejected/reject-y303_75-too-close-to-y292_5-dark-magenta-2806e38e.webp.
- y303.75 regen raw c57641ae: nearly front-left 3/4, bright magenta, cape
  spread both sides, far arm fully clear of torso, both soles broad/frontal.
  Accepted. Flag: head still turned, one dominant eye.
- Strip viewed: identity/palette hold, no pupils, no magenta residue;
  progression reads profile -> near-profile -> halfway -> nearly 3/4 ->
  near-frontal anchor, cape opening from viewer-right to both sides.

## Scale lock (anchor-interpolated; anchors y270 h1009 top129 bottom1138, y315 h890 top235 bottom1125)
- y281.25: bbox [181,156,747,1134], height 978 (target 979), top 156.
- y292.5: bbox [31,182,768,1131], height 949 (target 950), top 182.
- y303.75: bbox [64,209,734,1128], height 919 (target 920), top 209.

## Audit (ahash16)
Neighbor distances y270->281.25->292.5->303.75->y315: 24, 43, 24, 31 — all
>= 5, no neighbor near-duplicate by ahash16. Dist-from-y270 24/41/37/60 NOT
monotonic (y303.75 cape spread pulls hash back) — flagged, owner verdict.

## Outputs
- assets/cells354-drawn/pm75-front-left/cell-y281_25_p-75.png (+ .gate.json) sha 721199d9c86a…
- assets/cells354-drawn/pm75-front-left/cell-y292_5_p-75.png (+ .gate.json) sha 13322f92c279…
- assets/cells354-drawn/pm75-front-left/cell-y303_75_p-75.png (+ .gate.json) sha 37114f8c7bb3…
- proof/drawn-pm75-front-left/strip-pm75-left-to-front-left.png (+ .gate.json)
- proof/drawn-pm75-front-left/proof-cell-y*_p-75.png individual proofs (+ sidecars)
- proof/drawn-pm75-front-left/audit-pm75-front-left.json
- proof/drawn-pm75-front-left/palette-correction.json
- proof/drawn-pm75-front-left/raw/ (3 accepted raw generations + rejected/)
No clean sheet, no git push per parent direction.

Gate: gate.py on 3 cells + strip + 3 proofs = GATE PASS (exit 0; cowl modes
(90,30,90) all three delta 0, cell sharpness 2779.0/3993.9/4373.3, strip
4507.8, semi-transparent purple 1/2/1, halo <=0.97%).
— Muse Cape
