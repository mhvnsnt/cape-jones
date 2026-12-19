# Lane C — Pantera 2D composite + attire swap scene (Dec 18)
No repo push. Built only from repo test-shot assets downloaded via gh:
production/pantera-show/test-shot-01/{pantera-test-shot-01.mp4,lineup.png,motion-intro_a.png,contact-sheet.png,stills/f0013,f0061,f0109,f0145,f0175}
+ characters/pantera/show-rig/pantera_attires.json (6 attires, Classic default).

## Deliverable
out/pantera-swap-scene.mp4 — 1280x720, 24fps, 191 frames, 7.96s, h264.
check/contact.png (8 picks + crops), check/leo_swap.png, check/jones_line.png, check/punchline.png, check/plate_graded.png.
build2.py regenerates everything (python3 build2.py; ffmpeg frames->mp4).

## Scene
1. Classic intro poses (motion-intro_a 6 poses) strut in beside static 2D Jones.
2. Jones bubble: "hey man, you look different"
3. Swap pops (white flash + scale bounce, 15f each): Leo Man -> Leopard King -> Snow Leopard -> Crimson Rage -> Bronze.
4. Classic cleaned returns; Pantera bubble: "shit, I changed clothes". All 6 attires shown.

## Method
- Clean plate: diff-mask (f0061 vs f0109/f0013) removes Pantera, row-gradient lot fill + shifted lot texture, feathered.
- Warm grade: cool/purple cast cut (B down, R up, shadow warmth, orange-lot push); Jones near-white suit protected so 2D stays white/ink.
- Cutouts: purple-bg colour key on lineup/motion sheets (flood-fill failed on enclosed bg between arms; colour key + component filter works, black mask/boots preserved).
- Toon/ink pass on Pantera only: highlight rolloff (kills shiny 3D specular, Leo Man), warm lamp tint, hue-preserving luma-band posterize (7 bands), Sobel internal ink edges, dilated black contour + orange lamp-side rim, contact shadow.
- Classic cleaned: magenta pants remapped to deep purple.
- Jones stays flat 2D untouched except plate grade; Pantera stays 3D figure, Gumball-style in 2D lot. No labels; only dialogue bubbles.

## Honest % / defects
Composite/swap scene ~80% of the ask from stills alone (was ~60: only Classic->Leopard, no dialogue, shiny magenta, cool foreground).
Defects: (1) soft shadow-patch remains where plate was inpainted behind Pantera; (2) swap attires share one grapple pose (lineup source), intro is 6 held poses not full 24fps motion; (3) Jones static deadpan (no mouth/blink — no Jones rig frames in assets); (4) posterize bands visible on skin/fur at crop zoom; Leo dark pants go near-black. True 100 needs re-render from show-rig GLBs: per-attire animated clips, real clean plate, Jones reaction frames.
