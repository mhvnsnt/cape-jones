# Pantera/Cape scenes round8 — defect fixes (not pushed)

Jones = Duet clean-sliced 2D rig pieces only; Pantera = 3D only
(dimension gate Dec19 00:20). Pantera GLBs: parallel-lane V6 warpfix via
`--glb-dir ~/workspace/cape-pantera-round8/pantera/out` (script accepts any
GLB dir; default = round7 V5). Leo/leopard Tripo rigs untouched.
Existing Ep1 SFX mix only, no generated voice. Facing gate 14/14 PASS
(checks.json, all means < -0.3 toward Jones).

## Fight — pantera-vs-cape-fight-round8.mp4 (11.5s, 1280x720, 24fps, on twos)
Round7 defects fixed:
- No contact / distance too large: spacing computed from measured strike
  reach (probe_reach.py). Pantera steps/lunges in; contacts measured in
  checks.json: f58 medium kick foot x504 on Jones chest (~517), f106 heavy
  kick x475 through guard to chest, f191 light jab x505 on Jones face (~504).
- Jones rush doesn't close gap: Jones rushes 424->478 with stride cycle,
  body punch lands on Pantera's low block f149 (fist 679 vs block 668),
  Pantera slides back absorbing; counter punch to block f210 (673 vs 663).
- Recoil timing: Jones recoil starts ON the contact frame (snap mix +
  1-frame soft flash + knockback travel + shake), decays to guard/tired.
- Guard arms-akimbo -> natural guard: elbows tucked, lead fist at chin,
  rear fist at chest (pose-sheet iterated, jones-pose-sheet3.png).
- Recoil wide T-spread -> bent asymmetric fling (one arm up bent, other
  down/back, root thrown back, stagger legs), never symmetric straight.
- Jones pasted by body anchor at constant scale (round7 bbox-centre paste
  slid/shrank him when arms raised).

## Swap — pantera-swap-scene-round8.mp4 (9.8s)
- Plate sodium -> purple-lot grade, same as fight.
- Recoil arms spread stiff/held -> startle on each attire pop, decays in
  ~14f to a varied settle per attire (point/guard/hands-up/look/lean-in).
- Crimson leg twist -> t3_medium window cut to t0-0.48 (strike peak 0.39),
  ending before the t~0.52 contorted recovery; leg clean in sheet f152/f158.
- Bubble held long -> "hey man, you look different" f28-75 (~2s),
  punchline bubble last 1.5s only.

## Files
build_scenes.py (both scenes, --proof keyframes, --glb-dir), jones_common.py
(pose library), probe_reach.py, checks.json, fight/swap contact sheets,
jones pose sheets, layer cache/ (recomposite-fast iteration).
Eye-checked contact sheets after each iteration; no named defects remaining
by agent eye-check. Owner verdict pending. NOT pushed.
