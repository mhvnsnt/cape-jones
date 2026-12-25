# Lane B — Cape bone colliders + cloth collision (Dec 19)

Nothing pushed. Parent integrates.

## Deliverables (this folder)

- `cape-jones-spawn-capecloth.glb` — 47,138,604 B, sha256
  `4e81788476f0528baf885df930dd45ef44c108c62270efa5d89e55d808880577`.
  Built from `cape-spawn-walk-fix-dec19/out/cape-jones-spawn-walkfix.glb`.
  Cape collision baked into 9 clips: idle, walk, run, wave, talk_gesture,
  idle_default_ik, walk_default_ik, campy_walk, campy_hunched_walk.
  No new morphs (still 80), no mesh/body/other-clip changes.
- `collider-spec.json` — runtime collider spec (20 colliders, measured radii,
  cloth params) for Spawn wiring.
- `cape-cloth-runtime.js` — three.js runtime version of the same system
  (live poses the bake cannot see; syntax-checked, not browser-tested).
- `gate.json` / `verify.json` — measured gate before/after + independent
  re-parse verification of the patched GLB.
- Scripts: `cape_cloth.py` (GLB/pose/skin/colliders), `apply_cape_cloth.py`
  (sim+bake, takes GLB path argument), `finalize_glb.py` (de-shared accessor
  append), `merge_clip_edits.py`, `verify_gate.py`, `baked-deltas.npz`,
  `idle-local-values.npz`.

## Route chosen: bake cape-bone translations, not morphs

Cape bones `cape_00_0..cape_10_7` (11x8) are siblings under Spine2, already
keyed per clip. The sim moves their origins; the mesh follows through its
existing skin weights. Zero new morph targets (80 already, engine limit
unknown per round 8), works in any GLB player/Spawn as-is, attachment row 0
pinned exactly (delta 0.0 mm all clips).

**Shared-accessor trap found:** source cape translation accessors are shared
across whole clip families (all walk-family clips share one accessor set;
idle family incl. stances shares another). In-place payload edits clobber
sibling clips — first bake lost the walk fix to campy_hunched_walk this way,
caught by `verify_gate.py`. Final GLB appends 693 de-shared accessors and
repoints only the 9 baked clips' samplers; all other clips keep original
shared data untouched.

## Colliders (measured from body mesh, bind pose)

- Capsules: thighs, shins, feet, upper arms, forearms (L/R), neck.
  Axis offset toward bind front, radius from front/back extents (p97 of
  dominant-joint body verts), capped [p50,p85] radial — back surface matches
  body/coat back. Thigh r≈0.128 offset +29mm front, shin r=0.075,
  upper arm r=0.082, forearm r≈0.072–0.075, foot r=0.077, neck r=0.065.
- Ellipsoids: Hips/Spine/Spine1/Spine2 from horizontal slice extents
  (rx 0.164–0.233, ry 0.133–0.169, rz 0.085), carried by bone delta.
- Spheres: shoulders (r≈0.082), hips (thigh r), hands (r=0.05).
- Gate margin 3mm thickness. Full measured stats per collider in spec JSON.

## Sim

XPBD/PBD particles = 11x8 cape bone grid; structural/shear/bend distance
constraints (Jacobi, stiffness 0.9/0.45/0.25), 5 substeps, gravity −3 m/s²,
velocity damping, guide input-attract per row [1,.35,.18,.1×5] (authored
cape animation = target, colliders override on contact — Maya nCloth
input-attract / UE anim-drive pattern), collision push-out with back-side
exit bias for tunneled particles, Coulomb-ish friction μ=0.55 (tangential
velocity damped, inward velocity killed), back-plane constraint (rows ≥3
may not cross the hips plane to the front), 12-frame pre-roll settle.
Then mesh-space correction iterations: skinned cape verts (morphs applied)
measured against colliders, push-out distributed to influencing cape bones,
grid+temporal smoothed — bone particles sit ~10cm from the mesh surface
(morphs/skin rotation), so sim alone cannot clear the mesh.

Root cause found: **idle guide cape tunnels through the thighs to the front**
(hem 0.41m in front of hips axis; free-cape penetration 21.6%). Back-plane
constraint + correction pulls it behind the legs (delta max 402mm is that
rescue, mean 125mm). Walk cape likewise clipped thighs/forearms (8.6%).

## Gate (cape mesh verts vs colliders, free cape = bind height <1.25m;
attachment/shoulder zone gated separately in gate.json)

| Clip | Pen% before→after | >5mm after | Max depth mm before→after | p99 after | Mean after |
|---|---|---|---|---|---|
| idle / idle_default_ik | 21.57 → 0.763 | 0.517 | 130.7 → 102.0 | 0.0 | 0.089mm |
| walk / walk_default_ik | 8.551 → 0.358 | 0.264 | 113.9 → 74.9 | 0.0 | 0.077mm |
| run | 0.324 → 0.007 | 0.0 | 29.2 → 5.7 | 0.0 | 0.0 |
| wave | 0.029 → 0.002 | 0.0 | 47.4 → 8.7 | 0.0 | 0.0 |
| talk_gesture | 0.228 → 0.0 | 0.0 | 76.6 → 0.6 | 0.0 | 0.0 |
| campy_walk | 7.775 → 0.345 | 0.273 | 113.9 → 69.2 | 0.0 | 0.078mm |
| campy_hunched_walk | 0.0 → 0.0 | 0.0 | 0.0 → 0.0 | 0.0 | 0.0 |

Verified by re-parsing the patched GLB (`verify.json` matches gate after
values on all 9 clips). Attachment row 0 delta 0.0mm; delta accel p95
1.2–16.2mm/frame² (no explosion; walk max 68mm at one frame).

## Honest residuals

- Max depth is NOT ~0 on idle/walk/campy: a few dozen hem/inner-shell verts
  per frame sit near thigh/shin capsule axes (depth 69–102mm) where bone
  deltas cannot extract them without distorting the cape; p99 depth is 0
  and mean ≤0.09mm everywhere. Pen% ≤0.76% all clips.
- Attachment/shoulder zone still inside neck/shoulder colliders by design
  (cape wraps shoulders; capsule over-approximates collar zone — round-8
  body-mesh signed-distance att pen was 0.67–1.88%). Not driven to zero;
  row 0 pinned so collar seating is unchanged from round 8.
- Grid edge stretch vs bind rest rose on idle (p95 1.87, guide 1.03) and
  walk (1.28, guide 1.01) — correction deltas vary per bone. Eye-check
  idle/walk cape surface for stretch before landing; more delta smoothing
  trades against penetration.
- Runtime JS untested in browser; ellipsoid approximated as sphere there,
  capsule axis offset ignored (margin compensates). Baked clips need no
  runtime. Do not run runtime sim on baked clips (double solve) — runtime
  mode pairs with original guide clips.
- Other clip families (stances, r5/r6/r7 variants, react_laugh) untouched;
  they keep original shared cape data. Bake them the same way if they ship.

## Spawn wiring

Swap model to `cape-jones-spawn-capecloth.glb`; clip names unchanged.
Optional live layer: `new CapeCloth(model, spec)` + `cape.update(dt)` after
`mixer.update(dt)`, only with original (unbaked) guide clips.

## Ranked next

1. Eye-check idle/walk in Spawn (cape behind legs now; check grid stretch).
2. If stretch shows: re-bake idle/walk with stronger delta smoothing +
   extra correction iterations, accept pen% ~1%.
3. Bake react_laugh + stances if they enter the Spawn actor set.
4. Browser-test runtime JS against original GLB for IK/blend poses.
