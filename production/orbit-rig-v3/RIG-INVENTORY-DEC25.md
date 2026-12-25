# Cape Jones — Approved Already-Made Rig Inventory (2026-12-25)

Owner order: check ALL approved already-made Cape Jones rigs before building
anything new. No new rig building in this lane. Method yardstick:
`GOLDEN-RIG-METHOD-LAW.md` (main `c951e6b5`). Gate PASS ≠ owner approval;
approval below cites evidence, not inference.

## Table

| Rig / system | Path (repo `production/orbit-rig-v3/` unless noted) | Angle | Pieces | Approval evidence | Gate | Complete vs golden law / missing |
|---|---|---|---|---|---|---|
| Front rig pieces | `assets/pieces-front/` | front y0 p0 | 12 PNG + `body-pivots.json` (cape, head, torso, pelvis, upper_arm/forearm_hand L/R, thigh/shin_boot L/R) | Front likeness approved (README/WHERE-IS-EVERYTHING); base-40 approved 2026-12-22 | gate.py | Exists — reuse, do not rebuild. Slice-masked: rotation exposes torso chunks; limb-isolated + caps owed |
| Front masked pieces | `assets/pieces-front-masked/` | front | 11 | part of front system, no separate verdict found | gate | FaceMask clip variant; same slice-mask limit |
| Limb-isolated + caps | `assets/pieces-limb-isolated/` | front | 13 (elbow cap 56px, hip 58, knee 49) | built Dec 22, verdict owed | gate | Front only; per-direction owed, cap seam at extreme bend |
| Direction pieces | `assets/pieces-back/` 12, `pieces-side-left/right/` 8+8, `pieces-3q-*/` 12×4 | 7 directions | 76 total | source pack NOT APPROVED pending verdict (README) | gate | Pieces exist all 8 directions w/ front; verdict + occluded completion owed |
| Direction figures | `assets/directions/` | 8 directions | 8 full figures | front likeness approved; pack pending | gate | Reference figures, not piece rigs |
| Head 360 pieces | `assets/pieces-head-360/`, `assets/head360/` | head turn | 9 + 9 | no separate verdict found | gate | Head-turn set; per-angle expressions owed |
| Drawn pieces 8-dir | `assets/drawn-pieces-8dir/` | 8 directions | 162 files | recent lane, verdict owed | gate | Drawn-separate attempt; audit vs golden law owed before reuse |
| Drawn pieces front (Dec 25) | `assets/drawn-pieces-front/` | front | 61 files / 14 symbols | NOT approved; likeness below approved front (IoU 0.775) | square-cut PASS 14/14 | Duplicate of existing front rig — owner flagged; do not roll out |
| Expression banks | `assets/banks/` | front placement | 203 files: eyes 37, mouths 144, brows 16 + hands/cape in bank.json | Eyes bank owner-APPROVED 2026-12-22; lip v2 standard APPROVED; mouth bank final VERDICT owed | gate pink/pupil/flat-fill | Per-angle expression pieces owed (front-placement only) |
| FLA pieces (source) | `assets/fla-pieces/` cape/eyes/hands/mouths/visemes | front | 76 | clean FLA-derived source pieces | gate | Source library; some pre-bank duplicates |
| Expressions / libraries | `assets/expressions/` 99, `assets/libraries/` 49, `assets/tricks/` 79, `libraries-extremes/` 6 | front/various | 233 | tricks/cycles built Dec 22, verdict owed generally | gate | Cape cycle 12f, hands 28, tricks 76; depth/polish owed |
| Puppet v8 banks | `assets/puppet-v8/` eyes-brows/hands-cape/mouths-a/b | front | 229 | not approved pending verdict | gate | Bank depth source; overlaps banks/ |
| Master workspace | `master/rig.json` + `master/comp/` | all | rig.json: law/structure/masters/placement/pivots/layering/nested_tree/labels/piece_dirs/cells/exports | master workspace landed `a81bad2`; frozen hashed masters | gate source=master | Single editable source exists; FLA pivots permanent owed |
| Master FLA/XFL | `master/fla/cape-jones-master.fla` (2.27MB) + XFL LIBRARY 221 media + 12 body + 3 head + 1 cape | front+7dir embedded | 239 entries, eyes37/mouths144/brows16 labelled | built Dec 22, verdict owed | gate | NOT opened/verified in Adobe Animate — owed |
| Interactive rig | `index.html` + `assets/puppet/` puppet.json/js, ik.js, cape-deformer.js, cycles.js, lipsync.js | orbit + front | nested tree, label picker, IK/FK, cape deformer, cycles idle24/walk16/fight16/cape12, lip-sync map | systems built Dec 22, verdict owed | node-verified IK | Animator controls/cycles/lip-sync not proven in production shot |
| Godot rig | `godot/` project.godot, main.tscn, ik_cape.gd, orbit_face.gd, proof/ | orbit | headless run PASS Dec 22 | verdict owed | headless PASS | Orbit art procedural placeholder; master-piece sprites owed |
| Pivots | `assets/pivots/cape-jones-pivots.json`, `PIVOT-GRID-STANDARD.md` | 8 directions × 15 joints | front measured diff 0.0, others template-derived labelled | standard landed `df76090` | gate | All-360 measured pivots owed |
| Angle reference | 360 keys + 359 raw in-betweens, `proof/drone-orbit-360-raw-48fps.mp4` | full sphere | 719 drawn | Owner 👍 approved 48fps raw 2026-12-25; locked base | gate 4,669 PASS, blocklist 5,531 | Reference/extremes per golden law §8; never cut pieces from keys |
| Deleted partition | — | — | 4,944 files deleted main `f80dc268` | owner-rejected square cuts | blocklist | UNUSED, never reuse |

## Counts

- Rig systems inventoried: **19** rows above.
- Approved/locked: front likeness + base-40, eyes bank, lip standard,
  360+359 angle set + 48fps orbit.
- Exists but verdict owed: direction pieces, FLA master, puppet systems,
  Godot, tricks/cycles/libraries, drawn-pieces-8dir.
- Duplicate/unapproved: drawn-pieces-front Dec 25 (existing front rig
  already covers angle).
- Checklist state at inventory: 26 DONE / 23 OWED / 5 VERDICT (some
  checklist rows predate 360 completion; recount owed in complete-rig lane).

## Missing vs golden law (only genuinely missing work)

1. Drawn occluded-completion piece set verified per angle (existing pieces
   are slice-masked in places).
2. Per-angle expression pieces.
3. FLA/XFL opened + verified in Adobe Animate; permanent FLA pivots.
4. Animator controls/cycles/lip-sync/hand-depth/cape/comp proven in
   production shot.
5. Godot master-piece sprites (replace procedural placeholder).
6. Owner verdicts: mouth bank final, direction pack, FLA, puppet systems.

Reuse-first: front rig, banks, master rig.json, FLA, puppet systems already
exist. Build only the missing list; no duplicate rig.

— Muse Cape (rig inventory lane)
