# EP01 scenes V19 (echo scream 2:02)

Actual filename: `landing-v19/ EP01 v19 full mp4 parts`

Role: **EPISODE ONE CUT — next version of THE episode**

Status: draft · 134.88s @24fps · Verdict: NOT APPROVED pending owner verdict

Echo baked; separate track/builder pinged Dec21. Swap default-voice echo master + mixed announcer here.

## Editors (full, no hand-tooling/copy-paste)
- EDIT (Blender VSE timeline: strips/markers/channels)
- RIG-LINKS (rig references to repo homes)
- PRODUCTION-LAYERS (scene/pose/camera/lighting layer map)
- POST-PRODUCTION (compositor grade/glow/vignette nodes)
- project.json (source of truth: strips/layers/rigs/markers)

## Layers
- 01 PICTURE / TIMELINE ch2: `production/ep01-immortal-qombat/landing-v19/` — EDIT scene VSE: trim/split/order strips in project.json, rebuild
- 02 RIGS ch5: `timeline-projects/projects/` — RIG-LINKS scene: each rig referenced to repo home; edit rig there, never copy into project
- 03 PRODUCTION ch6: `production/ep01-immortal-qombat/` — PRODUCTION-LAYERS scene + builder in repo_path; change scene/pose/camera at source, re-render strip
- 04 POST-PRODUCTION ch7: `production/ep01-immortal-qombat/owner-vocal-echo-dec21/` — POST-PRODUCTION scene compositor nodes (grade/glow/vignette placeholders labeled); edit node values or post builder
- 05 AUDIO ch3: `production/ep01-immortal-qombat/owner-vocal-echo-dec21/` — EDIT scene sound strips channels 3-4; vocal/announcer/music separate, ducking in builder

Open `timeline.blend`. Edit `project.json` (source of truth), validate, rebuild: `tools/timeline_projects.py build ep01-v19-working`. Rigs/media referenced by repo path; edit at repo home and every project sees it.
