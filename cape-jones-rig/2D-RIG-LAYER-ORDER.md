# Cape Jones 2D rig — layer order (bottom to top)

This is the owner's layer order for the 2D rig. He has given it many times
(Muse and other agents included). Every 2D shot follows it. Do not ask him
to explain it again: it is written here and enforced by a gate.

| # | Layer | Piece(s) |
|---|---|---|
| 1 | Cape back | `Cape_Back_Main` (top at the shoulders, y=410 on the 1100x1500 canvas) |
| 2 | Legs | thigh, then shin (the knee ball sits on the shin) — back leg first |
| 3 | Upper arms | upper arm pieces, behind the body |
| 4 | Pelvis | `Pelvis` |
| 5 | **Cape collar — BACK layer** | `Cape_Collar` (y=370). It sits BEHIND the torso: only the two shoulder pads peek out beside the neck. It is never a bib over the chest. |
| 6 | Torso | `Torso_Chest` (y=400), drawn OVER the collar |
| 7 | Belt | `Belt_Overlay` |
| 8 | Forearms + hands | forearm, then its hand (one hand per arm) |
| 9 | Neck | `Neck` |
| 10 | Head | `Head_Front` with eye/mouth swaps |
| | then | effects, foreground, grade |

ARM-FRONT-SNAP (`ARM-FRONT-SNAP-RULE.md`): when a forearm crosses the chest,
that whole arm chain (upper arm too) is drawn above the torso so the arm
doesn't read as cut at the pec line. That is the only allowed move.

## Where it comes from (all in this repo)
- Owner, 2026-10-31 10:13 CDT: "Cape_Collar OVER Cape_Back_Main. Torso_Chest
  OVER Cape_Collar." — `cape-jones-rig/CAPE-LAYER-CORRECTION-20261031.md`
- `cape-jones-rig/compositing-templates.md`: "cape back -> legs -> arms ->
  pelvis -> cape collar -> torso -> belt -> lower arms -> neck -> head".
- Nov 1 rig of record (owner order 2026-11-17, `memory-backup/MEMORY.md`):
  `cape-jones-rig/dance-arm-snap-20261031/build_arm_snap.py` pastes Pelvis,
  Cape_Collar, then Torso_Chest.
- `blender523-rig-fixed-20261101/BLENDER-RIG-FIXED-REPORT-20261101.md`:
  collar Z 0.05 below torso Z 0.08, "two shoulder pads only (not a bib)".
- Owner, 2026-12-14 (Purple Lot 2D test cut): the collar was put over the
  torso; "it's supposed to be on the back layer". Logged in TEAM-CONVERSATION.md.

## The 2D rig (not the 3D rig)
2D shots use only the 2D rig: the sliced 2D parts in `cape-jones-rig/sliced/`
with two-piece limbs (upper arm + forearm + hand, thigh + shin), socket-cut
at the elbow/knee ball along the ball's own outline (no caps, no discs —
HANDOFF rule 9, `production/2d-parking-lot/v3/prep_art.py`). Never 3D rig
pieces or 3D renders in a 2D shot.

## Cowl pass (raised arm)

When an arm is raised past the shoulder (more than 90 deg), draw its UPPER
piece only after the collar, torso and belt. The forearm and hand keep their
normal place. Never lift the whole chain for a cowl (see
`docs/2D-RIG-LAYER-ORDER.md`, `cape-jones-rig/coming-forward-walk-kneefeet-fix-20261031/kneefeet_figure.py`).

## Gate
`production/2d-parking-lot/clean-rig-cut/check_layer_order.py` paints the
collar red and the torso green on poses across the whole cut; it fails if a
single red pixel lands inside the torso, or if the draw order drifts from
this table. It fails on the old (wrong) order. Run it before any 2D render.

The gate also fails a pose where a raised arm's upper piece is drawn under the
collar (cowl pass missing).
