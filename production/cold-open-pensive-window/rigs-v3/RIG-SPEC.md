# Dancers Rig Jones V3 — cutout puppet spec (owner sheets Dec 19 2026)

Source: owner-supplied exploded cutout sheets (APPROVED build base):
velvet-cutout-sheet.jpg, roxie-cutout-sheet.jpg, sable-cutout-sheet.jpg
+ spawn-jones-screenshots.png, jones-head-turnaround.png.
Parts extracted white-key, largest-component shaped alpha, no square crops.
Circle-cap joints from sheets are the pivots.

## Naming (studio)
- Rig root: CH_VELVET_RIG_V3 / CH_ROXIE_RIG_V3 / CH_SABLE_RIG_V3
- Drawings: NAME_OBJECT_01 (e.g. VELVET_THIGH_L_01), swaps _01.._06
- Pegs: NAME-P (Master-P, Pelvis-P, Torso-P, Head-P, UArm_L-P...)
- Groups: NAME-G; Master Controllers: MC_DANCE, MC_HAIR_LAG, MC_MOUTH

## Hierarchy
Master-P > Pelvis-P > Torso-P > Neck-P > Head-P > HairBack/Front, Mouth
swaps, (Sable Eye sublayers); Torso-P > UArm_L/R-P > FArm-P > Hand swaps
(6: relaxed/open/fist/point/grip/gesture); Pelvis-P > Thigh_L/R-P >
Calf-P > Heel-P.

## Visemes
Sheet 6 (rest/A/E/O/U/F-V etc.) expanded toward Preston Blair 12:
A, E, I, O, U, M-B-P, F-V, L, R, S, Th, W-Q — sheet shapes mapped,
missing shapes derived by morph between sheet visemes, labeled derived.

## Palette tokens
VELVET skin #6b3f2a hair #2a1a14 suit cheetah #e3ae3a lips #8e2f3a
ROXIE skin #f3d3c0 hair red tiger orange/black lips red
SABLE skin #c08a5e hair brown waves snow-leopard white/grey, black straps

## Deformers / secondary
- Velvet: one-piece unified torso spine (upper+pelvis same spine angle,
  medallion pelvis-parented in art), afro envelope lag, bangs bounce.
- Roxie: bangs curve lag, tiger mask slide (Chowder), pendant pendulum,
  hip-tie lag (in pelvis art), back-hair curve lag.
- Sable: X-straps floating mid-waist peg = average(torso,pelvis) angle,
  O-ring anchors in strap art, eye sublayer swaps (4).

## Chowder = Unmoving Plaid
Pattern unparented, full-frame screen space; outfit fill mask from suit
pixels; ink + cel shadow multiply preserved on top (dark pixels excluded
from pattern); pattern scale set per shot (cell 46px at 1280x720 proof).

## Stress test
Extreme pose frame rendered (arms overhead, wide legs, torso/head twist):
joint pivots coincide by FK construction, zero joint breaks; named
defects in proof report (hand orientation, heel floor contact, Sable
mouth placement at extreme head angle).
