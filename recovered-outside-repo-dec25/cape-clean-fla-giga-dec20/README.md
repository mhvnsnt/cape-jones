# Clean FLA pieces, all angles, Giga study — Dec 20 2026

Owner order Dec 20 23:33 CST: clean FLA pieces from all angles, labeled,
scaled correctly, Grease Pencil overlays, Gumball / Smiling Friends /
Foster's level rigs, study the GigaLeak files, report findings, no shortcuts.

Status: NOT APPROVED pending owner verdict. Approved fronts/rigs unchanged.

## What is built

- 8 characters x 40 spherical cells = 320/320 cells
  (Cape Jones white-eyes default, BROTHERMAN, Velvet default original,
  Roxie + Sable spy-catsuit swap cells — default-attire cells still owed,
  AfroBeatz chain-on, Jerome, Pantera-2D classic purple design approved;
  3D Pantera remains show default).
- 15 anatomical pieces per cell + cloth/hair remainder
  (cape_cloth_remainder for Cape Jones): head, torso, pelvis,
  upper_arm/forearm/hand L+R, thigh/shin/foot L+R.
- Every piece labeled `pieces/<char>/cellNN-<pitch>-<yaw>/<char>_cellNN-..._<piece>.png`
  with layman cell names (cell17 = level front, cell01 = top-down front,
  cell40 = bottom-up front-left corner). Registry: `registry.json`.
- Canonical scale: height 1400 / baseline 1460 similarity only, factor in builder.
- GP color overlay per cell in `gp-overlays/<char>/`:
  outline cyan, inner linework magenta, shadow blue, highlight orange,
  bones red, joints yellow, face lime.
- Proof: `proof/<char>-exploded-level-front.jpg`, `proof/<char>-gp-level-row.jpg`.

## Method (no segmentation shortcut)

Whole-figure cell -> measured DWPose landmarks (landed registry pivots;
Roxie/Sable fresh DWPose lightweight) -> rounded capsule socket pieces
extended past joints so neighbours overlap, underlap hidden by z-order
(near arm above head above far arm; cape top layer on back angles).
Cut edges are round socket caps or the figure's own ink silhouette.
NO voronoi/triangle partition, NO band slices, NO square crops,
border alpha 0, union coverage >= 0.9975 every cell.

Honest defects: socket pieces carry generous underlap (torso/pelvis/thigh
overlap is large by design, hidden in assembly); remainder piece can be
disconnected cloth/hair bits; Roxie/Sable default attire cells owed
(catsuit swap built, never presented as default); generated exploded
sheets per angle still owed as the artist-clean source upgrade.

## Giga study findings (full: study/GIGA-STUDY-FINDINGS.md)

Study-only: technique/layer structure/naming only, never art/names/logos.

1. Gumball PDFs held are NOT rig manuals: Bible = pitch, Guide =
   licensing/style, palettes = print colour. The one production doc is
   the comp guide: exposure halfway to plate, ambient-colour tint,
   rim-light rules, feet-gradient caution, ambient cast shadows,
   "characters always look the same" gate, no cardboard flattening.
2. Foster's Frankie .fla naming taxonomy is readable in UTF-16:
   stock `st-<character>-<view>-<part>-NNN` vs scene-coded symbols;
   five drawn views (fv/34/sv/34bv/bv), each its own part set cut from a
   dated turnaround; joint segmentation (upper/forearm/hand, top/low
   leg); numbered hand + mouth libraries; emotion baked into comps;
   front/back occlusion pairs; line/colour/fill separate; masked pupils.
3. Chowder: locked pattern-fill, character as moving matte.
4. Smiling Friends: no repo/material held, nothing claimed.
5. Gumball S2 rigs zip (686 MB) and 43.52 GB archive not downloaded;
   asset listing verified only.

Method rules applied here: turnaround-first at locked scale, drawn views
per angle, full piece naming, joint segmentation + libraries, comps as
swap points, front/back sandwich, line/colour/fill separation.
