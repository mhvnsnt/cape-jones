# Puppet systems lane B — limb caps, IK, cape deformer, FLA, comp, cycles, lip-sync

Claim: `lane-claims.json` lane `puppet-systems`. Builder: `build_puppet_systems.py`
(regenerates everything below from master/native pieces; proofs are exports only).
Gate: `python3 gate.py proof/puppet-systems-*.png --lane puppet-systems` → PASS
(sharpness lap 1183–2015, flat-fill 0, halo 0.00%, frozen masters hash ok).

## Limb-isolated pieces + joint caps — `assets/pieces-limb-isolated/` (12 + manifest)
From `pieces-front-masked` with non-limb components removed (cape wedge in
forearm_R 4045px, cape/torso slice in upper arms, pelvis slice on thighs,
side bits on torso, specks); full cape from `pieces-front/cape.png` with the
dark body-silhouette ghost subtracted (body-only silhouette union, centre
column kept behind torso/pelvis). Head = frozen master, all-white default
eyes, NO pupils. Caps are generated-drawn domes (identity-locked sheet in
`raw/`, magenta-keyed + despilled, `caps/` 8 pieces) spliced at measured top
width: elbow cap 0→56px, hip 22→58px, knee 19→49px, shoulder 55px source +
generated bicep backing (front bicep is torso-occluded sliver in source).
Draw order: child cap before parent joint ball (cap hides at rest, emerges on
bend); depths per LAYERING-LAWS. Neutral assembly alpha 584,292 vs master
605,752 (diff = removed contamination/ghost). Honest defects: cap splice seam
visible at extreme bend, thigh inner edge still straight-cut, cape grey lining
panels show under warp. Per-direction (non-front) limb isolation still owed.

## IK — `assets/puppet/ik.js` + `godot/ik_cape.gd`
Analytic two-bone IK/FK on measured pivots/bones (upperArm 185.6, forearm
250, thigh 270.2, shin 315.6px), reach clamp (no stretch), elbow-down pole
rule, signed rotation limits (L elbow −150..10, R mirrored, knee −150..10),
layering depth hook (hand-in-face 75). Node-verified: punch/hip/step reach
exact, overhead reach honestly clamped at elbow limit.

## Cape deformer — `assets/puppet/cape-deformer.js` (+ Godot mirror)
6×8 mesh, collar pinned at measured attach (180/465,300), displacement ∝ v²,
wind/billow/sway/lift/lag/Foster skew params, presets idle/walk/fight/wrap/fall,
canvas strip-warp renderer + Godot Polygon2D UV spec.

## FLA master — `master/fla/`
XFL folder `cape-jones-master/` (DOMDocument.xml, LIBRARY symbols: 02-body ×12
registered at joint pivots, 01-head eyes 37 / mouths 144 / brows 16 labelled
frames, 03-cape cycle 12f; CharacterRoot layers with depth names) +
`cape-jones-master.fla` (XFL zipped, 2.27MB, 239 entries, XML well-formed) +
`build_cape_jones.jsfl`. HONEST: not opened in Adobe Animate (no binary on VM)
— verify on first Animate open.

## Comp template — `master/comp/comp.json` + `render_comp.py`
Shadow (silhouette offset 26,34 blur 18 opacity .42), rim (edge 2px, cool,
.35), deterministic grain, vignette, color lift/gain, bg-only DOF. Comp in
post, never baked into pieces. Proof `proof/puppet-systems-comp.png`.

## Cycles + lip-sync — `cycles.json`, `assets/puppet/{cycles,lipsync}.js`
Idle 24f (breath, blink f20–21, cape lag), walk 16f (contact f0/8 depth swap,
counter-swing, knee phase lag), fight 16f (windup→strike hold, pupils
EXPRESSION ONLY on strike, hand-front-face 75, smear slot 100), cape drawn
12f + deformer presets; 12fps graphic-symbol sync sampler. Lip-sync: full
ARPAbet→bank-label map (base/small/wide, all labels verified in bank.json,
lip v2 colour already in pieces), 24fps timing (min hold 2f, MBP closure 3f,
1f anticipation, stress=intensity), example track "CAPE JONES STAND"
(`lipsync-example.json`), mouth centre (239,154).

Proofs: `proof/puppet-systems-{limb-caps,ik-cape,cycles-lipsync,comp}.png`
(+ `.gate.json` sidecars). Avoided `assets/cells354/` entirely.

— Muse Cape
