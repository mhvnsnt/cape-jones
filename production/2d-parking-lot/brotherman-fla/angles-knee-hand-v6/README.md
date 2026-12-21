# BROTHERMAN side rig v6 KNEE + RIGHT HAND (owner Dec 20 2026 18:46 CST)

NOT APPROVED pending owner verdict. Approved v16 front unchanged/default.
Angles-tank-tape-v5 superseded: knees/shins not cleanly attached (thigh
ended above a disconnected tie-dye shin fragment, gap at knee/boot), and
near hand was a left/palm fist (two left hands).

## Fix
- Fresh generated FLA sheet (sheets/): complete side leg tie-dye pants
  hip-thigh-knee-shin-cuff + teal boot. Knee junction measured narrowest
  rows, thigh/shin split with overlap band so knee stays connected in
  every pose; shin cuff overlaps boot top. Both legs: far leg shaded
  clones of the same connected pieces, paired angles.
- Fresh generated RIGHT hand back-of-fist (sheets/): back/knuckle ridge
  on top, thumb tucked UNDERNEATH fingers. Near (right) hand only. Far
  hand remains distinct LEFT hand piece, not a clone. No two left hands.
- Similarity-fit sensed landmarks to measured skeleton (v5 method kept):
  tank strap/armhole, white wrist tape flush, elbow forward gated,
  head seated. No procedural pieces, no square crop/window.

## Gate
proof/gate-side-v6.json PASS: border alpha 0 all 7 poses, junction disc
coverage 1.0 knee/shin/boot both legs + wrist both hands, overlap gated
(shin-thigh 7639-8418px, boot-shin ~3247px), joint limits asserted.
Zoom eye-check rest/clothesline/big_boot/punch knees, rest/punch/flex
wrist back-of-fist thumb under, boot top connected.

Proof: renders/brotherman-side-v6-knee-hand-proof.mp4,
proof/side-v6-poses.jpg, proof/zoom-joints-v6.jpg,
grease-pencil/side-v6-overlays.jpg. Builder build_v6.py + extract_v6.py,
pieces pieces/side/, source pieces pieces-v6/side/.
