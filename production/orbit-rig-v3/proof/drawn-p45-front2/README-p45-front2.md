# p+45 front2 intermediate pitch row (Dec 23)

New lane proof/drawn-p45-front2/. y337.5 / y348.75 at p+45 drawn
ONE AT A TIME serially, identity-locked to same-yaw neighbors
assets/cells354-drawn/p60-front + p30-front. Cells:
assets/cells354-drawn/p45-front2/cell-y*_p+45.png, 800x1200 + sidecars.
Magenta generation, flood key incl. enclosed pockets (0 px), cowl corrected
to (90,30,90) mode exact both, all-white eyes no pupils, semi-transparent
purple 0, unsharp RGB 60x3. Scripts adapted from proof/drawn-p45-front/
(process_p45_front2.py, build_proofs.py). NO warp/composite/sheet/git.
2/2 landed, pending owner verdict.

## Scale lock (interp of same-yaw p+60/p+30 bbox height/top/center-x)
- y337.5: neighbors h1079/top61/cx399 + h1099/top56/cx403 -> target
  h1089/top59/cx401. Raw h1079.4 (-0.88%) -> registration 1.0089, final
  bbox (151,59,650,1148) h1090 w500.
- y348.75: h1091/top55/cx415 + h1114/top50/cx399 -> h1103/top53/cx407.
  Raw h1097.5 (-0.50%) -> 1.0050, final (126,53,687,1155) h1103 w562.
Registration = uniform scale in the single raw resample (1280x1920 raw,
still a downscale from raw), placed at interp top/center-x.

## Rejected (raw/rejected/, not used)
- y348.75 redraw 6153b41c: same yaw overshoot as kept cell.

## Strip + ahash16 vs neighbors (viewed)
proof/drawn-p45-front2/strip-p45-front2-pitch.png (columns y337.5/y348.75,
rows p+60 -> p+45 NEW -> p+30) + individual proofs. Pitch reads halfway
in cowl dome, face wedge and leg foreshortening in both columns.
ahash16: y337.5 p60-vs-p45 47, p45-vs-p30 30 (p60-vs-p30 61);
y348.75 34/26 (48). Yaw pair y337.5-y348.75 20. 0 identical.

## Flags (owner verdict)
- Neighbor yaw inconsistency inherited: y348.75 p+60 neighbor reads
  ~337.5 turn while its p+30 reads near-front; new y348.75 follows the
  p+60 turn, so the y337.5->y348.75 yaw step is small.
- Widths 500/562 vs interp 559/613: narrower than interp.

GATE PASS cells + strip + proofs (gate.py exit 0; cell lap 5271.9/4932.8,
strip lap 6796.1, cowl delta [0,0,0]).

— Muse Cape
