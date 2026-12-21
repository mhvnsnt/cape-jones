# EP01-v17-full.mp4

Actual filename: `EP01-v17-full.mp4`

Role: **EPISODE ONE CUT — earlier version, no VO**

Status: superseded-by-v18 · 125.0s @24fps · Verdict: NOT APPROVED pending owner verdict

Placeholder beats removed, no voice-over. Keep for comparison, build on V18/V20.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/ep01-immortal-qombat/landing-v17/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/ep01-immortal-qombat/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/ep01-immortal-qombat/timeline-dec21/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/ep01-immortal-qombat/owner-vocal-dec20/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build ep01-v17`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
