# pensive-window-v6-titlecard-fade.mp4

Actual filename: `pensive-window-v6-titlecard-fade.mp4`

Role: **OTHER CUT — cold open approved base**

Status: approved-base · 30.0s @24fps · Verdict: v6 APPROVED base; title-card fade NOT APPROVED

v6 approved base Dec19; title fade pending. Sable eye/elbow/Chowder fixes in rig source.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/cold-open-pensive-window/scene-titlecard-fade/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/cold-open-pensive-window/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/cold-open-pensive-window/scene-upgraded-v6/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/music/three-girls-dancing/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build cold-open-pensive-window`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
