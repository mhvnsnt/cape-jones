# BROTHERMAN turnable rig — where it is, honest state (owner Dec20 20:28 CST)
Status: front v16 + side-right v8 APPROVED perfect unchanged. New directions NOT APPROVED pending verdict.

## Where the BROTHERMAN rig is
- Approved front: production/2d-parking-lot/brotherman-fla/full-gp-v16/
- Approved side-right (back-of-right-fist): production/2d-parking-lot/brotherman-fla/angles-back-fist-v8/
- 8-direction pieces+pivots+GP: production/2d-parking-lot/brotherman-fla/universal-8dir-v2/
- Measured pipeline (DWPose landmarks, computed GP skeleton/full/combined, gate): production/universal-rig-8dir/measured-pipeline-dec20/
- This pack: brotherman-turnable-rig.json (turn dial 0-7 drawing substitutions, hierarchy, controls, per-direction landmarks/pivots) + proof video/sheet.

## Is it an actual rig?
Honest: the measured turntable alone is 8 normalized whole figures — turnable reference, not a movable puppet by itself. The actual movable rig is the FLA pieces per direction + pivots + hierarchy + substitution dial in brotherman-turnable-rig.json. Front and side are proven moving (v16 poses, v8 side poses in proof video after turntable). Other 6 directions have pieces/pivots/GP but pose-library proof (walk/fight every angle) is still owed — do not claim it until rendered and eye-checked.

## Higher level, Gumball / Foster's way (research, no Gigaleak held)
No Gumball/Foster production or Gigaleak files are held in repo/workspace (searched Dec20); none pulled, never claimed. Public production method applied:
- Foster's: Illustrator/Flash/After Effects puppet — hand-drawn assets scanned, parts on separate layers inside character symbol, tween + frame-by-frame, shape language designed for Flash while staying organic.
- Harmony/Gumball-class: peg per drawing, permanent pivots at anatomical joints, hierarchy root>pelvis>torso>neck>head, shoulder>upper>fore>hand, hip>thigh>shin>boot; drawing substitutions per angle/expression/hand scrolled with [ ]; master controller turn dial swaps whole direction (body+head+shoulders together, never head-only on static front); deformers/mesh weights sum 1.0 smooth at joints; draw-order keys arms-front/behind; IK/FK with joint limits (elbow forward only).
- Next level owed: expression/hand substitution libraries every direction, colored GP (different colors lines vs shading, Cape old style) every character, walk/fight pose proof every angle, forearm canonical-length rebuild (worst measured deviation 18.8-20.2%).
Sources: docs.toonboom.com Harmony cut-out rig; helpcentre.toonboom.com substitution drawings; Foster's Flash production (Wikipedia/AWN summaries).
