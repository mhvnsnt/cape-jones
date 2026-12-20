# BROTHERMAN rig v6 — trapezius + hands anatomy + face life (Dec 19, 2026)
Owner 18:18-18:20 CST: trapezius (neck-shoulder muscle) gap on pivot;
hands wrong orientation/flipping/scale; mouth not moving, no blink;
palm/back/side pose-authored never random; joint limits gated.

## Research standard applied
- Harmony: hand drawing substitutions share same drawing pivot per angle;
  uneven pivot = popping on swap (docs.toonboom.com harmony-24 set-multiple-drawing-pivot).
- Moho: separate switch layer per arm, duplicated/referenced, Smart Bone
  sync; Vitruvian groups contain their own switch layers.
- Spine: attachments in slots follow bone transform; skins/placeholders
  swap attachments without tying animation to specific art.
- Anatomy: palm-to-viewer thumb medial (toward midline); R hand thumb
  screen-right edge, L hand thumb screen-left edge, accounting for the
  180deg forearm-continuation rotation in render.

## Fixes
- Trapezius stretch underlap both sides (like armpit): skin/shade fan
  neck base -> shoulder pivot -> deltoid, behind torso/arm/neck, ink top
  edge. Sweep arm 0-150 + shrug + head tilt: zero bg in wedge (gate PASS).
- Hands rebuilt registry: mirrors inverted from v5 (v5 thumbs outward),
  enclosed white hole in grab art filled skin, point follows forearm
  both sides, anchor overlap into wristband. Scale locked 86px all swaps.
- Hand view library pose-authored: open=palm, fist=back, grab/point=side;
  validate_pose rejects view mismatch + joint-limit violations
  (upper/fore/head_tilt/lean/thigh/shin/boot/shrug).
- Face life FLA pieces: blink/half-blink + visemes rest/A/O/E/M at
  measured canonical anchors eyes (62,86)/(126,86) mouth (94,140),
  pieces/face_*.png. Proof video talks + blinks.
- Pose suite: idle/flex/laugh/grab-point/walk R/L/shrug-tilt/head-turn,
  legs clean, anatomy feet rule kept.
Status NOT APPROVED pending owner verdict.
