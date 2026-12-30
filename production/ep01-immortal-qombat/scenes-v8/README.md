# EP01 scenes v8 — PARTIAL, boss verdict owed

## Shortfalls FIRST
- Boss VO: silent placeholder, records later, never synthesized. Line beats play silent.
- Jungle Outpost actual extraction NOT held. Arena is a SUBSTITUTE painted
  jungle-temple plate v8 (arena-plate-v8-substitute.jpg) — deeper/lighter than
  v7 (stepped stone temple, columns, canopy depths, god rays, torch glow,
  stone-slab floor) but still flat-painted vs the v9 gate. Named, not faked.
- No decoded Tekken 7 / WWE 2K26 / UFC 6 / GTA 6 fight or grapple skeleton
  files held in the searched trees (below). Fight is NOT skeleton-driven.
- Pantera soft: no hi-res Pantera model/rig/frames held. v8 uses an honest
  2x Lanczos upscale + unsharp + contrast from the held cell — sharper, not
  new detail. Labelled upscale.
- M4 fight track license not locked: music bed is M1 Ghost Surf Rock only.
- Repo landing NOT done: parent browser route (add-only, no taps, never push
  from sparse clone). Package list below.

## Held-material search (verified by opening/inspecting files, not filenames)
Searched: cape-jones-work (18G), bannon-pack, combat-rpg-3d, m-endorphin-*
(arena/bulk/dynamic/fetch/reextract), goals/western-heart-missing-move-clips
(files/ and references/ empty of clips).
- Jungle Outpost / outpost extraction: NOT held. Only hit was
  bannon-pack/assets/moves/clips/JUNGLE_JUICE.json (a move clip, not an arena).
- Hi-res Pantera: NOT held. Held source is
  cape-jones-work/production/pantera-show/proof/pantera-all6-motion.mp4
  (1080x1020, 12fps, 7.83s, 6-attire grid; Classic cell 360x510 used) plus
  test-shot-01..05 swap scenes (1280x720) and after-heavy.png (1680x395 strip).
  No Pantera mesh/rig file in the searched trees.
- Decoded fight animation: PARTIALLY held, different source than ordered.
  bannon-pack/assets/moves/clips/ holds 44 JSON clips; 24 are decoded AKI
  (No Mercy W3c bank, 5,787-clip decode) joint-position keys with pelvis ride,
  verified by parsing (dur/keys/_aki bank metadata, pelvis Y ranges).
  WIRED IN v8: AKI_ANGLE_SLAM_P1__RECV pelvis curve drives Cape throw/slam
  arcs; AKI_JAB / AKI_HOOK_PUNCH / AKI_TIE_UP_P1 timing shapes the opening
  exchange. Trajectory/timing only — sprites are held King-move Pantera +
  Cape rig v3 alpha (scenes-v3/cape-alpha, 17 frames), not rig-driven.
  No .fla/.xfl/.uasset/.pac/.fbx/.bvh anywhere in the searched trees.
- 2D FLA Cape flying rig: NOT held (no .fla). Held 2D rig is
  production/cold-open-pensive-window/tools/cj_sit_rig.py + v7 sprites-2d/
  (24 clean-alpha sprites), kept exact from v7.

## Built v8 (from v7 shortfalls)
- Pre-arena segments copied EXACT from v7: cold open v9 original speed/audio,
  dancers cold-open only, actual 2D rig sitting/standing/walking/flying,
  measured TV-screen clean mask fitted inside glass (gate-tv-fit.jpg),
  transforms 2D->3D only inside wormhole, stays 3D in game, notes OFF screen,
  straight-arm default, King growls + M1 music bed kept.
- Fight rebuilt: circle-in, Cape jab contact + Pantera knockback slide,
  Pantera hook counter + Cape slide, clinch tie-up, AKI-curve throw, Cape
  down ON the floor, getup; one-hit knockback with dust; comeback lift/slam
  on AKI receiver curve, Cape down grounded, Pantera win hold, freeze tag.
  Hit impacts, dust bursts, screen shake, named health bars (game HUD).
  Feet grounded with tight contact shadows; idle squash bounce, feet planted.
- Pantera clean alpha full extension, no crop box: only measured safe frames
  used (37 of 94 whose limbs never touch the cell edge — kills the square
  cell-edge defect found in own-eyes check), padded transparent canvas.
- Own-eyes proof check across the cut (proof-35/55/70/80/88/96/102/104/112/
  120/124/128.jpg): TV fit, alphas, hands/wrists, feet grounded, no orbs/
  boxes/bubble crops, straight arms. Defects found and fixed in-pass:
  portal ring reading as halo (moved high/wide, fades), Pantera flip frame
  in throw (standing frames only), Cape down-pose floating (grounded),
  square cell edge on Pantera (safe-frame gate), impact before landing
  (arc now lands at impact).

## Deliverable
EP01-PARTIAL-scenes-v8-full.mp4 — 132.04s, 1280x720, 24fps, decode OK
sha256 2bb803ec41ee9ffabf02c46de467c0e20621f98881af3b649644174d3c80638e
56,164,745 bytes. Builder: build_scenes_v8.py (full run rebuilds all;
ONLY=<segments> rebuilds arena segments only).

## Repo-landing package (parent browser route, add-only, no taps)
Web upload limit 25MB/file: every segment is under it; the full cut (56.2MB)
needs 3 parts or segment-only landing. Recommended: land segments + docs,
full cut as 3 split parts (split -b 20M) reassembled by sha256 above.
- 00-cold-open.mp4 15,116,790
- 01-whole-room-tv-zoom.mp4 4,149,424
- 02-tv-flip-1..4.mp4 1,684,307 / 1,679,923 / 1,712,317 / 1,684,840
- 03-title-tv-push.mp4 2,241,662
- 04-line1-close.mp4 1,761,543
- 04-plays-pantera-ots.mp4 3,165,957
- 05-stand-walk-lunge-wormhole.mp4 16,290,115
- 06-arena-arrival.mp4 1,741,808
- 06-line2.mp4 1,478,378
- 06-pantera-growl.mp4 3,456,860
- 06-fight-opening.mp4 5,169,795
- 06-fight-one-hit.mp4 2,836,524
- 06-fight-comeback.mp4 3,216,110
- 07-tag.mp4 123,924
- 08-wormhole-reverse-3d-to-2d-proof.mp4 11,925,467 (separate proof)
- EP01-PARTIAL-scenes-v8-full.mp4 56,164,745 -> 3 parts under 25MB
- build_scenes_v8.py, README.md, SEGMENTS.md, arena-plate-v8-substitute.jpg,
  gate-tv-fit.jpg, proof-*.jpg, music/ghost-surf-rock.ogg, sprites-2d/ (24 png)

## Cleanup candidates AFTER landing (delete nothing now)
Superseded local scene dirs: scenes-v2 75,041,761 B; scenes-v3 98,719,378 B;
scenes-v4 52,943,103 B; scenes-v5 122,064,669 B; scenes-v6 456,398,047 B;
scenes-v7 139,691,004 B. Total ~945MB reclaimable after v8 landing verified.
