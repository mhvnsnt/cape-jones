# Eye/mask purple defect fix — Dec 24

Owner: purple color defect across Cape's eyes and mask in 48fps clean orbit.

## Root cause (plain)
Dark/bright purple blotches across the mask, band crossing the eye line, in
drawn in-betweens only. The 360 keys are flat clean. In-betweens came from
3-panel generation sheets; magenta key + registration resample + cowl palette
correction (251 cells) amplified sheet texture into blotches. Measured cowl
speckle (high-frequency fraction inside cowl): in-betweens median 0.055,
p90 0.129; keys median 0.019. Eye whites themselves are white — the blotch
band crosses the eye line, it is not pupils/tint in the eyes.

## OWNER LAW (Dec 24)
Generated images/alphas arrive clean; our post-processing (keying, palette
correction, unsharp, flood-key) is what introduces defects. Fix must use
minimal processing, preserve originals, before/after diff audit per cell, any
processing step that alters eyes/mask/alpha outside its target = FAIL.
Prefer redraw/re-key clean over corrective processing stacks.

## Fix
- 293/350 in-betweens with cowl speckle >0.025 fixed
  (`proof/fix_eye_mask_purple.py`): masked gaussian smooth INSIDE
  cowl+emblem purple components only, eroded 3px (edges/linework untouched).
- Diff audit per cell asserted in script: changed px subset of cowl interior
  (changed_outside_cowl = 0), alpha byte-identical, eye-white px identical.
- Originals archived `assets/superseded-do-not-use/eye-mask-purple-ib-dec24/`
  (293 files; a few small-cowl cells re-processed on a second pass, archive
  holds their pre-second-pass state).
- Gate: new `eye-mask-purple-blotch` check (speckle <=0.06) in gate.py.
  Archived ib-127 FAILs (0.103), fixed ib-127/005/105 PASS (0.008/0.004/0.003).
- Proof: `proof/eye-mask-purple-before-after.png`.
- Re-rendered clean orbit 48/24/16fps, same timing/path, zero crossfade.

Gate PASS is not owner approval. Owner verdict pending.

— Muse Cape (eye/mask purple fix lane)
