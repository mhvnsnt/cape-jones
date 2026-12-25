# Drawn p+30 right profile → back-right in-betweens (Dec 23)

Gap y90 p+30 (right side profile, slightly high angle) to y135 p+30
(back-right 3/4, slightly high angle). Generated ONE AT A TIME
(3 separate sequential generations, batch of 3), newly drawn,
identity-locked to both anchors passed each call.
NO warp / composite / transform of anchors.
Magenta flood key, clean alpha, palette-locked PALETTE-LOCK-DEC22
(cowl target (90,30,90) as prior batches), all-white eye, no pupils.
Raw generations were 1280x1920, resized once (LANCZOS, one resample declared
in gate sidecars) to 800x1200 before key. Enclosed magenta pockets
not border-connected also keyed (y101.25: 557 px, y112.5: 389 px,
y123.75: 24 px). Documented deviation from the p60 process: a dark-magenta
pocket in y101.25 (549 px, mean_r 136.9) fell under the p60 >140 pocket
threshold and showed in the strip, so large enclosed pockets >50 px with
mean_r >120 are also keyed (proof/drawn-p30-back-right/process_p30_back_right.py).

Honest generation note: call 1 prompted y101.25 and read y101.25;
call 2 prompted y112.5, overshot to near back-right, and was assigned
y123.75 by read angle; call 3 prompted halfway y112.5 with
cape-not-covering-back cues and read profile-leaning y112.5. This kept the
batch-of-3 limit. FLAG — angle quantization: y101.25/y112.5 stay close to
the profile anchor and y123.75 sits close to the y135 anchor, so the
y112.5 → y123.75 step is by far the largest (neighbor distances below).
Owner verdict on angle reads / whether y112.5 needs a redraw.

- y101.25 p+30 — just past side profile toward back-right, narrow profile
  face with all-white eye, cape wider on the left, slightly high angle
- y112.5 p+30 — halfway side-to-back-right but profile-leaning, profile
  face still readable, cape wider not yet covering back, slightly high angle
- y123.75 p+30 — nearly back-right 3/4, tiny cheek/eye sliver at cowl edge,
  cape covering back, near arm prominent, slightly high angle

Presentation this lane per parent direction: separate strip between
anchors + individual proofs. NO clean sheet / manifest update.

Cells: assets/cells354-drawn/p30-back-right/ (800x1200 RGBA)
Strip: proof/drawn-p30-back-right/strip-p30-right-to-back-right.png
Individual proofs: proof/drawn-p30-back-right/proof-cell-y*_p+30.png
Audit: proof/drawn-p30-back-right/audit-p30-back-right.json
Neighbor ahash16 distances: 7 / 9 / 66 / 8 — 0 identical.
Palette: generated cowl modes (104,25,120)/(105,28,120)/(103,29,120),
measured correction to (90,30,90), after modes (90,30,90) all three,
cowl-alpha-interior 0 semi-transparent px
(proof/drawn-p30-back-right/process_p30_back_right.py).
Mild unsharp finishing RGB-only percent 60 x3 documented, same as prior batches.
GATE PASS all three cells + strip + individual proofs
(gate.py, exit 0; cell sharpness lap 1148.1/1146.9/643.8, floor 400).

— Muse Cape
