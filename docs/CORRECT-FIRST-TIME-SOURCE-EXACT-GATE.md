# Correct First Time / Source-Exact Gate

Owner law, 2026-12-19 13:02 CST (dnc Pantera proof: arms sticking up instead
of down at his side, glitching): pull in and wire up the skeleton, rig and
posing from source so it is right the first time. No broken exporter, no
hand-tooling over source. Correcting agents repeatedly wastes tokens.

## The gate (every bake / retarget / rig, before anything is shown)

1. Source FK is truth. Compute source joint world positions/directions from
   the source skeleton + clip first; know where hands/feet/head actually are.
2. Facing and axis conversion proven, not assumed. Source faces +Z, Pantera
   faces -Z: the missing 180-degree facing conversion is what flipped the
   dnc arms up. Check rest world directions of both rigs before transfer.
3. Transfer is world-orientation delta from source:
   `R_des_world = F @ G_source_world @ F^-1 @ R_rest_world`.
   No Blender bone-frame round-trip in the bake path; Blender is a viewer.
4. Measured gate, fail loud, fix internally, never show a failing proof:
   - every mapped bone world direction vs source direction (excess over
     rest-pose anatomical difference) < 2 degrees;
   - hands below shoulders wherever source has them below (scaled);
   - feet grounded, facing gate, no crumple/twist/fold.
5. Self-audit empty by eye-check of assembled character performing, then show.

## dnc fix record

- Old proof `dnc_bank_on_pantera_proof.mp4`: arms up, defect confirmed.
- Root cause: no facing conversion + Blender bone-frame bake path.
- Fix: `dnc_source_exact_retarget.py`, pure glTF space, gate above.
- Result: direction excess 0.0 deg on all 3 clips (kamae stance, direct,
  intro); hand-below checks 240/240, 169/169, 180/180.
- Proof: `dnc_bank_on_pantera_proof_v2.mp4`, GLB `pantera_dnc_bank_proof_v2.glb`
  (Pantera classic V6 + dnc_kamae_stance / dnc_direct / dnc_intro).
