# AfroBeatz rig v3 (owner Dec 19 2026 22:44 CST)

Owner: v2 amateur hand-tooled, alphas not clean, white spaces behind arms,
stiff like no bones/joints. Expressions covering nose; nose must stay
visible on all swaps. Concept APPROVED identity, owner voices him.
Rig v3 NOT APPROVED pending verdict. v2 SUPERSEDED as build base.

Root causes fixed:
- v2 mask filled holes -> white rectangles behind arms. v3 flood-fill
  matting from border, enclosed whites (afro/belt/teeth) preserved,
  1px erode + white-unblend decontamination. White fringe gate: 0 px
  on all dark pieces (proof/gate-v3.json).
- v2 forearm never rotated (shoulder only) -> stiff. v3 proper FK
  shoulder->elbow->wrist cumulative single-axis Euler, head/torso sway,
  beat bounce, elbow/wrist lag, chain pendulum, tails sway.
- Expression swaps were full skin masks covering nose. v3 feature-only
  masks (eyes = brow/eye blobs with nose-bridge column excluded,
  mouth = lips ellipse, top cut below nose base), skin-tone matched to
  native cheek, per-mouth scale/anchor for tall shout/o pieces.
  Nose ROI (x135-158, y702-728) max diff across all 16 eye/mouth
  combos: 1/255. Nose visible in every pose (proof/zoom-face-v3.jpg).

- Dual GP overlays separate+combined (grease-pencil/), landmarks
  measured incl. native face (eye line 696, nose base 726, mouth 743).
- Canonical swaps eyes 76 / mouth 46 (shout 42, o 36) / hand 54 src px.
- Katana chain scene continuity: gold px on 3951 / off 77, exactly one
  state per scene.
- Arm gap sweep shoulder-elbow-wrist: 0/3072 background samples.
- Border alpha 0 all 24 pieces. Gate PASS proof/gate-v3.json.
- Poses idle/idle_nochain/rap_point/rap_open/grab_mic/laugh/shout/walk.
- Proof renders/afrobeatz-rig-v3-proof.mp4 fluid FK performance.
