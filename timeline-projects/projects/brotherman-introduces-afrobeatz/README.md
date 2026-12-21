# afrobeatz-intro-v5 (production/scenes/afrobeatz-intro-v5/)

Actual filename: `afrobeatz-intro-v5`

Role: **OTHER CUT — intro scene**

Status: approved · 15.92s @24fps · Verdict: APPROVED (owner Dec 20 12:56 CST)

Intro v5 approved Dec20 12:56.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/scenes/afrobeatz-intro-v5/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/scenes/afrobeatz-intro-v5/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/scenes/afrobeatz-intro-v5/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/music/took-all-my-hoes/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build brotherman-introduces-afrobeatz`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
