# Cape Ep1 V27 full fight — Muse Fringe
Dec 27 2026 · Owner verdict pending NOT approved.
ep01-v27-full-fight-temple.mp4: 21.97s, 1280x720, 659 frames @30fps,
sha256 19032fd71e970a10d8202d10c8a79ada0d3676c923cf3ea72a831d09b3eb0211.
Cape LEFT, Pantera RIGHT, facing each other whole fight. Temple plate
(temple-plate-v24), golden circle removed (plate has none). HUD: Cape
green bar left, Pantera red bar right, timer monotonic 60->43. No burned
production labels. Sequence: stance, Cape jab blocked, Pantera 1,2 hit,
Cape kick blocked, Pantera d/f+2 uppercut, Pantera kick knockdown, down,
getup, stance reset, King Rolling Death Cradle chain grapple (rotsm
741-752 pairs), ending Cape down, Pantera standing wins. Clips:
kgkb_s3_lp00, ygkg_lprp_DVD, ygvt_lk00_DVD, sukg_dhook_DVD,
common_396/750/748/324/257, stance, rotsm_741-752. Cape cloth solver
integrated in every frame (mean struct stretch 1.8% at end).

## Pantera lower-body diagnosis — why WH perfect, painter wrong
Same GLB (pantera.glb sha256 7085ce66...ab6, WH asset-config bundled).
Pantera MESH faces +Z (eyes/teeth/boot toes +Z in rest bbox) but her
template SKELETON toes point -Z and named-Left bones sit at -X, which is
the mesh's anatomical RIGHT. WH in-engine route (t3anims.js analyzeRig)
detects exactly this: anatomical sides from the mesh (swapLR), no facing
flip in +Z instance space, toe-behind-heel foot guard; then mixer
retarget A(c) swing alignment + t7-fbik FBIK. The V23-V26 painter
assumed mesh faces -Z like Cape: yaw-180 delta + no L/R swap reversed
her whole mesh front/back against her skeleton — pelvis/knees/shins/boots
turned away from opponent while joint positions were correct. Measured
stance mesh-front vs opponent: 137.9deg before, 42.1deg after (King
side-on stance diagonal, facing opponent quadrant; diag-metrics.json).
Fix in wh_anim_applier.py PANTERA_CFG: source Left/Right swapped onto
named bones, identity rest yaw. Cape mesh faces -Z (eyes -Z, cape +Z
back): yaw-180, no swap — which is why receiver Cape was always perfect.

## Models restored (V18-V22 perfect, no substitute)
Cape = cape-jones-spawn-walkmasc-capecloth-frontfix.glb, sha256
1674299887f8eb84dd81cdcac9a885766fc2049ba8d326523d9b6e76e9cf4acd — the
approved-perfect default (Dec 19) and V18 assembly model. Eye-compared
frontfix-capecloth vs round8 vs V26-used idlefix-collider
(cape-candidates-eyecompare.jpg): same body/mask/cape family, frontfix
is the improved perfected one, cape present and cloth-simulated.
Pantera = WH pantera.glb exact (above). V18 classic_V6_warpfix.glb
(sha 4ed2503f...) is not held on disk; WH pantera.glb is the same classic
body, weights differ from warpfix smoothing — named difference.
Presentation degradation V23-V26 was the painter, not the models:
per-tri flat centroid color + flipped glTF UV v (1-v) made patchy
black/white. V27 render_smooth.py restores V18-V22 presentation:
per-vertex texture color at correct glTF UV origin, smooth normals,
key/rim shading, perspective-correct C rasterizer (raster_v27.c).
Eye-compare vs V22 temple frame: eyecompare-v22-vs-v27.jpg — same white
suit/purple mask/black cape Cape, same Pantera, sides Cape LEFT /
Pantera RIGHT as V22.

## Defects named
- Painter renderer still, not in-engine/Blender; no shadows, feet float
  slightly over plate floor, plate is flat composite.
- Cape cloth: no self-collision, cape can drape over head/partner in
  getup/grapple frames; max struct stretch spike 30.7% single constraint.
- Pantera purple pants read smooth/blobby at some angles (weights).
- Strike contact closer than V26 (anchors +-0.78) but some strikes still
  land short visually; grapple bodies low in frame at chain mid.
- No audio/announcer in this proof cut.
— Muse Fringe
