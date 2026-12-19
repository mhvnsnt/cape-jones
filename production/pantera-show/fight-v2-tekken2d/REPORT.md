# Fight v2 — Jones 2D with real Tekken 7 moves vs Pantera 3D (not pushed)

Jones = approved clean-sliced 2D rig only, driven by real Tekken 7 clips
retargeted FK -> side-view segment angles (scripts/retarget.py). Pantera =
3D only, round8 classic V6 cached renders (neutral/t3_medium/t3_heavy/
t3_block/t3_light/win_a, yaw -65). Purple lot. Existing Ep1 SFX mix
(extracted from round8 mp4), no generated voice. 360f, 1280x720, 24fps.
NOT landed on GitHub (per task).

## Clips used (exact ids, file-given names only)
- stance/guard: jin stance `kmjz_kamae(DVD)` clip 127, jinrotsm.arc
- come-on taunt: jin `rotsm_393` `amkz_rp_lp(DVD)` (f+1+2, Jz_rplp00),
  src f24-44 arm-out hold (measured lead upper ~89deg, fore ~0deg) played
  slow + wrist beckon show-layer (23-bone clips have no hand-direction
  channel; same class as finger-curl rig layer). Silent, halfsmile.
  Honest note: no dedicated taunt clip in held FIGHT packs (bake excludes
  taunt/win/intro); this is a real clip hold segment, not a named taunt.
- jab: jin `rotsm_302` `ygjz_lp00(DVD)` (1, Jz_lp00F, active 10)
- cross: ste `rotsm_358` `ikbo_rp(DVD)` (2, Uk_rp00, active 12) — Steve Fox pack
- rush/body punch: pau `rotsm_321` `ikpl_rakurai(DVD)` (f+1+2, Pl_midlp,
  active 20) — Paul pack
- kick: law `rotsm_335` `amlw_rk(DVD)` (4, Lw_rk00, active 11) — Marshall Law pack
- block/guard: common bank `common_312` `Bco_gurd_hl(DVD)`
  (sGrd_AokihR18, standing high guard reaction)
- recoil mid: common `common_310` `Tco_styoro(DVD)` (sDm_Aokimid00)
- recoil head: common `common_750` `Tco_y_kaoL(DVD)` (sDm_IKAO00R)
- closing stance: asa stance `kmaa_fighting2(DVD)` clip 128, asarotsm.arc
  (Alisa = Western Heart base; borrowed read-only, no chainsaw moves,
  Western Heart moveset untouched — see registry)

Full provenance (bank file, sha256, motbin move/id, active frames) in
jones-episode-moveset-registry.json. Slots are swappable independently.

## Inventory (held banks)
Local: dncrotsm.arc + common.arc + kinrotsm.arc + decoded dnc move table
(cape-tekken-bankB-dec19); cape-jones repo banks kin/dnc/common.
Western Heart baked packs (asa/jin/pau/law/ste/bry moves+stance+
hit-reactions) — 0x64 attacks already baked via TKMovesets2; raw 0x64
applied directly crumples (known defect), baked route is the proven path.
GRE holds 57 rotsm banks + common (TEKKEN-SHOW-WAVES.md).

## Retarget / gates
FK 21-joint canonical skeleton (faces +Z, left=+X), side projection
(forward -> screen right), segment angle from straight-down drives rig
upper/fore/thigh/shin; Tekken Left(lead)->Jones R piece, Right->L piece;
root travel/lean/hips -> root_x/breath; grounding offset from rig leg FK.
Clean alpha: approved slices only, rotation only, no square crops/stretch/
invisible window (alpha_audit.json: 89 figs, max bbox-border alpha 0.068).
Facing: Pantera means -0.61..-0.90 toward Jones (round8 facing_gate run,
same GLB/yaw/clips; glbkit module swept off disk, values reused not
recomputed). Contacts measured alpha-edge gaps in checks.json:
f71 block -32px (foot into guard), f100 jab +8, f149 heavy recoil,
f204 body punch -8, f225 kick -24, f258 light recoil, f286 cross +3.
Negative = striking limb overlaps guard/arm surface, not through body
(eye-checked contact sheet).

## Known limits (named, not hidden)
- Original purple-lot plate + round6 mix were swept off disk;
  plate_reconstructed.png = median of 86 round8 frames, ghosts
  clone-stamped; center is soft where fighters stand (mostly covered).
- Jones rig is front-view pieces; Tekken side projection reads as
  wide karate stance / crossed rear arm in places — that is the source
  pose projected, not hand-tooled. Feet point/float in some source
  stance frames (grounding plants the lower foot).
- Taunt beckon wrist is a show layer on a real arm-out hold (above).

## Files
cape-jones-vs-pantera-fight-v2-tekken2d.mp4, fight-v2-contact-sheet.png,
candidate-strip.png, jones-episode-moveset-registry.json, checks.json,
alpha_audit.json, plate_reconstructed.png, scripts/{retarget,
build_fight_v2,candidate_strip}.py, src/ (fetched packs), frames/,
cache_jones/. Owner verdict pending. NOT pushed.
