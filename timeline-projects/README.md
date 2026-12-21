# Timeline Projects — ALL cuts labeled (Dec 21 13:14 CST owner order)

Read `projects.json` first. Every project named by ACTUAL filename, role labeled so nothing gets mixed up.

## OFFICIAL WORKING CUT Episode 1
`EP01-PARTIAL-scenes-V18-full.mp4` — both Cape Jones and Pantera 3D, 3D temple arena, health bars. Project: `projects/ep01-immortal-qombat/`. V19/V20 are next versions of same episode. The 2D-rig Cape vs Pantera cut (`cape-jones-vs-pantera-fight-v2-tekken2d.mp4`) is REFERENCE ONLY, not Episode 1.

## All saved projects

- `all-three-dance.mp4` — OTHER CUT — dancers golden dance [working] → `projects/all-three-dance/`
- `afrobeatz-intro-v5` — OTHER CUT — intro scene [approved] → `projects/brotherman-introduces-afrobeatz/`
- `production/2d-parking-lot/brotherman-pantera-rivalry/ proof` — OTHER CUT — Ep4/5 rivalry proof [working] → `projects/brotherman-pantera-rivalry/`
- `brotherman-this-used-to-be-me.mp4` — OTHER CUT — approved scene [approved] → `projects/brotherman-this-used-to-be-me/`
- `cape_tv_portal_transform.mp4` — OTHER CUT — TV portal piece [working] → `projects/cape-tv-portal-transform/`
- `pensive-window-v6-titlecard-fade.mp4` — OTHER CUT — cold open approved base [approved-base] → `projects/cold-open-pensive-window/`
- `production/dancers-side-stories/ tip-jar scene` — OTHER CUT — dancers side story [working] → `projects/dancers-tip-jar-case/`
- `production/dancers-side-stories/ wardrobe scene` — OTHER CUT — wardrobe/trope [working] → `projects/dancers-wardrobe-trope/`
- `dnc_bank_on_pantera_proof_v2.mp4` — OTHER CUT — dance bank proof [working] → `projects/dnc-bank-on-pantera/`
- `production/ep01-immortal-qombat/ assembly 69s` — SUPERSEDED — wrong cut, do not build on [superseded] → `projects/ep01-assembly-69s-superseded/`
- `EP01-PARTIAL-scenes-V18-full.mp4` — THE EPISODE ONE CUT — both Cape Jones and Pantera 3D, 3D temple arena, health bars [working] → `projects/ep01-immortal-qombat/`
- `EP01-v17-full.mp4` — EPISODE ONE CUT — earlier version, no VO [superseded-by-v18] → `projects/ep01-v17/`
- `landing-v19/ EP01 v19 full mp4 parts` — EPISODE ONE CUT — next version of THE episode [draft] → `projects/ep01-v19-working/`
- `landing-v20/ EP01 v20 full mp4 parts` — EPISODE ONE CUT — latest version of THE episode [draft] → `projects/ep01-v20/`
- `cape-jones-vs-pantera-fight-v2-tekken2d.mp4` — REFERENCE ONLY — 2D-rig Cape vs Pantera, NOT Episode 1 [reference] → `projects/fight-v2-tekken2d-reference/`
- `jerome-meets-afrobeatz-v1.mp4` — OTHER CUT — scene [working] → `projects/jerome-meets-afrobeatz-v1/`
- `pantera-vs-cape-fight-round8.mp4` — OTHER CUT — round8 fight proof [working] → `projects/pantera-vs-cape-fight-round8/`
- `sunset-punch-improved-20261220/ mp4` — OTHER CUT — standalone short / Ep3-4 anchor undecided [working] → `projects/sunset-punch-improved/`

## Full editors in every timeline.blend
- EDIT: Blender VSE timeline strips/markers/channels
- RIG-LINKS: rigs referenced to repo homes, edit rig there
- PRODUCTION-LAYERS: picture/rigs/production/post/audio layer map with repo_paths
- POST-PRODUCTION: compositor grade/glow/vignette nodes
- project.json: source of truth (strips/layers/rigs/markers/actual_filename/role)

Edit base specific: change project.json or rig/production/post at its repo home, `tools/timeline_projects.py validate`, `build <slug>`, land. No hand-tooling, no copy-paste, no 'no access to timeline/layering'. Media referenced not packed; relink from repo_path.
