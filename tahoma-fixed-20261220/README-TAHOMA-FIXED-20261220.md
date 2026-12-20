# Tahoma rig broke — what changed, what broke him, fix (Mars 2026-12-20 12:52 CST)

Broken clip: wire-all-tools-20261220/tahoma-opentoonz/render/cape-jones-dance-v2-20261220.mp4
REJECTED, do not use, kept as checkpoint.

## What was added new in the broken Tahoma build
Tahoma2D xsheet/levels/pegbars (12 columns) — that part is fine and kept.
But it was built from guessed placement instead of the approved rig:
- Whole Arm_Front/Arm_Back and Leg_Front/Leg_Back_GRAFTED pieces, NOT the
  approved v7c split upper/lower/cap pieces. No elbow/knee joint balls.
- Guessed centres/pivots: arms cx300/800 top380 center(±130,-178) rot 70..112;
  legs cx460/640 center(±35,-248) rot ±8. Approved: shoulders (430/670,445),
  hips (470/615,740), elbow balls (60,222)/(99,222), knee balls (95,314)/(100,314),
  pose() arm -60/+60 upper, lower ∓twist, legs ∓10.
- No arm snap slot: whole arms under torso. Approved: upper arms under torso,
  lower arms+caps ABOVE torso.
- Sliced Mouth_Smile/Mouth_Open (96x63 / 105x95 skin oval patches with black
  ring) at cx550 top298 scale0.95 — RIG-09 violated again. Approved clean
  mouths: inner art only, transparent, widths 26-48, centre (550,370+bob),
  feathered skin cover, no outline/oval/skin patch visible.
- Head rotated/bobbed separately, mouth not following approved placement;
  no blink. Table bob+scale0.9 on top of piece bob (double transform).

## Fix — donor/Tahoma ON TOP of approved perfected rig
build_fixed.py computes every Tahoma column from the approved builders
(build_applied_clip.pose/constants, build_v2_v3 clean mouth widths/skin cover,
build_v4_blink exact eye interiors 108/105px). 22 columns in approved peg
order: background, cape_back, leg upper/lower/cap x2, arm upper x2, pelvis,
collar, torso, belt, arm lower+caps snap slot, neck, head blink substitution,
skin cover, clean mouth substitution. Grease Pencil overlay (Blender .blend +
guide still, debug only) marks approved pivots incl. clean cover circle around
mouth (feathered skin cover, NO visible outline — RIG-09).
Rendered in Tahoma2D 1.6.3 tcomposer, 36f 1100x1500 24fps, chunked 6f
(OOM at larger ranges). Frame1 vs approved v4 f0 mean abs diff 1.535.
Approval 0/1. Originals untouched.

## New gate RIG-10
Donor/tool additions attach ON TOP of approved positioning/pegging/placement;
improving must never break/regress approved working. See standards gates.
