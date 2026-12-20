# Wire All Tools — 2026-12-20 (Mars: pull it in, wire it up, actually running, get it ALL into main)

Quality rule: optimized highest-quality routes, never fast-shortcut, never lower lighting/VFX/occlusion/ambient/rig quality, never drop gates.

| Tool | Version | Ran here? | Cape Jones test | In repo / restore |
|---|---|---|---|---|
| Tahoma2D | 1.6.3 | YES, tcomposer render | .tnz 12 cols/13 levels, 36f dance MP4, mouth substitution | Scene/scripts/MP4 in repo; AppImage 167M NOT in repo — pinned restore script |
| OpenToonz | 1.4.0 Morevna (official 1.8 no Linux asset) | YES, same .tnz frames 1-12, pixel diff 0.038 vs Tahoma | render/opentoonz | Scripts in repo; AppImage 115M NOT in repo — pinned restore |
| Blender | 5.2.3 / 4.5.3 | YES | cut-out test prior + full-quality preset verified Cycles/Eevee | Preset/scripts in repo; Blender binary NOT in repo — pinned restore |
| COA Tools 2 | master a7f2634 cloned | NOT loaded — security flag, needs Mars explicit yes | owed | Clone NOT in repo; pinned commit in restore script |
| Cape Jones Toon (ours) | own_version | YES exit 0, 19 nodes | 24f movement MP4 | In repo |
| Synfig | 1.5.5 | YES headless | .sif 11 layers, 12f MP4 | Scene/MP4 in repo; AppImage 115M restore script |
| Krita | 5.3.5 | YES Xvfb plugin | .kra + 12f MP4 | .kra/MP4 in repo; AppImage 364M restore script (local copy still owed) |
| Pencil2D | 0.7.2 | YES | .pclx 11 layers x12, MP4 | In repo; AppImage 60M restore script |
| Friction | 1.0.0 | GUI yes, no CLI render exists | import-assets + GUI proof | Assets in repo; binary restore script |
| Glaxnimate | 0.6.0 | YES CLI | Lottie + MP4 + frames | In repo; binary restore |
| Godot Skeleton2D | 4.8 | YES | Skeleton2D 11 Bone2D, MP4/GIF | Project in repo; binary restore |
| Rigby2D | 0.6.2 | binary bus-error 135 | Spine JSON + atlas + preview | JSON in repo; binary restore |
| DragonBones | Pro 5.6.3 / runtime MIT | no Linux editor | ske/tex JSON + preview | JSON in repo |
| Wick Editor | 1.19.0 | no, download quota-cut; web owed | import-assets ready | Assets in repo; browser step owed |
| Brinimate | web-only | no, browser owed | Lottie import ready | Import file in repo; browser step owed |
| GDevelop | 5.6.289 | YES headless CLI, HTML5 assembled (exporter stalled) | game.json 1920x1080 lighting layer, HTML5 export | Project in repo; AppImage 190M restore script, squashfs NOT in repo |
| Unreal Engine | UE5.9 route | NO — needs 32GB/RTX2080/130GB, VM 7.8GB/no GPU/37GB | pinned setup script, preflight gates, no fake render | Script/doc in repo |
| Kaggle GPU | free T4x2 route | notebook ready, no run claimed | Blender GPU notebook full quality | Notebook + delegation doc in repo; browser run owed |
| In-engine rendering | preset 100% | verified Blender Cycles 512/OIDN/AgX + Eevee TAA128/GTAO/SSR | preset doc + python | In repo |

Large binaries are NOT in this repo (GitHub Contents limit ~36-50MB). restore-tools.sh re-downloads exact pinned versions with checksums where recorded in sub-reports. TerraBox upload of large binaries still owed if Mars wants them there instead of re-download.

Browser steps owed for parent: Wick editor, Brinimate editor, Kaggle GPU notebook run (fmmg.mars@gmail.com, quota check first, free only), GDevelop HTML5 playtest.
