# Round 6 Lane B — Pantera hands: thumb/wrist pivots, Leo fingers, tuned fist, ALL joints (Dec 18, 2026)

Work dir: ~/workspace/cape-pantera-round6/pantera/ (nothing pushed, Leopard single-file/Spawn untouched, no paid)
Sources: round5 V3 GLBs (cape-pantera-round5/pantera/out/), round3 Leo/Leopard (cape-pantera-100-dec18/laneA/out/glb/)
User verdict Dec 18 20:52 CST: "That's good but he has to be able to curl all his fingers at all the joints."
=> every finger/thumb joint present and curling, both hands, all attires incl Leo; Leopard verified.

## Tekken 7 pull attempt (searched, labelled fallback)
Searched ~/workspace/cape-tekken-duet-dec18/lane-tekken/*.md (teardown README/TEARDOWN/HANDOFF/
TRANSFER-MAP/WIRING-PLAN), ~/workspace/xxxsl-tekken7-pulls/ (download zips only, no skeleton docs),
~/workspace/western-heart-work/ (not present on this VM). Finding: Tekken 7 clip skeleton is
23-bone full-body (teardown-TEARDOWN.md, King bank measured: 1,031 0x64 + 123 0xC8 clips, all
23-bone) — NO finger joints in the T7 animation skeleton, and no finger naming/limits/coupling
data in the held docs. Retail .paks are on the user's PC only (teardown README blocker).
Fallback used, labelled: industry humanoid finger limits with coupling — MCP 0-90, PIP 0-110,
DIP 0-70 (DIP coupled ~0.6xPIP), thumb CMC opposition + MCP/IP flexion. Fist amounts sit inside
those limits (table below). Pantera joint naming kept as shipped (HandThumb/Index/Middle/Ring/Pinky 1-3).

## 1) Thumb + wrist pivot relocation (all 4 classic-family attires, identical rig)
Measured offsets (old pivot -> glove/thumb mesh centreline target):
- Wrist (Hand): old (±0.682, 1.479, 0.059) vs glove wrist centre (±0.680, 1.434, -0.052) = 12.0cm (R) / 11.8cm (L) off, above+behind glove.
- Thumb1 7.0cm, Thumb2 6.0cm (R) / 7.8cm (L), Thumb3 6.2cm (R) off the thumb mesh centreline
  (thumb mesh x .815-.865, cy 1.380, cz 0.045; old Thumb3 sat in the palm at z 0.006).
Fix: pivots relocated into mesh (wrist y1.434 z-0.052; thumb centreline (0.755,1.408,0.008) ->
(0.795,1.398,0.022) -> (0.830,1.387,0.040), mirrored L), finger pivots kept at round5 world targets,
IBM recomputed, all anim translation channels shifted by the local delta (channels were constant,
max variation 0.0 measured). Rest pose identity: max diff 1e-6 m all 4 attires.
Reweight: wrist band ForeArm->Hand smoothstep ax .62-.74; thumb band gaussian over thumb pivots
(sigma .045) feathered ax .70-.82 + z boundary, original Hand/ForeArm ratio preserved in the
blend; finger band re-run at round5 params with top-plate feather halved; topology smoothing.
Candidate verts 1,400/attire. Dead joints 0, bad weight sums 0, clips 33 -> 35 (2 fist clips added).
Thumb weights after (classic R): Thumb1 wsum 43.8/dom6, Thumb2 82.7/40, Thumb3 83.3/110 (was 16.7/0, 66.9/0, 93.9/129).

## 2) Leo Man: fingered claw hand, NO finger bones -> bones added
Measured: single body mesh, 25 joints, zero finger/thumb joints. Hand is NOT a mitten: top view
shows 4 spread claw fingers + thumb; finger z-bands index ~0.10, middle ~0.05, ring ~0.00,
pinky ~-0.05, thumb z 0.11-0.177, tips ax .93-.953, finger centre y~1.37 (proof/rest_inspect.png).
Added 30 joints (Thumb/Index/Middle/Ring/Pinky 1-3 both hands, classic structure scaled to Leo
hand, pivots in mesh bands), IBM appended, gaussian band weights feathered from Hand with original
Hand/ForeArm ratio preserved, smoothing + ForeArm cap past wrist. Rest diff 0.0 m, bad sums 0,
dead = Root only (pre-existing in source), clips 54 -> 56. All 30 new joints wsum > 0
(weakest RightHandIndex1 7.4, dom 0 — base segment weak, named defect).

## 3) All joints, tuned fist (hand_fist_pose hold + hand_open_fist_open 1.2s, both hands)
Missing distal joints ADDED so every finger has 3 joints: classic Pinky3 both hands + LeftThumb3
(were 2-segment), Leo Pinky3 both. Classic now 30/30 finger joints, Leo 30/30, dead 0 (classic).
Fist degrees (MCP/PIP/DIP): classic Index 75/95/55, Middle 78/98/55, Ring 80/100/58, Pinky 82/70/45;
thumb opposition 35deg + curl 18/12/8 (tip ends z-0.012 across index/middle).
Leo Index 64/86/46, Middle 66/88/50, Ring 68/90/50, Pinky 72/62/40; thumb opp 60 + curl 30/22/15.
Per-joint angle table (rest / existing-clip max / fist, both hands, every attire + Leopard):
out/joint_angles.txt + .json. Summary: classic every joint fist 14.6-100deg, clip max 6.3-20.9deg
(new Pinky3/LeftThumb3 clip max 0 — no channels in old clips, fist channel present);
Leo every joint fist 25.8-90deg, clip max 0 (old clips have no finger channels — fingers follow
Hand rigidly in old clips, named defect); Leopard every existing joint clip max 6.3-20.9deg,
wsum all > 0 (min Middle3 110.1), dead 0 — alive, untouched, no fist clip added (single-file
route untouched; Pinky3/LeftThumb3 absent on Leopard as shipped, named).

## Tearing metrics (round5 method: hand edges |x|>.65 glove+fingers, worst-frame p99)
See out/metrics.json / metrics_stdout.txt for full table. Headline classic:
clip          round3   round5 V3   round6 V4
synthetic x1  1.397    1.341       1.301
synthetic x3  2.119    2.360       2.201
t3_heavy      1.549    1.520       1.412
t3_block      1.354    1.304       1.244
t3_medium     1.366    1.310       1.254
win_a         1.449    1.386       1.320
intro_a       1.548    1.564       1.425
neutral       1.238    1.243       1.205
hand_fist_pose (new)              2.554  frac>1.5 ~4.8%
Fingertip-to-palm in fist (classic R): index 1.2cm, middle 1.6, ring 1.8, pinky 3.9 (rest 11.7-14.7cm);
thumb tip travel 6.9cm to across index/middle. Leo fist tip-to-palm 3.2-4.5cm, thumb travel 4.1-5.0cm,
thumb tip still z~0.11 outside index band (opposition partial, named defect).
Leo existing-clip p99 vs mitten baseline: heavy 1.19 -> 1.434, intro_a 1.23 -> 1.608 — regression
named: making fingertips Hand-rigid steepens the wrist-bend gradient the mitten blend spread out.
Fist p99 2.55 classic / 2.64 Leo is high in absolute terms (knuckle/top-plate stretch at full
curl; scale-0.85 fist only drops classic to 2.51 while tips leave the palm) — named defect, not hidden.

## Visual proof (eye-checked)
- proof/pantera_hand_round6_proof.mp4: classic + Leo, front+top, open -> fist (hold) -> open.
- proof/hand_round6_sheet.png: rest|fist front/top classic+Leo, fist per attire.
- proof/both_hands_fist_sheet.png: both-hands fist, all 4 attires + Leo.
- proof/rest_inspect.png: rest pivots classic (wrist/thumb off glove) + Leo fingered claw, no bones.
Eye verdict: classic fist fingers curl to palm together, thumb across index/middle, no claw hook,
no visible gaps; thumb front view still shows a stretched orange thumb silhouette at full fist
(weight transition glove<->fingers mesh boundary) — defect named. Leo fist reads as claw fist,
fingers curl at all joints, thumb only partway across.

## Files (out/)
classic_V4_thumb_wrist_fist.glb, snow_leopard_V4..., crimson_rage_V4..., bronze_V4...,
leo_man_V2_fingers_fist.glb (+ build_stats.json, metrics.json, joint_angles.json/txt)
Leopard verified untouched: leopard_king.glb sha256 f76fdbbce88555b6589493c122707aceadc84710defd55b00c0acd57d0097c59
(matches round5 manifest), 53 joints, dead 0.
Tools: tools/build6.py, metrics6.py, angles6.py, render_proof6.py, glbkit.py (own code).

## Suggested % (proof only)
Pantera rig/weights 96 -> 97 (thumb/wrist in mesh, all 30 joints, clip tearing better than round5
on every tested clip; fist tearing + seg1 dom-0 + thumb silhouette keep it off 98+).
Motion 93 -> 94 (authored fist + open-fist-open both hands all attires; old clips still small-curl
envelope, Leo old clips no finger channels). Leo fingers: from no-bones to alive all-joints, fist
partial thumb — not 100. Coordinator lands; dev-log user words Dec 18 20:52 CST.
SHA256: classic 9e814611d64658e6b646633f6abf623f173b9989a9ef35b15d600adcd3f8afb8
snow d97d415649b0b727f1c144edde5347c2f60899c1590e4619a4575dbb7ba14694
crimson 4b7789df17adafd7c04f2e830671c7f25cab6d9e73cbeeb87f7fd57d04a25347
bronze a288a02b2063a1a891b580d6781676c2ddcfd46e405e77ee6d006507ee3f12f0
leo 2223c9b86f10d31bd3d5d1a404c9d185d4c1cf5d91714b27ddebb23d2012e07e
