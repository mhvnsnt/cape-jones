# Cape Ep1 V26 — cape cloth solver + rainbow root cause
Dec 27 2026 · Muse Fringe · Owner verdict pending NOT approved. Continued V25.

## GLB inspection (cape-jones-tripo-rigged-idlefix-collider-dec19.glb)
- Mesh1 = CapeJones_Cape: 23,559 verts / 25,532 tris, mat6 CJ_Cape,
  doubleSided, baseColor tex4 -> image3 Color_2cad1649 (2048 atlas,
  black/white costume + purple accents; same family as body atlas).
  Texture/material are CORRECT — sampled colors median [39,31,44],
  0.1% saturated. Cape was never rainbow in the asset.
- Skin already carries a cloth grid: 88 bones cape_00_0..cape_10_7
  (11 cols x 8 rows; top row y=1.41 shoulder line x -0.31..+0.31,
  hem y=0.29, back +Z rest). 21,080 verts cape-bone dominant,
  2,479 Spine2 (collar). BUT all 88 are flat children of Spine2,
  so posed cape = rigid board. That was the stiff exclusion reason.

## Rainbow root cause (painter renderer, not texture)
v24/v25 render(): `_lib.raster(tris.ctypes.data,
np.ascontiguousarray(cols[keep]).ctypes.data, ...)` — the color array
is a temporary; CPython frees it after extracting .data, raster() then
reads freed heap = intermittent rainbow speckle (v25 749 f48 tile;
reproduced: subdivided cape level>=1 rainbow one camera, clean other,
same parts). Fix in render_v26.py: hold tris_arr/cols_arr references
across the ctypes call. All v26 tiles sat_frac <= 0.024 (purple costume),
rest tile 0.0. This fix should be ported to any future painter render.

## Cloth solver (cape_cloth.py)
Verlet/PBD on the existing 11x8 cape bone grid, no new mesh:
- Top row pinned to posed-Spine2 rigid-follow positions (shoulders).
- Structural + shear + bend distance constraints at rest lengths,
  vectorized Jacobi, relax 0.35, 32 iters, 3 substeps @60fps, g=-9.8,
  damping 0.985. (Relax >=0.5 diverges; 0.35 max rest stretch 0.42%.)
- Capsule collision vs posed Cape joints (torso/head/arms/legs) +
  Pantera torso/head + ground y>=0.015, inside iteration loop.
- Solved particle pos + grid-tangent frame orientation written to each
  cape bone (world->local vs Spine2), then normal skinning.
- Cape tris midpoint-subdivided x2 for painter only (per-tri centroid
  sampling on 25k large tris read patchy); UV interpolated.
- fast_patch(): ancestor-chain world queries replace world_mats()
  full-148-node recompute in pose path; verified 0.0 joint diff vs v25,
  pose 0.91s -> 0.135s/frame. Needed to sim every frame.

## Proof (proof-v26.jpg, metrics-v26.json)
Simulated from f0 per segment, captured at v25 proof frames.
Rows 1-2: 741 f32 cape draped over back; 743 f82 trailing; 745 f65
mostly occluded behind Pantera; 747 f95 pooled on ground; 749 f48
trailing, NO rainbow; 751 f2 flying with throw lag.
Row 3: 747 f95 back view RIGID board vs CLOTH pooled; rest drape settle
(hem y 0.286 vs rest 0.29, max stretch 0.16%).
Mean structural stretch 0.9-4.1% in grapple, hem/deviation from rigid
up to 2.2m in inversions (rigid board points up, cloth hangs down).

## Defects named
- Max stretch spikes 59% (743 f82) / 73% (749 f48) single constraints —
  particle trapped between capsule/ground and pins; mean stays low,
  not visible as tearing in tiles, but solver is soft under fast pins.
- No self-collision; ground pooling folds through itself.
- Partner collision torso/head only — cape can clip Pantera limbs.
- Cape and body share black/white atlas, cape sometimes reads merged
  with torso at painter flat shading. Body texture patchiness unchanged.
- Still painter renderer, not in-engine; no video rendered by this lane
  (stills only, per task). Solver is per-frame stateful: video render
  must sim sequentially per segment, reset at cuts (render_v26 pattern).
- Cloth resets rigid at each segment f0; first ~10 frames settle.
— Muse Fringe
