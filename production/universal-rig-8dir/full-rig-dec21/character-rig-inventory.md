# Cape Jones character full-rig inventory — Dec 21, 2026

NOT APPROVED packs pending owner verdict unless studio index says APPROVED. Missing named, not faked.

Totals: cells 320/320, clean-FLA pieces 5108/5120, clean-alpha pieces 4817, GP overlays 320/320.

| Character | Cells | FLA pieces /640 | Clean-alpha | GP overlays /40 | Owed / defects |
|---|---|---|---|---|---|
| BROTHERMAN | 40/40 | 640 (owed 0) | 600 (owed 0) | 40 | FLA/alpha complete 40/40; bandana missing some level source cells (clean-alpha README) |
| Cape Jones (white-eyes default) | 40/40 | 639 (owed 1) | 625 (owed 15) | 40 | White-eyes default: clean-alpha pupil_px_removed=11124; default-attire-fix 40/40 white-eye cells (29->0 pupil-dark px), NOT APPROVED; FLA cell05-top-down-back 15/16 (cape_cloth_remainder absent); clean-alpha owed 15 pieces (hand/forearm/thigh/pelvis gaps), cape piece 40/40; Pupils expression variant only: ~/workspace/cape-jones-nopupils-rig-dec20/pupils-approved/ (2 files) + directions-nopupils 8, pieces-nopupils 88 |
| Velvet | 40/40 | 640 (owed 0) | 593 (owed 7) | 40 | Default original yellow cheetah one-piece 40/40 verified (default-attire-fix); clean-alpha owed 7 pelvis pieces |
| Roxie | 40/40 | 639 (owed 1) | 599 (owed 1) | 40 | FLA/alpha cells are spy-catsuit SWAP, not default; default attire only 1/40, 39/40 OWED (default-attire-fix); FLA cell17-level-front 15/16; clean-alpha owed 1 hand_L |
| Sable | 40/40 | 630 (owed 10) | 600 (owed 0) | 40 | FLA/alpha cells are spy-catsuit SWAP, not default; default attire only 1/40, 39/40 OWED (default-attire-fix); FLA cell17-level-front only 6/16 pieces (10 missing) though clean-alpha 600/600; Chowder pattern baked in source, screen-space separation owed |
| AfroBeatz | 40/40 | 640 (owed 0) | 600 (owed 0) | 40 | Chain-on cells; face v5 approved perfect / rig v7 approved (studio index, repo paths, media not in checked local packs) |
| Jerome | 40/40 | 640 (owed 0) | 600 (owed 0) | 40 | Studio index: rig v3 NOT APPROVED; grill visibility defect in source cells |
| Pantera-2D | 40/40 | 640 (owed 0) | 600 (owed 0) | 40 | Classic purple 2D design; 3D Pantera remains show default (2D is swap/reference, Ep1 fight is 3D) |

## Paths (exact, per character pattern)
- BROTHERMAN: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/brotherman/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/brotherman/` · alpha `~/workspace/cape-clean-alpha-dec20/brotherman/pieces/` + `fla-registry.json`
- Cape Jones (white-eyes default): FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/cape-jones/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/cape-jones/` · alpha `~/workspace/cape-clean-alpha-dec20/cape-jones/pieces/` + `fla-registry.json`
- Velvet: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/velvet/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/velvet/` · alpha `~/workspace/cape-clean-alpha-dec20/velvet/pieces/` + `fla-registry.json`
- Roxie: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/roxie/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/roxie/` · alpha `~/workspace/cape-clean-alpha-dec20/roxie/pieces/` + `fla-registry.json`
- Sable: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/sable/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/sable/` · alpha `~/workspace/cape-clean-alpha-dec20/sable/pieces/` + `fla-registry.json`
- AfroBeatz: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/afrobeatz/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/afrobeatz/` · alpha `~/workspace/cape-clean-alpha-dec20/afrobeatz/pieces/` + `fla-registry.json`
- Jerome: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/jerome/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/jerome/` · alpha `~/workspace/cape-clean-alpha-dec20/jerome/pieces/` + `fla-registry.json`
- Pantera-2D: FLA `~/workspace/cape-clean-fla-giga-dec20/pieces/pantera-2d/` · GP `~/workspace/cape-clean-fla-giga-dec20/gp-overlays/pantera-2d/` · alpha `~/workspace/cape-clean-alpha-dec20/pantera-2d/pieces/` + `fla-registry.json`

## Swap banks — honest state
- Mouth/viseme, eye, hand, outfit banks: **OWED as files for all 8** in checked packs. Spec only: `~/workspace/cape-source-rig-room-dec21/rig-360-manifest.json` (Cape Jones only: white-eyes default, pupils expression-only, Preston Blair 12 visemes, baked hands, outfit slots/Chowder screen-space).
- Present exceptions: Cape white-eyes default 40/40 + pupils variant (`~/workspace/cape-jones-nopupils-rig-dec20/`); Roxie/Sable catsuit swap cells present but default attire 1/40 each, 39/40 owed; dancers outfit rigs APPROVED per studio index at repo `production/cold-open-pensive-window/rigs-golden/` (media not in checked local packs).
- GP: 40 overlay JPGs/character present; no per-character GP .blend except Cape `~/workspace/cape-source-rig-room-dec21/cape-rig-room-dec21.blend`.
- Head-angle: 40-cell whole-body drawing substitution present; no separate headcomp bank.

## Timeline/studio packs (references only, no character media)
- `~/workspace/cape-timeline-all-dec21/`: 66 files {'.py': 4, '.json': 19, '.md': 19, '.jpg': 2, '.blend1': 4, '.blend': 18} — none - references/project.json/timeline.blend only
- `~/workspace/cape-timeline-projects-dec21/`: 22 files {'.py': 3, '.json': 5, '.md': 5, '.jpg': 5, '.blend': 4} — none - references/project.json/timeline.blend only
- `~/workspace/cape-studio-system-dec21/`: 48 files {'.md': 34, '.json': 3, '.py': 1, '.jpg': 1, '.txt': 9} — none - references/project.json/timeline.blend only
- `~/workspace/cape-studio-dec21/`: 50 files {'.md': 35, '.py': 2, '.json': 3, '.jpg': 1, '.txt': 9} — none - references/project.json/timeline.blend only
- `~/workspace/cape-source-rig-room-dec21/`: 7 files {'.md': 2, '.json': 1, '.py': 2, '.blend': 1, '.jpg': 1} — cape-rig-room-dec21.blend + rig-360-manifest.json (Cape Jones only)

## Checked
- `~/workspace/cape-clean-fla-giga-dec20/registry.json`
- `~/workspace/cape-clean-alpha-dec20/clean-alpha-index.json`
- `~/workspace/cape-source-rig-room-dec21/rig-360-manifest.json`
- studio/timeline packs above + default-attire-fix + nopupils rig
