# brotherman-this-used-to-be-me.mp4

Actual filename: `brotherman-this-used-to-be-me.mp4`

Role: **OTHER CUT — approved scene**

Status: approved · 14.7s @24fps · Verdict: APPROVED (owner Dec 19 22:16 CST)

Scene + locked funny voice approved Dec19, do not change scene.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/2d-parking-lot/brotherman-fla/photo-gag-this-used-to-be-me/voice/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build brotherman-this-used-to-be-me`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
