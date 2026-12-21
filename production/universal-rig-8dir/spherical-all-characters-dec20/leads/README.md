# BROTHERMAN + Cape Jones full spherical rig wave — NOT APPROVED pending owner verdict

Owner Dec 20 20:40 + addendum: pitch rows at EVERY turned angle (3Q and side included),
all 8 yaw x 5 pitch cells real turned figures. Built in `leads/` only; not landed to GitHub
(parent lands combined).

## Count verification (explicit, per character)
- **BROTHERMAN: 40/40 cells** — 8 per pitch row (+60/+30/0/-30/-60), 5 per yaw column.
- **Cape Jones: 40/40 cells** — 8 per pitch row, 5 per yaw column.
- Gate: `gate.json`. Border alpha max = **0** for every cell, both characters.
- Height: target 1120px on 800x1200 canvas, baseline y=1168. BROTHERMAN 1011–1120px
  (max deviation 9.73%, width-limited extreme front cells); Cape Jones 932–1120px
  (16.79%, width-limited extreme front/3Q cells). Width-limited = extreme foreshortened
  figure hits max width before target height; no non-uniform stretch applied.

## How built
- 4 identity-locked generated sheets in `sheets/` (eye-checked standalone before cutting):
  BROTHERMAN pitch sheet 5 yaw x 4 pitch **with pink bandana in every figure** (named defect
  from prior wave fixed in pitch rows), Cape Jones pitch sheet same grid, and one swap-library
  sheet per lead (expressions / hands / poses / look directions).
- Level row (pitch 0): existing measured 8-dir held (BROTHERMAN front v16 + side v8 APPROVED;
  Cape pupils version perfect). Pitch rows: generated front/3Q-front-R/side-R/3Q-back-R/back
  per pitch; left-side yaw = baked vertical-axis mirror (never runtime negative scale).
- Cut by connected-component segmentation, shaped alpha (border-flood only, interior whites
  kept — no white alpha holes punched), similarity-only normalization, same canvas/pivot for
  every cell so master-dial scrolling swaps with no rescale.
- `cells/<char>/` 40 PNGs each. `pieces/<char>/` registered FLA piece sets for level+high+low
  rows x 8 yaw (head/torso/arms/pelvis/legs + pink-bandana piece / cape-top-layer piece),
  400x600 registered canvases, pivot/scale/z in registry: BROTHERMAN 184, Cape Jones 192.
  Pieces are anatomical-zone segmentations of the generated whole figures — not hand-drawn,
  not procedural substitutes.
- `library/<char>/` 42 swaps each: 6 expressions + 12 brows-eyes/mouth sub-swaps, hands
  right+left (back-fist dorsal/palm/side/point/thumbs-up/claw), 6 poses
  (idle/walk/fight/point/flex/run), 6 look directions; plus `head_chart/` 40 heads (one per cell).
- `registry/master-dial-registry.json`: every cell/piece/swap with file, yaw, pitch, pivot,
  scale, z-layer (cape back z0, arms-front z60, hands z70, expression parts z80/81).
- `proof/`: 40-cell contact + GP-color computed overlay (cyan ink, magenta inner, blue shadow,
  orange highlight) per lead, swap-library contact + GP, turntable/pitch-sweep/spherical video.

## Honest defects (named, not hidden)
1. Level row identity mismatch: held approved BROTHERMAN level row has **no pink bandana**
   (pitch rows all have it) and its front belt has a white hole + jagged alpha fringe from the
   source cut. Cape level row has pupils (perfect version); pitch rows are 90%-white no-pupil.
   Owner call: keep approved level as-is or regenerate level row bandana/white-eye locked.
2. Baked-mirror 3Q-front-left pitch cells show reversed BROTHERMAN shirt text (mirror law
   requires text restored; not redrawn here).
3. Cape expression sheet: surprised/shout heads and look-up head have pupils, not only the
   designated pupils variant.
4. BROTHERMAN library back-fist thumb sits across the fist front rather than purely
   top/inside dorsal; cell fists are dorsal.
5. FLA pieces are zone segmentations of whole figures (registered, scroll-safe), not yet
   artist-cleaned joint-overlap pieces; expression sub-swaps are registered bands of the
   expression heads. GP overlays are computed color separations, not hand Grease Pencil.
6. Extreme pitch cells are width-limited (height deviation above); source figures are
   sheet-resolution, upscaled in cells.

Status: **NOT APPROVED pending owner verdict.** Nothing landed to GitHub from this lane.
Ranked next: 1) owner verdict on contacts/video; 2) level-row identity decision (defect 1);
3) restore shirt text on mirror cells + artist-clean FLA joints; 4) parent lands combined.
