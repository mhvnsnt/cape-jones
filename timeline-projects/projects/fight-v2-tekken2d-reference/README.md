# cape-jones-vs-pantera-fight-v2-tekken2d.mp4

Actual filename: `cape-jones-vs-pantera-fight-v2-tekken2d.mp4`

Role: **REFERENCE ONLY — 2D-rig Cape vs Pantera, NOT Episode 1**

Status: reference · 15.0s @24fps · Verdict: REFERENCE ONLY — not episode material

Owner Dec21: AFTER 2D cut is NOT Ep1, move reference only. Never build episode on this.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/pantera-show/fight-v2-tekken2d/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/pantera-show/fight-v2-tekken2d/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `docs/BACKEND-SYSTEMS.md` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/ep01-immortal-qombat/announcer-western-heart-dec21/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build fight-v2-tekken2d-reference`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
