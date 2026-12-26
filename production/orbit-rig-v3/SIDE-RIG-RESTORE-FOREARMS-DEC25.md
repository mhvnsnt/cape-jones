# Side Rig — Restore Forearms + Cape/Pelvis Alignment (Dec 25, verdict owed, NOT baked)

Owner correction: original forearm FLA pieces restored exact (sha256 near
988d05e1…, far b6da8298…, byte-identical to side-rig-redraw originals) and
aligned only — not redrawn. Redrawn forearms saved labelled exactly
**alternate unused skinny forearm** in
`assets/side-rig-aligned/alternates/` — not default, not in rig assembly.

Alignment fixes kept/applied:
- Separate pelvis + hip_near/hip_far round caps, clean pelvis→hip→waist.
- Cape brought closer to body, curve following back/shoulders
  (cape_top 355→392, base angle −2°).
- Pelvis+waist flush, no lordosis gap: pelvis target 160, waist (400,588),
  pelvis belt scaled/placed flush underneath torso belt, pelvis visible.
- Arms aligned shoulder→elbow→original forearm→hand, joint gap 0.0px
  over 72 walk poses (FK by construction).

Gate PASS: 16 pieces, 0 blocklisted (5,705), original forearm hashes exact,
alternate unused skinny forearm excluded from assembly/spec.
Proof: proof/side-rig-aligned/walk.mp4 (72f walk), assembled-mirror-posed.jpg,
exploded.jpg, closeup-pelvis.jpg, closeup-cape.jpg, closeup-arms.jpg.
Gate PASS ≠ owner approval. Verdict owed, not baked.

— Muse Cape (restore forearms lane)
