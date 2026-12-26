# Side Rig — Belt Measure/Match + Head No-Pupils (Dec 25, verdict owed, NOT baked)

Owner: waist still not scaled/matched — measure belt on torso, measure belt
on waist, match them, pelvis placed correctly. Arm back in posed sheet is
pose swing; neutral pose now shown too. Head form had pupils; default is
no pupils.

## Belt measurements (rendered canvas px)
- Torso belt: src x79–298 (w220), y493–584 (h91); scale 360/588 →
  **134.7 × 55.7**, canvas x374–508, y548–604.
- Pelvis belt: src x44–271 (w228), y~5–90 slanted (h~80);
  old scale 160/321 → 113.6 × 39.9 (too small, offset — the defect).
- Fix: pelvis scale = 134.7/228 = 0.5908 → target_h 160→**190**,
  belt rendered **135.0 × 47.3**, width match within **0.3px**.
  Height differs by source proportion; uniform scale kept, no distortion.
- Placement: waist pivot (400,588)→**(428,549)** so pelvis belt left/right
  edges align exactly under torso belt (x374–508), belt tops coincident
  flush — no double-belt tab, no lordosis gap, pelvis visible below belt.

## Head / eye
- Pupil wedge interior removed only, outline preserved.
- Eye now **all-white, no pupils** (default 90% rule).
- **No pupil variant made.**

## Proof
- proof/side-rig-aligned/neutral-pose.jpg (all angles zero)
- proof/side-rig-aligned/closeup-belt.jpg (clean)
- proof/side-rig-aligned/closeup-belt-measured.jpg (measurement sheet)
- proof/side-rig-aligned/closeup-head.jpg
- proof/side-rig-aligned/walk.mp4 (72f walk, exact frames, no crossfade)
- Original forearms unchanged; redrawn remain alternate unused skinny forearm.

Gate: band-slice-ban PASS, unused-blocklist PASS (5,705), clean-alpha PASS
on head/pelvis/torso; source-is-master FAIL is declaration-format only
(no .gate.json sidecars on side pieces — not falsified to pass).
Gate PASS ≠ owner approval. Verdict owed, not baked.

— Muse Cape (belt match lane)
