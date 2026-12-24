# p+15 front intermediate pitch row (Dec 23)

New lane proof/drawn-p15-front/. Intermediate pitch row, no anchors in row:
y0 / y11.25 / y22.5 at p+15 drawn ONE AT A TIME serially, identity-locked to
same-yaw neighbors above/below (p+30 / p0). y0 neighbors are anchors
(assets/cells354-spherical/cells/cell-y0_0_p+30|p+0); y11.25/y22.5 neighbors
are drawn assets/cells354-drawn/p30-front-right + p0-front-right cells.
Cells: assets/cells354-drawn/p15-front/cell-y*_p+15.png, 800x1200 + sidecars.
Magenta generation, flood key incl. enclosed pockets (0 px), cowl corrected
to (90,30,90) mode exact all three, all-white eyes no pupils, semi-transparent
purple 0, unsharp RGB 60x3. Scripts adapted from proof/drawn-p45-front/
(process_p15_front.py, build_proofs.py). NO warp/composite/sheet/git.
No overloads; nothing missing (3/3), pending owner verdict.
One malformed generation call (bad image path, no image produced) was
corrected and retried serially; no overload.

## Scale lock (interp of same-yaw p+30/p0 bbox height/top)
- y0: neighbors h1120/top48 + h1120/top48 -> target h1120/top48.
  Raw h1125.6 (+0.50%) -> uniform registration 0.9950, final bbox
  (150,47,648,1167) h1121 w499 (interp w530).
- y11.25: h1112/top53 + h1100/top56 -> h1106/top55. Raw h1090 (-1.45%)
  -> 1.0147, final (148,55,650,1160) h1106 w503 (interp w522).
- y22.5: h1115/top52 + h1108/top54 -> h1112/top53, cx386.5.
  Raw h1126.9 (+1.34%) -> 0.9868, final (168,52,606,1163) h1112 w439
  (interp w470).
Registration = uniform scale only in the single raw resample, placed at
interp top/center-x (p45-front precedent; y11.25 slight upscale <1.02 cap).

## Rejected (raw/rejected/, not used)
- y0 601fb956: p0-like, flat feet/long cape, h1112.
- y0 6f9e7307: p30-like, ahash16 vs p+30 neighbor was 1.
- y11.25 cb54d836: yaw overshoot, w591. y11.25 4dc3962e: yaw overshoot ~22.5.
- y22.5 256f4f86: p0-like/yaw-strong. y22.5 0e251663: p30-like, ahash vs p+30 was 7.
Kept y0 raw background mode was darker magenta (140,0,122); same flood-key
mask keyed it, pockets 0, gate clean-alpha PASS.

## Strip + ahash16 vs neighbors (viewed)
proof/drawn-p15-front/strip-p15-front-pitch.png (columns y0/y11.25/y22.5,
rows p+30 -> p+15 NEW -> p0) + individual proofs.
ahash16: y0 p30-vs-p15 37, p15-vs-p0 35 (p30-vs-p0 32);
y11.25 19/28 (33); y22.5 34/11 (33).
Yaw pairs: y0-y11.25 19, y0-y22.5 33, y11.25-y22.5 30. 0 identical.

## Flags (owner verdict)
- y0 reads halfway: head size, shallow shoulder slope, diagonal feet,
  cape tips below knees between neighbors.
- y11.25 pitch reads closer to p+30 than halfway (big dome, sloping
  shoulders, down-pointed feet); kept because both retries yaw-overshot
  and this one holds true 11.25 yaw. ahash 19/28.
- y22.5 reads closer to p0 in silhouette (ahash 34/11, w439 vs interp 470,
  long neck, head turn strong ~22.5-30) with p+15 cues in shoulder slope
  and diagonal feet. Owner verdict on pitch/yaw read.

GATE PASS cells + strip + proofs (gate.py exit 0; cowl mode (90,30,90)
delta [0,0,0] all three, semi-transparent purple 0).

— Muse Cape
