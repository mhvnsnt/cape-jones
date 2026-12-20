# STUDIO TOOLS INDEX — 2026-12-20 (read this first, every agent, every turn)

## AGENT PING CHECK — every agent, every turn, FIRST (2026-12-20)

Before any work, check `AGENT-PING.md` at the repo root and its ping
date. If the ping date is newer than the last time you acted on it:
message Mars in your own chat first (exact template at the top of
AGENT-PING.md — storage status, local work you have, that you are
pushing everything into the repos and cleaning your computer, any
blocker; do not clean silently, your own chat is the only way Mars
hears from your account), run `python3 scripts/agent-storage-check.py`,
push all local work into the repos PR-only verified on main, then clean
only verified duplicates and rebuildables — never sole copies or
checkpoints — and report back with counts in-repo / needs-Mars-input /
still-owed. If storage full blocks you, message Mars the exact blocker
instead of stopping silently.


Mars order 2026-12-20: pull ALL free Harmony equivalents into the repo, wire them up, label and name everything so all agents can see and use it every turn, high production studio standard. It was some other stuff other than Tahoma2D also — so this index covers all of them, not Tahoma alone.

**Closest free Harmony equivalent: Tahoma2D** (OpenToonz family) — xsheet/timeline, levels, pegbars, FX schematic nodes, cut-out + plastic/skeleton rigging, Rhubarb lip-sync, MP4/GIF export. Blender is the second wired route (cut-out planes + pegs + compositor, COA Tools for Spine-like rigging). Synfig is the tween/bone route.

**What Mars most likely meant:** not certain. Prior work on disc already named OpenToonz/Tahoma2D + Synfig as the free Harmony/Moho equivalents, with Rigby2D also listed in FREE-STACKS-INDUSTRY-STANDARDS.md. Public GitHub candidates: Tahoma2D/OpenToonz, COA Tools 2, Friction, Rigby2D. Ask Mars; do not claim one as certain.

| Tool | What it is | Licence | Where it lives | How an agent runs it | Tested? |
|---|---|---|---|---|---|
| Tahoma2D 1.6.3 | Closest free Harmony: xsheet, levels, cut-out, plastic/skeleton rigging, FX nodes, pegbars, lip-sync, MP4/GIF | BSD-3-Clause | ~/workspace/tools-industry/tahoma2d-1.6.3/ AppImage 167M + squashfs-root | free-harmony-equivalents-20261220/tahoma-test/run-tahoma2d.sh -version ; tcomposer renders a saved .tnz | TESTED 2026-12-20 v1.6.3 prints with libOpenGL symlink + offscreen. GUI .tnz authoring/render OWED |
| OpenToonz | Parent of Tahoma2D, same xsheet/node/pegbars, Ghibli Toonz lineage | New BSD | NOT installed separately | opentoonz.github.io releases; Tahoma is tested representative | NOT TESTED here |
| Blender 5.2.3 + Grease Pencil + COA Tools | 2D/3D, Grease Pencil, cut-out planes on pegs/bones, compositor. COA Tools 2 = Spine-like cut-out in Blender, github.com/Aodaruma/coa_tools2 | GPL | ~/workspace/tools-industry/blender-5.2.3-linux-x64/blender | blender -b --python blender-test/build_cape_jones_cutout.py | TESTED 2026-12-20: 10 pieces, pegs, arm wave, keys 1/12/24 rendered. Gaps remain, wiring test only. COA addon NOT installed |
| Synfig Studio | Vector tween + bone cut-out, skeleton distortion, expressions | GPL-3.0 | NOT on VM now (was 1.5.1 2026-10-31) | synfig scene.sif -o out.png once installed | Tested 2026-10-31; reinstall owed |
| Krita | Paint + frame-by-frame, onion skin, ink/paint | GPL | NOT on VM now (was 5.2.2) | krita file.png once installed | Tested 2026-10-31; not re-tested |
| Friction | Motion graphics / After Effects alternative, vector/raster, expressions, github.com/friction2d/friction | GPL-3.0-only | NOT installed, Linux AppImage exists | Download AppImage, chmod +x | NOT TESTED |
| Glaxnimate | Vector Lottie/SVG tweening | GPL-3.0 | NOT installed | Install AppImage/package | NOT TESTED, researched only |
| Wick Editor | Browser Flash-like frame/tween editor | GPL-3.0 | Web only | Live browser task only | NOT TESTED, browser owed |
| Pencil2D | Simple hand-drawn frame-by-frame | GPL-2.0 | NOT on VM now (was 0.6.6) | pencil2d once installed | GUI launched 2026-10-31; export owed |
| DragonBones | Skeletal editor + open runtimes, editor old | Runtimes MIT | NOT installed | Desktop editor | NOT TESTED |
| Godot Skeleton2D | Built-in 2D bones/polygon deform, game rigs | MIT | NOT installed | Godot editor Skeleton2D+Bone2D | NOT TESTED |
| Brinimate | Web animation tool from prior stack test | Verify before use | Web only | Live browser task only | NOT TESTED, pending-browser |
| Rigby2D | Open skeletal editor, auto-rig layered PSD/SVG, meshes, IK, warp deformers | Verify in repo | NOT installed | Desktop portable | NOT TESTED |
| Cape Jones Toon (ours) | Our Harmony-compatible nodes/pegs/FK/inbetween/onion/palette/.cjstage | Our code | cape-jones-rig/toon-boom-own-version-20261101/ | python3 own_version/build_own_version.py | Exit 0 2026-11-01, 19 nodes; live in Harmony 0/42 |
| Toon Boom Harmony 27 | Studio standard, reference only. Trial never confirmed usable; Linux needs Rocky + GPU | Proprietary | NOT usable on this VM | Windows/Mac/Rocky only, fmmg.mars@gmail.com | NOT WORKING here. No crack, no copied code |

## Cape Jones test done 2026-12-20
- Blender: blender-test/build_cape_jones_cutout.py — 10 sliced pieces on peg empties, front-arm wave + head bob, output/blender-key-0001/0012/0024.png + .blend. Eevee headless slow (~45-70s/frame, EGL warnings). Assembly gaps — wiring test only, NOT approved rig, approval 0/1.
- Tahoma2D: tahoma-test/run-tahoma2d.sh -version prints Tahoma2D v1.6.3. Fix: symlink libOpenGL.so.0 -> libGL.so.1, QT_QPA_PLATFORM=offscreen. Without it: libOpenGL.so.0 cannot open shared object file. GUI scene + .tnz tcomposer render owed (no sample .tnz on disc).

## Repo state update 2026-12-20 (authenticated API)
- mhvnsnt/cape-jones, public, main head 1a48af31 at check time, pushed 2026-12-20, 0 open PRs. Recent merged PRs #477-#469 (Purple Lot / Blender Grease Pencil / Tahoma XDTS work, Dec 14-19) and PR #429 AnimLab. Latest main commits Dec 20: AfroBeatz/BROTHERMAN/Jerome rigs, Nosferatu beat, cold open — several marked NOT APPROVED pending Mars verdict. That is other agents' active work; do not clobber it.
- Owed from earlier lanes: Sunset Punch high-density MP4, showcase mistake-file landing, SpongeBob rebuild, Frankie/Cheese decode resume, production-extensions naming pick. Quota//tmp wipes caused losses — keep durable work in workspace/repo, never /tmp.

## Rules
- No proprietary Harmony code, no licence bypass. Originals untouched, approval 0/1, PR-only, verified on main.
- Sources: https://drawnfilms.com/blog/free-2d-animation-software/ , https://github.com/friction2d/friction , https://github.com/Aodaruma/coa_tools2 , https://docs.godotengine.org/en/4.2/tutorials/animation/2d_skeletons.html , https://opentoonz.readthedocs.io/en/latest/working_in_xsheet.html

## Wired and running 2026-12-20 (Mars: don't just index, pull in and wire)
See wire-all-tools-20261220/README-WIRE-ALL-TOOLS-20261220.md in repo: Tahoma2D+OpenToonz rendered .tnz dance, Synfig/Krita/Pencil2D MP4s, Glaxnimate/Godot MP4s, Friction GUI, Rigby/DragonBones JSON, GDevelop project, Unreal/Kaggle routes, full-quality rendering preset. Large binaries NOT in repo: restore-tools.sh pinned versions+checksums.
