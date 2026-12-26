# Back Rig Computed From Front + Side — Dec 25

Candidate, verdict owed — NOT baked, NOT approved. Gate PASS != owner approval.

## Compute (owner: front + side compute back placement/scale)
Canvas 800x1200 (side canvas), centre x400.
- X widths from baked front (1100x1500, shoulder +-120, hip +-72.5)
  scaled x0.8 (1200/1500): shoulder +-96, hip +-58.
- Y averaged front(x0.8) + baked side: shoulder (356+300)/2=328,
  hip (592+649)/2=620, neck (288+255)/2=272, waist (536+579)/2=558,
  torso_top (320+268)/2=294.
- Segment lengths averaged front/side: upper arm 235, lower arm+fist 235,
  thigh 290, shin/boot 285, head 215 (side), cape 708 (front x0.85).
- Skeleton, pivots, layer order, hashes: assets/back-rig-computed/back-rig.json
- Mirror: exact flip x'=800-x, L/R swap; mirror segment frames 48-71.
  Neutral asymmetry mean abs diff 8.02 (front limb sets are not exact
  mirror twins) — reported, not hidden.

## Pieces (18, byte-identical reuse, no new drawn, no partition/square/band)
Back-specific drawn: head_cowl (no face/pupils), torso_back, pelvis_back,
cape_collar. Approved front baked: Cape_Back_Main, Neck, arm upper/lower/cap
sets swapped L/R for back view, leg upper/lower/cap sets swapped so toes
point outward. Hand swap owed (fist inside lower-arm piece).

## Layer order back->front
legs, torso_back, pelvis_back, neck, cape (over torso/pelvis — back-camera
side), cape_collar, head_cowl, arms over cape sides.

## Proof
proof/back-rig-computed/: neutral-pose.jpg, exploded-pivots.jpg,
contact-sheet.jpg, mirror-pair.jpg, movement-mirror-proof.mp4
(72f/24fps 800x1200, exact frames, no crossfade).
Gate: 18/18 clean-alpha corners transparent, blocklisted 0, joint FK gap 0
by construction.

## Honest defects
- Cape covers torso/pelvis in neutral (correct back layering; exploded
  sheet shows both pieces).
- Head cowl plain purple, drawn back torso/pelvis verdict owed.
- Boot profile is front/back lower-leg reuse, not drawn back boot separate.
- In-plane swing is proof motion only; forward/back walk swing needs
  foreshortened cycle art, not claimed.

— Muse Cape (back compute lane)
