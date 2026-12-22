# Cape Jones Rig — Gap + Standard (Dec 22, 2026)

Measured from local rig assets + cape-jones-rig-research.md (Gumball vault
inventory in repo, gigaleak study). Laws: default all-white eyes NO PUPILS
(pupils expression-only swappable FLA pieces), clean alpha, no black outline
around alpha edges, measured placement, no shortcuts.

## 1. Cape original rig — actual piece count (measured)

No `.fla` binaries exist in cape-jones; pieces are clean FLA-derived PNGs.

| Pack | Pieces | Notes |
|---|---|---|
| universal-rig-8dir/cape-jones-v2 | **88** | 8 directions: front/3Q/back = 12 ea (cape, torso, pelvis, head, upper_arm L/R, forearm_hand L/R, thigh L/R, shin_boot L/R); side L/R = 8 ea (near side only) |
| cape-jones-nopupils-rig-dec20 | **88 + 8 figures** | same 88, no-pupils default |
| head-360 | **8 heads** + neck pivots | measured pivot per head |
| spherical-40-dec20 cells | **40 whole-figure cells** | 8 yaw × 5 pitch, source art |
| Face banks (v5) | eyes 10, mouths 6 + visemes 13, brows 1 | actual FLA pieces; visemes generated-clean |
| FLA piece library copied in | 76 | eyes 28, mouths 12, visemes 14, hands 12, cape 10 |
| **Total distinct rig pieces on hand** | **~310** | incl. duplicates across pupils/no-pupils packs |

Joints/pivots: **15 body joints** documented front (neck, waist, shoulder/
elbow/wrist L/R, hip/knee/ankle L/R) — offsets template-match exact (diff
0.0), joint pivots anatomical-estimated, visually checked. **Bones: 0 formal**
(FK by chained pivots front only; no IK, no deformer bones yet). Blender
reference in repo: 26-bone. Head neck pivots measured for 8 directions.

## 2. Gumball / Foster's — measured standard

| | Gumball (GB200 v008, vault inventory) | Foster's |
|---|---|---|
| Symbols/pieces | **61 symbols** in one rig file; vault 138 FLA, 25 puppet rigs | symbol libraries: cycles, poses, hands/arms/legs, old scenes (counts per-file not inventoried — binary FLA) |
| Mouth library | **280 frames / 133 labels** | mouth/pose libraries, reuse+tweak |
| Eye library | **445 frames / 37 labels** | eye/head-direction swaps on reused cycles |
| Views | 4 views in file, separate L/R arm pose sets (not mirrors) | head-direction variants per cycle |
| Joints | permanent anatomical pivots, **no joint caps/discs** (9,291 symbols searched) | Flash symbol pivots; skew mandatory |
| Bones | none — Flash symbol puppet, no bone system | none — Flash breakup + AE comp |
| Method | puppet 80–90%, traditional redraw extremes | pose/timing first, library reuse, skew = looseness |

Key lesson: CN rigs have **zero bones**. Quality = symbol library depth
(133 mouths, 37 eyes) + anatomical pivots + skew + redraw extremes.
Bones/IK/deformers are Harmony/Spine/Godot formalizations — upgrade path,
not the original standard.

## 3. Side-by-side: ours vs theirs

| System | Cape now | Gumball/Foster standard | Gap |
|---|---|---|---|
| Body pieces | 88 (8 dir) + 88 no-pupils | 61 symbols/file, per-side sets | ✅ count parity; ours split across packs, not one FLA library |
| Joints/pivots | 15 front, estimated; 8 neck measured | permanent anatomical, all views | pivots for 7 other directions + diagonals/pitch |
| Bones | 0 (FK chained front) | 0 (Flash) | parity; IK/deformers = upgrade |
| IK/FK | FK front only | FK symbol posing | FK all directions; IK legs/arms upgrade |
| Eyes | 10 sets, front only | 37 labels, multi-view | +27 sets × angle buckets |
| Mouths | 19 (6 + 13 visemes), front | 133 labels | +114, angle buckets |
| Brows | 1 neutral (angry in eye piece) | separate brow swaps | build brow bank |
| Hands | 12 library pieces | hand/arm/leg libraries | wire per-direction, more poses |
| Cape/cloth | 10 cape states | redraw/deform extremes | deformer chain + billow cycle |
| Head/face | orbit math + 40 source cells | view swaps + skew | diagonal/pitch source art |
| Deformers | warp/skew transform only | skew mandatory, redraw | envelope/mesh deformers |
| Cycles library | none wired | walk/pose/old-scene reuse | build cycle library |

## 4. Full orbit math, plainly

Think drone around a statue. **Yaw** = walking the circle around him
(0° front → 90° side → 180° back → 360° front). **Pitch** = drone height
angle: 0° eye-level, +60° looking down from above, -60° looking up from
below, **+90° directly overhead (top-down), -90° directly underneath
(bottom-up)**. Yaw × pitch = every point on a sphere around him — that's
"360 squared": full circle around × full pole-to-pole over/under.

- Current: 16 yaw × 9 pitch (-60..+60) = **144 cells**. Missing: ±75 rows
  and both poles.
- True full orbit at same spacing: 16 yaw × 13 pitch (-90..+90 / 15°) =
  208 grid cells, but at each pole all 16 yaw collapse to **1 unique view**
  (overhead, yaw just spins him in-plane = roll). Unique key cells:
  16×11 + 2 = **178**.
- Finer: 24 yaw (15°) × 13 pitch = **266 unique**. 
- **Recommendation: 178-cell standard** (16×13, poles single + roll
  interpolation). Between cells, orbit math interpolates transforms/skew
  and swaps drawings at thresholds (Harmony Master Controller method), so
  ANY camera angle works — cells are key drawings, not the only angles.
  266 is the luxury tier if diagonal warp artifacts show.

Missing angles to create: pitch ±75 (32 cells), poles +90/-90 (2),
plus replace 104 transform-derived cells with source art over time.

## 5. FLA pieces needed for every cell angle

Per cell, full piece set = 12 body pieces (8 at pure side). Face banks
shared across cells by angle bucket (front/3Q/profile/back3Q/back = 5
buckets), not rebuilt per cell.

| Target | Body pieces | Face bank pieces | Total build |
|---|---|---|---|
| 144 cells all source-art | 144×~11 avg ≈ **1,580** | eyes 37×5 + mouths 60×5 + brows 8×5 ≈ 525 | ~2,100 |
| **178 cells (recommended)** | 178×~11 ≈ **1,960** | ~525 shared | **~2,485** |
| 266 cells | ~2,930 | ~525 | ~3,455 |

Have now: 88+88 body, 40 whole cells, ~30 face. Realistic production
method (CN way): don't draw 1,960 unique pieces — author key cells
(40 source + 34 new pitch/pole/diagonal keys), derive rest by
transform/skew/swap, redraw extremes per shot. Library depth is where
Gumball wins: mouths 19→133 labels, eyes 10→37.

## 6. Build plan to CN standard

1. Verdict existing 40s per cell; fix defects (biggest lever).
2. Pitch ±75 + pole cells (34 keys) identity-locked generated-clean,
   clean alpha no black halo, measured placement.
3. Diagonal source keys (40) replacing warp cells.
4. Face banks to Gumball depth: eyes 37, mouths 60→133, brows 8,
   × 5 angle buckets, measured placement manifest.
5. Pivots all directions; FK all cells; IK legs/arms; cape deformer;
   hand library wired.
6. One FLA master library (JSFL builder) + Godot runtime, orbit dial
   yaw/pitch/roll, swap thresholds, in-between interpolation.
7. Cycle library (idle/walk/fight) Foster-style reuse.
8. Gate packet → verdict → cast rollout same template (144→178 each).

Status: analysis only; rig v5 code on main 5362a11; binaries await
batched browser upload.
