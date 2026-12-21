# BROTHERMAN v8 gated fight sequence (owner Dec 20 2026 23:26 CST)

Owner: "Let's see then keep working" after the pre-render gate landed
(cape-jones main 1cf37618170e). This is the NEXT CLEAN BUILD proving the
gate on real new work, not only fixtures.

NOT APPROVED pending owner verdict. Approved side-right v8 back-of-fist
rig unchanged as base; this sequence is a new candidate on top of it.

## What was built
Guard -> jab -> guard2 -> jab -> guard -> flex -> guard fight sequence
on the approved v8 rig (generated FLA pieces only, dorsal-back right
fist thumb hidden pinky bottom, tank strap/armhole bare shoulder, white
wrist tape flush, near arm z above head above far arm, knees connected).
Far arm counter-posed with its own angles. Builder:
build_gated_fight.py.

## Gate proof (assert before render)
Each key pose (guard/jab/guard2/flex) staged as its own build dir under
builds/ with baked rotated clean-alpha pieces (border alpha 0, padded
margin), build-manifest.json with measured placements, 14 joints,
measurements from the actual posed masks (wrist overlap min 3847px,
junction background 0px, elbow flexion -130..-8 forward, wrist bend
-10..5). Builder calls assert_gate() on ALL FOUR key poses FIRST;
only after 4x PRE-RENDER GATE PASS does it render proof sheets/video.
Negative controls in the same run: no-manifest build FAIL, bad-source
build FAIL (proof/gate-gated-fight.json). Joint socket overlap >=150px
checked by the gate on every declared joint of every key pose.

## Proof
- renders/brotherman-v8-gated-fight-proof.mp4 (4.08s, 12fps)
- proof/gated-fight-poses.jpg (4 key poses, gate pass labeled)
- proof/gated-fight-zoom.jpg (jab wrist/fist, guard elbow, flex fist,
  jab head seat; eye-checked clean)
- proof/gate-gated-fight.json (gate results + negative controls)

## Honest defects
- Far guard arm is largely occluded behind the torso in pure side view
  (only tape/fist glimpses); anatomical, but the counter-pose reads
  weakly from this angle.
- Interpolation between key poses is eased FK only; no secondary
  motion (bandana/hair/cloth) yet.
- Contact sheet + GP overlays in each build dir are the approved v8
  inspection artifacts copied in pre-gate (eye-check before attach
  already done on v8); new-sequence contact sheet is
  proof/gated-fight-poses.jpg rendered after gate pass.
