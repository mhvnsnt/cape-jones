# AfroBeatz rig v4 (owner Dec 20 2026 00:01 CST)

Owner: v3 close; place eyes/mouth computed, cleanly covering native
brows/eyes/mouth underneath; Grease Pencil overlay zoom in/out full per
character; arm/wrist clean alphas. Concept APPROVED, owner voices him.
Rig v4 NOT APPROVED pending verdict. v3 SUPERSEDED as build base.

Measured v3 defects: native eye whites peeked below eye swaps (swap centre
686 vs native eye line 696, width 76 vs native span 80), native mouth
corners peeked beside mouth swaps, sleeve-cuff speckle fringe, forearm
wedge point at wrist, swap hands detached (centre-anchored), body_core
straight white-edged sides.

Fixes:
- Clean face base pieces/head_clean.png: diffusion inpaint of native
  feature pixels only inside computed eye/mouth ellipses; nose ROI
  excluded, side white hair never inpainted. Swaps over clean base.
- Computed placement (landmarks.json face_computed): eyes anchor
  (146,685) width 86, mouth anchor (146,746) widths shout 48/o 38/
  grin 50/rest 48. Swap skin tone-matched native cheek, alpha feathered.
- GP overlays skeleton+full+combined full body and gp-face-zoom.png 4x
  face bboxes/landmarks/anchors. Per-character method documented here.
- Arm/wrist alphas: component removal, edge decontamination, 1px erode,
  body side white strips removed, forearm wrist underlap, swap hands
  proximal-anchored width 62. Light edge speckle sleeve/fore = 0.
- Gate PASS proof/gate-v4.json: border alpha 0, white fringe 0, nose
  ROI diff 0, native eye-white covered 0.948, mouth bright 1.0, arm
  gap 0/3072, chain gold on 3951/off 77 continuity.
- Proof renders/afrobeatz-rig-v4-proof.mp4, proof/poses-v4.jpg,
  proof/zoom-face-combos-v4.jpg, proof/zoom-wrists-v4.jpg.
