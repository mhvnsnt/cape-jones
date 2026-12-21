# Spherical turnaround rig standard
# Full spherical turnaround rig standard (owner Dec20 20:35 CST) NOT APPROVED pending verdict

## Plain answer: how Gumball / Foster's / Smiling Friends rigs feel 3D
It is not real 3D and not one drawing stretched. It is a **drawing-substitution puppet**:
every angle is its own clean drawing/FLA piece set, swapped by a master dial, with peg
hierarchy + deformers blending between neighbouring angles. Foster's: Illustrator art
into Flash, nested symbols (character symbol > body parts > hands/eyes/mouth libraries),
reuse libraries of walks/poses. Gumball Wattersons: 2D puppet in Harmony/Flash, parts
rigged, composited with lighting/shadow matching photographic backgrounds, perspective
cheats. Smiling Friends: Adobe Animate seasons 1-2 (Harmony reported season 3), design
rules for 3/4 + profile, hands, pupils, mouth construction. Harmony standard: peg per
drawing, permanent anatomical pivots, hierarchy root>pelvis>torso>neck>head + limb
chains, drawing substitutions scrolled [ ] per part (mouth/eyes/brows/hands/outfit/
direction) same pivot/scale, Master Controller for head/turnaround, deformers, IK,
draw-order keys, autopatch ball-socket joints.

**Giga/official files honest state:** searched workspace/repo Dec20, no Giga leak,
Gumball, Foster's or Smiling Friends production rig files held (only our own
RIG-METHOD-GUMBALL-VS-OURS.md notes). Nothing pulled or claimed. Method above is
public industry documentation wired into our measured pipeline.

## Our top standard going forward: spherical grid
- **8 yaw** (front, 3Q-front-R, side-R, 3Q-back-R, back, 3Q-back-L, side-L, 3Q-front-L)
  x **5 pitch** (+60 top-down, +30 high, 0 level, -30 low, -60 bottom-up) = **40 cells/character**.
- Master dial (yaw,pitch) swaps **whole body+head+shoulders+cape together**.
  Head-only turn on static front body FAILS. Skeleton shifted outside body FAILS.
- Per cell: whole-figure reference (existing clean first, else generated identity-locked)
  eye-checked standalone before cutting; DWPose 133pt landmarks computed; GP color
  overlay skeleton+full+combined separate (cyan outline, magenta inner, blue shadow,
  orange highlight, green medial-axis, red bones, yellow joints, lime face);
  similarity-only normalization height1400/baseline1460; clean shaped alpha border 0,
  no square crop/window, no white alpha holes (arm/shirt, palm/fingers = FAIL);
  generated FLA pieces only, no procedural/pill/painted substitutes, no shortcuts
  unless owner says "shortcut" verbatim.
- Swap libraries ride every cell: head chart 8x5 look up/down/level, expressions
  brows/eyes/mouth A-G/X, hands back/palm/side thumb top/inside dorsal back-of-fist,
  outfits same pivot/scale/z (dancers Chowder texture), arms-front layer law,
  Cape cape top-layer back-facing + 90% white eyes (pupils expression only).
- Opposite yaw = baked vertical-axis mirror, anatomy re-eye-checked, text restored.
  Never runtime negative scale, never inverted.

## Proof this wave
- `proof/spherical-chart-40cell.jpg` grid chart.
- `proof/brotherman-spherical-pitch-sheet.jpg` + GP color: high/low/extreme rows
  generated from approved reference. **Defect named: pink bandana missing in pitch
  sheet** - regenerate identity-locked before cutting pieces. NOT APPROVED.
- `proof/cape-jones-spherical-pitch-sheet.jpg` + GP color: cape top layer back-facing,
  white eyes no pupils. NOT APPROVED.
- Level row held: BROTHERMAN front v16 + side v8 APPROVED perfect, measured 8-dir;
  Cape measured 8-dir pupils version perfect owner 20:23, no-pupils lane separate.
- Cast (Velvet/Roxie/Sable/AfroBeatz/Jerome/Pantera-2D): level-row 8-dir lane in
  progress in parallel; pitch rows owed per registry, Pantera 3D stays show default.
- Registry: `spherical-rig-registry.json`. Gate in registry.

Ranked next: 1) owner verdict chart+sheets; 2) regenerate BROTHERMAN pitch sheet with
bandana, cut pitch cells measured GP both leads; 3) cast pitch rows after level rows;
4) head/expression/hand substitution libraries; 5) forearm canonical rebuild (~20% dev).
