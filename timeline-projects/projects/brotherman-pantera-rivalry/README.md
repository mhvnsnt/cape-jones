# BROTHERMAN vs Pantera rivalry proof (Ep4/5)

Actual filename: `production/2d-parking-lot/brotherman-pantera-rivalry/ proof`

Role: **OTHER CUT — Ep4/5 rivalry proof**

Status: working · 8.0s @24fps · Verdict: NOT APPROVED pending owner verdict

2D BROTHERMAN vs 3D Pantera dimension clash.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `docs/story/BROTHERMAN-PANTERA-RIVALRY-CANON.md` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `docs/story/BROTHERMAN-PANTERA-RIVALRY-CANON.md` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/universal-rig-8dir/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `voice/voices.json` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build brotherman-pantera-rivalry`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
