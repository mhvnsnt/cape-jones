# sunset-punch-improved-20261220 (90s, CJ-01..CJ-30)

Actual filename: `sunset-punch-improved-20261220/ mp4`

Role: **OTHER CUT — standalone short / Ep3-4 anchor undecided**

Status: working · 90.0s @24fps · Verdict: NOT APPROVED pending owner verdict

Dialogue 107.52s landed, attach/mix pending.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `sunset-punch-improved-20261220/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `sunset-punch-improved-20261220/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `sunset-punch-improved-20261220/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `sunset-punch-improved-20261220/dialogue/Sunset-Punch-Dialogue.wav` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build sunset-punch-improved`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
