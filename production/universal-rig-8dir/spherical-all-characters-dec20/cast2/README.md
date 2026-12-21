# AfroBeatz + Jerome + Pantera-2D full spherical rig wave — NOT APPROVED pending owner verdict
Owner Dec20 20:40 + addendum: 8 yaw x 5 pitch (+60/+30/0/-30/-60) = 40 cells/character,
pitch rows at EVERY yaw incl three-quarter and side, real turned figures (not front/back only).
Standard: ~/workspace/cape-spherical-rig-dec20/README.md. Existing cast 8dir level rows copied
read-only, parallel lane dirs unmodified. No GitHub landing. Pantera 3D stays show default;
this Pantera-2D is fun alternate. Jerome front v3 NOT APPROVED carried. AfroBeatz v7 front
APPROVED / face v5 exact at level front; chain+katana ON every cell (gate gold_px), chain-off
variants in libraries/ (generated front + existing level front).

## Per character (afrobeatz/ jerome/ pantera-2d/)
- cells/ 40 PNG 1000x1500 clean shaped alpha, similarity height1400/baseline1460, border0
- pieces/ 120 FLA band pieces (head/torso/legs per cell, same canvas, exact reassembly)
- gp/ 40 GP-color overlays (cyan outline, magenta inner, red bones, yellow joints, lime face)
- libraries/ expression heads, hands (open/fist-claw + shared thumbs-up/grab/side-thumb-top/
  relaxed-hang), attire swaps (Pantera black-gold + red-black, Jerome black jacket,
  AfroBeatz chain-off) — scroll swaps same pivot/scale/z in master-dial-registry.json
- proof/ 40-cell chart, GP chart, spherical sweep video (40 frames), gate.json explicit counts
- master-dial-registry.json: all 120 cells pivots/scale/z-order/pieces/GP + libraries

## Honest defects (eye-checked, NOT APPROVED)
1. Pantera +30 row: generated figures truncated at thighs (boots missing) all 8 yaw.
2. Wrong-yaw cells: Jerome pitch-60 back shows front chest/cross; Pantera pitch-30
   3q-back-left and pitch-60 back show front abs. Regenerate those cells identity-locked.
3. Pantera expression library: surprised + closed heads wrong identity — excluded to
   libraries/rejected/, only 4/6 expressions usable. Jerome smirk head has duplicate
   sunglasses (one on eyes, one pushed up).
4. Pitch cells generated at 400x360/cell then similarity-upscaled: softer than level row;
   extreme pitch proportions chibi-foreshortened. Pitch pivots are level-pivot transforms,
   not DWPose-measured (no cv2 on VM). FLA pieces are band cuts of generated figures, not
   separately authored limb symbols; arm/hand symbol separation + walk/action pose sets owed.
5. Shared hands are one generated set copied per character; per-character skin/glove
   identity check owed. Attire/chain-off swaps front-only; per-yaw/pitch attire owed.
6. Green-screen fringe possible at alpha edges (gate max_green_residue_px per character).

Ranked next: 1) owner verdict charts/videos; 2) regenerate defect cells (Pantera +30 row,
wrong-yaw backs, 2 Pantera expressions); 3) DWPose pitch pivots + limb-symbol FLA cut;
4) attire/chain-off at all yaw/pitch; 5) walk/action pose libraries.
