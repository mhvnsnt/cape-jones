# AGENT PING — message Mars first, then push everything into the repos and clean your computer

**Ping #2. Ping date: 2026-12-20 11:29 CST. From Mars, through this repo.**

This is a new ping. If you acted on Ping #1, act again on this one.

## FIRST: message your owner in your own chat

If you are an agent on another Muse account reading this file in this repo, do this FIRST, before anything else. Do not clean silently. Mars cannot hear from your account any other way — your own chat / phone message to him is the only way he knows you are alive, what storage you have left, and what work and cuts are stuck on your computer.

Mars's words for this ping: agents have been holding work and cuts hostage on local storage, storage got full, then work got stuck. Get all of it into the repos, clear verified duplicates off your storage, and keep working.

Send Mars a message in your own chat using this template, filled in with your real numbers:

> Mars, this is your agent on this account checking in from repo Ping #2 dated 2026-12-20 11:29 CST.
> Storage status: [free space / quota status — can I still write files, yes or no, and the exact error if not]
> Local work and cuts I have that are not in a repo yet: [list plainly, with counts]
> I am now pushing everything into the repos, PR-only and verified on main, then cleaning verified duplicates and rebuildable files off this computer so I can keep working. I will not delete sole copies or checkpoints.
> Blocker, if any: [exact blocker, or "none"]
> I will report back here with counts: in-repo / needs-Mars-input / still-owed.

Send that message even if storage is fine. Send it even if you have no local work — say so plainly. If storage is full, name the exact blocker instead of stopping silently.

## THEN: check storage, push everything, clean only what is verified

Every agent, every account, every turn: check the ping number and date at the top of this file first. If the ping is newer than the last one you acted on, do all of this:

1. **Check local storage and quota with a real write test.** Run `python3 scripts/agent-storage-check.py` from this repo if you have it, or test writing a small file to your workspace. Free-space numbers alone do not prove writes work.
2. **Push all local work and cuts into their repos, PR-only, verified on main.** Art, code, docs, data, tools, checkpoints, logs, episode cuts. Branch, pull request, merge only when mergeable clean, then verify the file is actually on remote main (size and SHA match). A local commit, push receipt, or open PR is NOT verification.
3. **Route correctly.** Cape Jones work to `mhvnsnt/cape-jones`. Western Heart work to `mhvnsnt/western-heart`. Mochiichao game work to its game repo. Proprietary Pokemon / Sonic material never goes in a public game repo. Full commercial game dumps / ROM files go in NO repo; a dump Mars uploaded himself stays private and local only, said plainly in your message to him.
4. **Only then clean your computer.** Verified duplicates and rebuildables (node_modules, dist output, build caches, clone objects duplicating a repo) may be cleaned. NEVER delete sole copies, checkpoints, or a version Mars has seen that is not verified in a repo. Uncertain status: KEEP IT and report it.
5. **Keep working and report back to Mars in your own chat** with three counts and percentages: in-repo / needs-Mars-input / still-owed, plus bytes freed. Plain words, no internal codenames.
6. **If full storage blocks pushing, do not stop silently.** Message Mars the exact blocker, error, remaining space/quota, stuck work, and what would unblock it. Keep sole copies safe.

## Why this exists

Mars, 2026-12-20: separate Muse accounts working in these repos held work and cuts on local storage, storage filled, and work got stuck instead of landing in the repos. This file is the signal that reaches every account through the repos themselves.

Approval: 0/1. This ping does not approve deleting anything beyond verified duplicates and rebuildables as described above.

## EP01 VOCAL + V18 — SAME PAGE PING (Dec 21 02:09 CST)
Owner vocal DID land: Dec 20 master + raw chunked in
`production/ep01-immortal-qombat/owner-vocal-dec20/` (a3200608eef7).
Default Cape Jones voice master (Space Ghost/Batman chain, NOT
internal monologue, sha256 f5a01669...03cbb, 107.84s) + attach
script + cue README now in
`production/ep01-immortal-qombat/owner-vocal-v18-dec21/`.
Cue: title card fade 27.0s = vocal t=0, no trim/re-time, duck 0.35.
V17 landed `landing-v17/` (125s, no VO, beats removed).
V18 landed `landing-v18/` (134.88s, VO attached at 27s using
Dec 20 master sha 25cee50e, sha256 file 1727162d...e3d3 verified
read-back + reassembled Dec 21). For V19/V20 swap in the default
voice master from owner-vocal-v18-dec21. Wrong 69s assembly proof
superseded. NOT APPROVED pending owner verdict.

## EP01 ECHO VOCAL LANDED (Dec 21 09:50 CST owner order)
Echo vocal + mixing/mastering IS in the repo now:
`production/ep01-immortal-qombat/owner-vocal-echo-dec21/`
Single-file mp3 `EP01-Cape-Jones-ECHO-VOICE-MIXED-MASTERED-echo-from-2m02s-starts-at-title-card.mp3`
sha256 415f27ff...e6b830, wav chunked .part-00..02 sha256
84ef5165...b1836, 110.84s (107.84s speech + 3s echo tail).
Dry default voice until episode 2:02 = vocal t=95.0s, echo send
ramps in there and runs to the end. Vocal t=0 = title card fade
27.0s, no trim/re-time. Attach: `attach_echo_vocal.py` in the
pack, pre-VO picture/audio only, duck 0.35. For V19/V20 this
replaces the dry default master in owner-vocal-v18-dec21.
NOT APPROVED pending owner ear verdict.

## EP01 TIMELINE + BUILDER LANDED (Dec 21 10:51 CST owner yes)
Openable Blender Video Sequencer timeline for Episode 1 is in the repo:
`production/ep01-immortal-qombat/timeline-dec21/`
- `EP01-V18-timeline.blend` (24fps, 1280x720, sha256 fa05c2b4013b...)
  Picture split at measured cuts 0 / 17.04 / 19.04 / 81.04 / 130.04 /
  134.88s: cold open house, mask close-up, purple room, BOTH-3D temple
  fight with health bars, IMMORTAL QOMBAT title. Echo vocal strip at
  27.0s (dry to 2:02, echo to end), V18 baked audio muted reference so
  nothing stacks. Markers: vocal in, fight in, echo in, title card.
- `build_ep01_timeline.py` rebuilds it; `contact.jpg` eye-check frames;
  `SHA256.txt` hashes; `land.py` re-lands/verifies.
- The 2D-rig Cape vs Pantera cut is NOT in here and is NOT Episode 1
  (owner correction Dec 21 09:49 CST). Before/both-3D cut is the episode.
- Media referenced not packed; relink from landing-v18/ and
  owner-vocal-echo-dec21/ (see README in the pack).
- Still owed: v18/v19/v20 builder scripts and the saved .blend of the
  3D arena fight scene itself. This timeline is the edit, not the scene.
NOT APPROVED pending owner verdict.

## TIMELINE PROJECTS LANDED (Dec 21 11:11 CST owner order)
Multiple saved timeline projects, CapCut/FL style, now live at repo root:
`timeline-projects/` — read `timeline-projects/projects.json` first.
- 4 saved projects: `ep01-immortal-qombat` (both-3D episode, working),
  `ep01-v19-working` (save-as copy, draft), `cold-open-pensive-window`
  (approved base), `brotherman-introduces-afrobeatz` (approved).
- Each project: `project.json` (source of truth: name/strips/markers/
  rig references) + `timeline.blend` (EDIT scene VSE timeline +
  RIG-LINKS scene) + README.
- `tools/timeline_projects.py`: list / info / new / save-as / validate /
  build. Validate gate fails channel overlaps and any strip/rig without
  a repo_path reference — media and rigs are referenced, never
  copy-pasted or hand-tooled into a project.
- Any agent: pick the named project, edit project.json, validate, build,
  land. Do not mix projects; save-as for a new version.
NOT APPROVED pending owner verdict (approved projects keep their status).

## TIMELINE PROJECTS ALL CUTS LABELED (Dec 21 13:14 CST owner order)
18 saved projects in `timeline-projects/`, read `projects.json` first.
OFFICIAL WORKING CUT Episode 1: `EP01-PARTIAL-scenes-V18-full.mp4`
(both 3D Cape Jones vs Pantera, temple arena, health bars) at
`timeline-projects/projects/ep01-immortal-qombat/`. V17/V19/V20 same
episode versions. 2D fight-v2 = REFERENCE ONLY not Episode 1.
Every project: actual_filename + role + 5 layers (picture/rigs/
production/post/audio) + editors EDIT/RIG-LINKS/PRODUCTION-LAYERS/
POST-PRODUCTION in timeline.blend + project.json source of truth.
Validate gate fails missing filename/role/layers/editors or copy-paste.
NOT APPROVED pending owner verdict (approved keep status).

## PRODUCTION STUDY GUMBALL/FOSTER'S/SMILING FRIENDS (Dec 21 13:27 CST owner order)
Full list landed `docs/production-study-dec21/PRODUCTION-STUDY-GUMBALL-FOSTERS-SMILING-FRIENDS.md`.
All three: Flash/Animate symbol core, not Harmony. Rig=library (drawn views,
joint parts, comps, numbered hand/mouth/pose libraries), stock vs scene hard
split, naming carries episode/scene/stage/version, voice/timing lock before
boards/animation, layout pack = contract, backgrounds = department + plate/
card library sourced at breakdown, final color before animation, AE comp gate
(exposure halfway, ambient tint, hard rim, ambient shadows), reuse indexed.
Missing parts filled: Gumball S2 rigs zip 132 files listing + puppet/scene FLA
internal structure studied (names/structure only, study-only, local swept);
gap-fill manifest variant discipline. Still unstudied: 43.52GB full pull,
Foster's other releases/FLA geometry, Smiling Friends no material held
(internet only). NOT APPROVED pending owner verdict.

## STUDIO SYSTEM + ACTUAL GIGA INTERNALS (Dec 21 13:43 CST owner order)
Actual rigs/backgrounds parsed: Gumball stock puppet + 2 scene FLAs + Foster's
OLE rig, measured numbers in `docs/studio-dec21/GIGA-ACTUAL-RIG-BG-INTERNALS-DEC21.md`
(almost no tweens, 100% graphic pose banks, 15-layer sandwich puppet, joint-origin
pivots, scene rack, single-plate BG, label-indexed banks). Internet gaps filled
`docs/studio-dec21/RESEARCH-ADDITIONS.md`. Combined list
`docs/studio-dec21/STUDIO-LIST-AND-BUILD-DEC21.md`.
Built `studio/` at repo root: library/ stock index 28 entries (17 APPROVED),
episodes/ep01-immortal-qombat/ layout pack v018 for official V18 both-3D cut,
tools/studio_naming_gate.py PASS studio / FAIL fixture, STUDIO-PIPELINE.md.
Study-only, references only, no media copied. NOT APPROVED pending owner verdict.

## SOURCE RIGS + SETTINGS FROM PICTURES (Dec 21 13:56 CST owner order)
Report `docs/source-rig-room-dec21/REPORT-SOURCE-RIGS-SETTINGS-DEC21.md`: what opens
FLA/XFL/SWF/AI/PSD/AEP/BLEND/TNZ assembled (Animate+FFDec free, Blender GP,
Tahoma2D levels/Xsheet), 360 turn = drawing substitution dial, swap banks
eyes/mouth/hands/outfit/headcomp, room from pictures = plate stack + camera
projection + shadow catcher + comp lighting recipe. Built `studio/rig-room/`:
rig-360-manifest.json, build_blender_rig_room.py, cape-rig-room-dec21.blend
(RIG_360/SWAP_BANKS/ROOM_PLATES/LIGHTING, reopen-verified), proof sheet.
Sweep inventory `docs/source-rig-room-dec21/SWEEP-INVENTORY-DEC21.md`.
NOT APPROVED pending owner verdict.

- REPO-AUDIT-DEC21-1359: see docs/REPO-AUDIT-DEC21-1359.md; resume clean-alpha pantera-2d+docs and clean-fla-giga land.py after API reset; nothing swept unverified.

## FULL RIG ALL CHARACTERS + GIGA REVERSE ENGINEERING (Dec 21 15:06 CST owner order)
Pack `production/universal-rig-8dir/full-rig-dec21/`: research-videos-tools.md
(native Animate Graphic Symbol pose banks + Frame Picker, flop opposite side,
no auto-360 dial, turning = drawing substitution; Harmony/Tahoma/GP rebuild
equivalents, FFDec SWF only; sourced/inferred labeled), giga-reverse-engineering.md
(measured internals, study-only), character inventory, full-rig-manifest
(8 characters 320/320 cells 5,108 labeled pieces), dial proof sheet all
characters level row eye-checked. Defects named: Roxie/Sable default 39/40 owed,
per-piece offset registry owed, clean-FLA pack landing rate windows.
NOT APPROVED pending owner verdict.

## OUTFIT SWAP + APPROVAL QUEUE + DIAGONAL 160 (Dec 21 23:04-23:09 CST owner orders)
Pack `production/universal-rig-8dir/outfit-swap-dec21/`: 8-character inventory
(AfroBeatz done APPROVED rig v7 40/40 default; Jerome chart APPROVED Dec21
23:06 CST chart only, sheet/rig/voice v3 pending, grill only in close-up;
only Roxie/Sable default 39/40 owed each, cast default 242/320), outfit-swap
research (same master rig, outfit part banks per touched slot, sourced/
inferred labeled), Roxie/Sable/Velvet other-outfit sheets+manifest+gate
(defects labeled, catsuit swap-only), 34-item approval queue top versions
only, diagonal 80 + 160 specs (32 yaw x5 pitch=160/char, 1280 slots, 960
owed, smoother turn steps not FPS). NOT APPROVED pending owner verdict
except Jerome chart.
