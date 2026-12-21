# BROTHERMAN belt restore on gated clean build, both sides (owner Dec 20 2026 23:59 CST)

NOT APPROVED pending owner verdict.

Owner correction: belt-angles pack changed side legs/hips/butt when only
the belt was asked to change. This pack restores the gated clean build
(v8 back-of-fist, 4 gate passes) EXACTLY and changes only the belt.

## Root cause
Exact v8 pelvis piece already carries the full gold championship front
plate. It was cropped in the gated build only by layering: pelvis z28
sat under torso z30, so the tank hem covered the plate front. The
belt-angles pack replaced whole torso+pelvis pieces, which changed
hips/butt/leg openings below the belt. Wrong scope.

## Fix, no shortcuts, named defect only
- Every piece is the exact gated v8 generated FLA piece, hash-identical
  (proof/gate-belt-restore-both-sides.json). Legs, hips, butt, thighs,
  shins, boots, torso, head, arms: unchanged files, unchanged scale,
  unchanged pivots, unchanged poses.
- ONLY change: pelvis layer z28 -> z32, belt over tank hem, so the
  full championship front plate sits clean and uncropped at the side,
  proud of the stomach. No new pelvis, no new torso, no redraw.
- Both sides: side-right gated poses rest/guard/jab/guard2/flex;
  side-left is the baked vertical-axis mirror of the same exact
  assemblies (near/far swap, near hand becomes LEFT dorsal fist thumb
  hidden pinky bottom), belt front full facing left. Side-left builds
  staged and pre-render gate PASS on all 5 key poses too.
- Pre-render gate assert_gate() PASS before any frame, both directions,
  negative controls FAIL as required.

Proof: proof/belt-restore-both-sides.jpg,
proof/belt-restore-both-sides-zoom.jpg,
proof/belt-restore-side-right-poses.jpg, proof/belt-restore-zoom.jpg,
renders/brotherman-belt-restore-side-right-proof.mp4,
renders/brotherman-belt-restore-side-left-proof.mp4.
Builder build_belt_restore.py (gated builder + pelvis z only + both
sides). Supersedes belt-angles-dec20 side torso/pelvis pieces; that
pack's other angles remain reference only.
