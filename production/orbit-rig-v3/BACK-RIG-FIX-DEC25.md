# Back rig owner fix — Dec 25

Owner verdict on baked back: legs skinny/small, arms not attached
(forearm-bicep, bicep/shoulder-torso), hands attached to forearm good
(fused, kept). Fixes applied exactly, verdict owed, gate PASS != approval:

- Thigh + calf/shin scaled up 25% (render 104x218 -> 130x272 thigh,
  103x271 -> 129x339 shin) and lowered 50px. Canvas extended
  800x1200 -> 800x1350 so feet (~1297) are not cropped.
- Shins apart +5px space: whole legs spread 2.5px/side so knee balls
  stay coincident (thigh knee ball = shin knee ball centre 305/455,983).
- Arms attached: upper arms moved in/down, shoulder ball pegged into
  torso shoulder cap, shoulder joint at torso seam (286/512,333);
  forearm elbow ball centre placed onto upper-arm bottom centre
  (208/590,497). Hand fused to forearm kept as-is.
- Head down 10px (box y 62.5 -> 72.5), neck joint unchanged.
- Cape down 25px (box y 145 -> 170, cape_top 175 -> 200), layer
  unchanged: cape behind torso.
- Joints rebaked exact connection (measured ball/bottom centres):
  waist (400,595), neck (400,300), cape_top (400,200),
  shoulder (286/512,333), elbow (208/590,497), hip (340/441,762),
  knee (305/455,983). FK rotations only, no free offsets.

Gate: 13 pieces byte-identical, blocklist 0, clean-alpha corners,
joint gap max 0.0px 101-pose sweep. FLA rebuilt registration at
baked pivots, Animate open owed not claimed.
Proof `proof/baked-back-rig/`: neutral, joints-overlay, contact sheet,
mirror pair, closeups shoulder-elbow / hip-knee / neck-waist / legs,
movement-mirror 72f/24fps 800x1350 (mirror 48-71).

Honest defects: primary cape contact-sheet-scale copy, hem ~849;
belt fused pelvis, hand fused forearm, boot fused shin — separate
swaps owed. Legs now longer/bigger per owner numbers; proportion
verdict is owner's.

— Muse Cape (back rig fix lane)
