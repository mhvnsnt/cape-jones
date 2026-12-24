# Regression Audit — Dec 24 (owner: broken/disapproved/crops, regressing)

STOP corrective processing. RAW ALPHA LAW: raw clean alphas untouched as
made/approved; broken alphas never used; disapproved/likeness-drift UNUSED
+ hash blocklist in gate and render manifest.

## Audit: current clean-48 sequence vs approved base (360 keys, main 6844fed)
699 unique images (360 keys + 339 in-betweens), 3159 frames.
Full data: proof/regression-audit-dec24.json; sheet proof/regression-audit-dec24-sheet.png;
script proof/regression_audit_dec24.py (modifies nothing).

1. **Disapproved in render: 0 exact hashes.** All superseded files hashed
   (owner-rejected six originals, drifted cell 89, purple-square originals,
   eye-mask pre-smoothing, palette/scale rejects): none byte-identical in
   render. 11 identical-dropped + 9 missing in-betweens (12–20, 53, 54, 59,
   122, 134, 135, 137, 138, 170, 276, 324) confirmed absent — holds instead.
   BUT the *fixed/tooled descendants* of disapproved cells were in render:
   33 flood-keyed-alpha, 251 palette-corrected, 283 smoothing-changed
   in-betweens. That is the regression owner saw.
2. **Broken alpha:** rectangle/corners/semi: 0 remaining by metric (fill max
   0.758) — because alphas were tooled, which itself violates raw-alpha law.
3. **Weird crop:** 14 (edge-touch or height dev >15% vs neighbors; width
   excluded, cape varies): 9 in-betweens edge-touch (ib-061/062 t=10.5s,
   ib-235 42.7s, ib-268 48.9s, ib-280 51.0s, ib-297 54.3s, ib-313 57.3s,
   ib-322 59.0s, ib-352 64.5s), 1 key edge (y326.25 p-45, approved base,
   flagged not altered), height-dev ib-008/y120 p+82.5/ib-344/ib-355.
4. **Mask splotch:** ib speckle median 0.011 after smoothing vs keys 0.019,
   but 40 ib >0.025, worst ib-322 0.087 (t=59.0s), ib-294 0.063, ib-327
   0.057. Splotches not in source generation = processing-introduced
   (key+resample+palette+smooth stack). No smooth-fix: quarantine.

## Restore
In-betweens cannot pass raw-alpha/pixel-faithful: **all 339 QUARANTINED**.
Primary = keys-only 48fps: proof/drone-orbit-360-keys-only-48fps.mp4
(3159f, 65.8s, 360 originals exact + holds, 0 in-betweens, 0 blends,
blocklist-asserted in renderer). Clean-ib videos superseded, do not ship.

## Blocklist + gate
assets/UNUSED-BLOCKLIST.json: 735 superseded files, **712 unique hashes**,
status UNUSED. gate.py `unused-blocklist` FAILs any blocklisted hash;
render_orbit_clean.py asserts every seq file not blocklisted.
Gate verified FAIL per class: drifted 89 (blocklist), purple-square ib-006
(blocklist+rectangle+splotch), ib-322 (edge-crop+splotch 0.087).
Render contains **0 blocklisted hashes** (699/699 checked).
Gate PASS ≠ owner approval. — Muse Cape (regression audit lane)
