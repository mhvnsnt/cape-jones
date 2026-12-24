# Drawn p-45 front2 y337.5 / y348.75 (Dec 23)

Generated ONE AT A TIME serially (3 calls, 2 kept + 1 rejected), newly
drawn, identity-locked to same-yaw p-30/p-60 anchors passed each call
(drawn pm30-front + pm60-front cells), pitch-exemplared by pm45-front
y0 cell. NO warp/composite/transform/sheet/git. Magenta flood key incl.
enclosed pockets (0 px both), clean alpha, cowl corrected to (90,30,90)
mode exact both, all-white eyes no pupils, semi-transparent purple 0,
unsharp RGB 60x3. Raw 1280x1920, uniform scale registration single
resample to interp height/bottom/center-x, width-capped 780 (not hit).

## Scale lock (interp of same-yaw p-30/p-60 bbox)
- y337.5: target h1081/top82/cx399.3 (interp w702.5; p-30 1105/52 w669
  + p-60 1056/112 w736); raw drift -1.71%, scale 1.0174, final bbox
  (23,82,775,1162) h1081 w753.
- y348.75: target h1014/top144/cx399.3 (interp w677.5; p-30 1105/52
  w624 + p-60 923/235 w731); raw drift +7.13%, scale 0.9335, final
  (70,143,728,1156) h1014 w659.
FLAG y337.5 width +50.5 over interp (cape spread); y348.75 width -18.5
under interp and raw drift +7.13% (registration shrink, single
resample, sharpness still lap 5044.4). Heights locked exact.
Owner verdict.

## Kept / rejected
Kept y337.5 e1e805b6, y348.75 73e9f983.
Rejected y337.5 b3d3c5b1 (p-60-lean, huge foreground soles/head small;
raw/rejected/, not used).

## Strip check / flags
Strip viewed (cols y337.5/y348.75, rows p-30 / p-45 NEW / p-60):
middle row reads halfway in sole size, head size and cape spread at
both yaws; yaw progression clear turn -> slight turn, near side
viewer-left at both yaws matching both anchors, no flip.
ahash16 pitch: y337.5 p-30-vs-new 25, new-vs-p-60 27 (anchors 44);
y348.75 31/37 (52). Yaw pair 27. 0 identical.

Cells: assets/cells354-drawn/pm45-front2/ (800x1200 RGBA + sidecars)
Strip/proofs/audit/scripts: proof/drawn-pm45-front2/
GATE PASS both cells + strip + 2 proofs (gate.py exit 0; cowl delta
[0,0,0] both, sharpness lap 5795.5/5044.4, halo 0).
No overloads; 2/2 landed, nothing missing, pending owner verdict.

— Muse Cape
