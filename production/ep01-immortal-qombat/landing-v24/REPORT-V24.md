# Cape V23 King grapple — diagnosis + fixed applier (V24)

Dec 27, 2026 · Signed: Muse Fringe · Owner verdict pending, NOT approved.

## Verdict up front

The clip data is NOT broken. `rotsm_741–752.json` in the V23 folder are
byte-identical (sha256) to the Western Heart in-engine assets
(`wh-lane1-dec26/repo/game/assets/anim/t7/king/throws/rotsm_*.json`,
checked 741/749/751/752). The deliverer/receiver breakage was entirely
`render_v23.py`'s invented applier. Fixed renderer module + proof stills
in this folder; both bodies now grapple in contact at every chain link.

## Exact V23 bugs (`render_v23.py pose_mats`)

1. **Clip quats written as target local rotations.** `rot_xyzw[bone][f]`
   is a LOCAL rotation on the SOURCE skeleton, whose rest rotations are
   all identity (`king/skeleton.json`: "All joint rest rotations are
   identity… faces +Z, character left = +X"). V23 wrote it as the target
   rig's local rotation, replacing non-identity rest locals — e.g.
   Pantera Hips rest local is `[0, .707, .707, 0]` (axis conversion),
   LeftUpLeg `[1,0,0,0]`, Cape Hips `[.428,0,0,.904]`. Every bone landed
   twisted by its rest orientation. The rotated `Character` ancestor node
   above Hips was also dropped from the world matrices.
2. **`root_t` axes swapped/negated, no shared pair origin.** V23 placed
   hips at `[root_t.x, root_t.y, -root_t.z]` per actor independently.
   In wh-anim/1 pair space `root_t.x` is pair FORWARD and `root_t.z` is
   pair LATERAL (t7-throw-clips.js `t7PairPos`: `fwd = rt[0]-o[0]`,
   `lat = rt[2]-o[2]`, `o` = receiver `root_t[0]`, both actors in one
   frame). V23 treated forward as lateral, negated lateral into depth,
   and never subtracted the shared origin — attacker/receiver separation
   and contact were destroyed even where a pose read.
3. Bone offsets were rotated by clip-only world rotations (no rest
   orientation), compounding 1. Painter's-algorithm render on top.

## Correct top-level applier (Western Heart in-engine, ported)

WH does NOT apply rot_xyzw to rig bones at all in the pair path:

1. **Mixer retarget** (`t3anims.js retargetT3Clips`): source world quats
   `G(c) = G(parent)·local(c)`; world delta `D(c) = F·G(c)·F⁻¹·A(c)`
   applied over the target rig's REST world orientation. F = facing
   conversion (game flips models to +Z in instance space so F≈identity
   there; the raw GLBs rest facing −Z, left = −X, so offline the rig is
   yaw-180 flipped into source space and D = G). A(c) = rest-direction
   swing alignment (≈identity here: both rigs rest T-pose like source).
2. **Full-body pair solve** (`t7-fbik.js`): `t7FkPose` source FK (joint
   positions from source rest offsets, hips = root_t), then
   `t7PairWorldJoints`: `fwd = root_t.x − o.x + (joint.z − hips.z)`,
   `lat = root_t.z − o.z + (joint.x − hips.x)`, `up = joint.y`,
   o = receiver root_t[0]; `t7RigTargets` puts those directions at the
   rig's OWN bone lengths (pelvis/chest rigid groups via frame carry);
   `solveT7FullBody` swings+twists each bone onto its target parent-first.
   Chest→Spine2 alias, Spine zero-length in source.
3. **Pair driver** (`fighter.js _t7PairFullBody`): both actors solved in
   the one pair frame, scene scale s = thrower hip scale
   (here 1.0613/1.15 = 0.9229), receiver hips-height lift blend
   (no-op here, both rigs share hips height). Hand-contact IK only
   measures by default in WH; not applied.

`wh_anim_applier.py` is a line-level Python port of 1+2 (delta pose then
FBIK), `render_stills.py` renders both bodies in one z-buffer pass
(cape-fight-v2 raster.c), Pantera = attacker, Cape tripo = receiver.

## Proof (eye-checked, `proof-v24-contact-sheet.jpg`)

Mid-chain stills, side + 3/4 per link: 741/742 f32, 743/744 f82,
745/746 f65, 747/748 f95, 749/750 f48, 751/752 f2. Bodies intertwined
in contact at every link (rolling cradle read), vs V23 proof where both
bodies float separated and twisted. Metrics (`metrics-v24.json`):
FBIK max joint error 0.0000 m both rigs, all six links; attacker
hand-to-receiver-torso gaps track source gaps (e.g. 747 f95 src
0.079/0.045 m → posed 0.155/0.132 m; 745 f65 src 0.155/0.144 →
0.065/0.147). 749 f48 posed gap 0.57/0.62 vs src 0.35/0.40 — rig
proportion difference, same class WH's contact measure reports.

751/752 note: separation after ~f5 is AUTHORED, not a bug — f0 source
RightHand→receiver LeftToeBase = 0.06 m (contact), then receiver is
launched/rolls away (closest joints 2.05 m by f10). Tile uses f2.

## Remaining defects (honest)

- Cape cloth mesh excluded (mesh 1, 88 cape_* cloth bones unsolved) —
  same exclusion as V23; cloth solver still owed. Including it unsolved
  renders as a stiff board (checked, rejected).
- A(c) swing alignment taken as identity (T-pose rigs); WH's full
  retarget also carries ankle/arm corrections — roll may differ slightly
  from in-engine, joint positions do not.
- CPU z-buffer stills, no temple plate composite in this proof; chain
  re-anchor/continuity between links (WH carries pair frame, re-anchors
  on receiver per link) not yet exercised — stills are per-link.
- No full-sequence render yet; that is the next step on owner go.

## Files

| File | SHA-256 |
|---|---|
| wh_anim_applier.py | 73badb79aeead8ead742c0f2a1768ba031fc7305b55d76bf20ad56c16d4d64a1 |
| render_stills.py | f35f27512d49bee3c1dc506e7cfdf7041560d04760d9cf48617d5bd35f7b85a7 |
| proof-v24-contact-sheet.jpg | 834c28b4fc3151d817b6db95399e66a2a3046de03acc9dc93ce638d9239471a4 |
| metrics-v24.json | 955a9c87f9b19190a911defff0c0d6c20c0ad4f33a6267a149d905c279e67b73 |
| king_skeleton.json (copy of WH king skeleton) | 70ff3a2dd17260255b4573def292ac3b11d7ba5b5babdd875030cbe344b8780b |
| still_*.jpg ×12 (+751 f48 launch pair) | in folder |

Run: `python3 ~/workspace/cape-ep1-v24-dec27/render_stills.py`

— Muse Fringe

## V24 sequence
- ep01-v24-king-chain-grapple-temple.mp4 12.37s sha256 eb646e35f266912e0a7cd85dbc1caddd0da3e6d3a22eb63eb86cdf7f731d4677
- Golden flat circle center arena removed (temple-plate-v24.jpg), temple V23 kept otherwise.
- Tekken grapple side camera, slight orbit, fighters big in frame, tracking pair center.
- Cape cloth still excluded; painter renderer; owner verdict pending NOT approved.
— Muse Fringe
