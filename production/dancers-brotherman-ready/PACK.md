# Dancers + BROTHERMAN — ready-before-credits pack (Dec 18, prep only, nothing spent/pushed)

## 1. Inventory (measured Dec 18)

Repo `mhvnsnt/cape-jones` main tree = 53,696 paths (`gh api git/trees/main?recursive=1`).
Word-boundary matches (raw substring counts are false positives: "sable" in *disabled* = 180, audacity/comfyui "dancer"):

### Dancers Velvet / Roxie / Sable — design + procedural 2D rig EXIST, generated concept art does NOT
- `production/cold-open-pensive-window/DANCERS.md` — design sheet: one base body reskinned 3 ways, retro TV-cartoon, animal-print one-pieces (superseded on outfits, see PROMPTS), silhouettes through window.
- `production/cold-open-pensive-window/concepts/PROMPTS.md` — locked style + consistency blocks + Marq's Dec 18 outfit direction (one-piece / bandeau+bikini / strappy villain two-piece; Velvet curly bangs over eyes). **concepts/ contains ONLY PROMPTS.md — no generated images, no manifest.json yet.** That generation is the waiting step.
- `production/cold-open-pensive-window/tools/dancers.py` (662 lines) — working vector cutout rig: joint skeleton hip→chest→neck→head, shoulder→elbow→wrist, hip→knee→ankle; tileable cheetah/tiger/snow prints; `dance_pose(t,phase,style,energy,freeze)` beat-driven + record-scratch freeze; color + silhouette modes. DESIGNS palettes are the source of truth used in prompts/ here.
- `production/cold-open-pensive-window/proof/r1-dancers-lineup.png`, `r5-velvet-curly-bangs-closeup.png`, `r5-room-upgrade-velvet-bangs-f240.png` — existing proof frames (do not redraw/replace).
- `production/cold-open-pensive-window/rigs/` = only `.gitkeep` — no cut-from-concept rig parts yet (they come after approved concept, Rig Jones 3 method).
- Roxie/Sable: 0 dedicated paths (names live inside DANCERS.md/PROMPTS.md/dancers.py). Velvet: 2 proof paths.
- Local: no dancer/velvet/roxie/sable/brotherman workspace dirs. Round5/round6 (read-only, untouched) hold no dancer material. GTA "stripclubdancers/dancernine1nine" GLBs under chimera-* are a different project — NOT Cape Jones dancers, do not use.

### BROTHERMAN — accepted Rig Jones 3 EXISTS; flex arms / open hands do NOT (named gap in repo)
- Locked likeness: `docs/BROTHERMAN.md`; refs `production/2d-parking-lot/brotherman/*.webp` (5: v3 bald-top default, pink bandana, full-hair flashback-only, v4 correct, v4 bald-top-long-hair).
- Accepted rig: `production/2d-parking-lot/brotherman-v3/` — 15 cut-from-concept parts, swaps (point hand, fullhair/bandana heads), view34 kit (8 parts), rig_v3.json/rig_34.json, gate `check_rig_v3.py` + CI, floor APPROVED-FLOOR.json. Proof renders + test-cut mp4 present.
- Older Rig Jones 1/2 (`brotheman/`, `brotheman-v2/`, note spelling) have Hand_Open/Fist/Point parts + sheets + .blend rigs, but are draft/redrawn quality — reference for hand shapes only, never present as final, do not graft onto v3.
- Repo's own "Not done yet": *"Big arm raises (double-bicep flex) need drawn flex-arm swaps… Open and grab hands, and flex arms: no source drawing in his concepts yet."* ← exactly the FLUX Kontext item.

### 3D reuse bases (measured free proof, `proof_glb_inventory.py/.json`, stdlib GLB parse)
- Pantera classic V3 (`cape-pantera-round5/pantera/out/classic_V3_relocated_smooth.glb`): 10.05 MB, 68 nodes, 18 meshes, 1 skin, **49 joints, 33 animations, 0 morphs**. Female-body 3D base candidate for dancers IF a 3D version is ordered (2D≠3D: separate, never pass one as the other).
- Cape Tripo round5: 20.21 MB, 148 nodes, 7 meshes, **140 joints, 46 animations, 12 morph targets** — rig/viseme method reference, male hero body, not a dancer base.
- No local cairo/pygltflib, so dancers.py could not be re-rendered here; proof is the GLB measurement + repo proof frames above. No new art drawn.

## 2. Per-dancer sheet spec (from DANCERS.md + dancers.py DESIGNS, verbatim palette)
| | Velvet | Roxie | Sable |
|---|---|---|---|
| Skin | deep brown #6b3f2a | fair #f3d3c0 | tan #c08a5e |
| Hair | big dark curls #2a1a14, curly bangs over eyes | long fire-red #c4321f, bangs cover eyes (never shown) | chestnut waves #5a3520, eyes visible |
| Outfit | cheetah one-piece #e3ae3a/#3a2410, gold hip ring+hoops | tiger bandeau+bikini #ef7d22/#231207, gold bangles | snow-leopard strappy two-piece #e9e6ec, silver rings, choker |
| Lips / height / hips | plum #8e2f3a / 1.00 / 1.0 | red #d0142a / 1.07 tallest / 0.94 | mauve #a8484a / 0.94 / 1.06 wider |
Silhouette read: same base girl reskinned — differentiate by hair mass (curls / straight curtain / waves), height steps, print value (gold / orange / white).
Poses needed per sheet: front A-pose (rig source), 3/4, side, back, arms-up dance, hip-sway dance, head close-up, open-hand + hand-on-hip close-ups. Prompts: `prompts/<name>-concept.txt`, `-sheet-poses.txt`, `-i2v-dance.txt`, `group-lineup.txt` (style block verbatim from repo PROMPTS.md).

## 3. Rig plan
**2D (primary, show is 2D here):** (a) Keep dancers.py procedural rig for cold-open silhouettes/room — already working. (b) After concept approval, cut Rig-Jones-3-style parts straight from approved concept (cut, don't redraw; socket joints, named underlap, measured pivots, gate like check_rig_v3.py). Parts per dancer: Head(+hair back/front), Torso, Pelvis, UpperArm/Forearm/Hand L/R (+open/point swaps), Thigh/Shin/Foot+heel L/R, outfit straps/hardware as torso-attached pieces, blink/lip swaps (Sable eyes; Velvet/Roxie bangs = no eye set, lip set only). One shared skeleton proportions from dancers.py (H=1000×height, torso .30H, upper arm .165H, forearm .15H, thigh/shin .25H) so dance_pose() drives all three.
**3D (only if ordered, separate):** reskin/re-proportion Pantera 49-joint base (height/hip scale per table), new hair meshes + print textures; reuse its 33-clip set as locomotion base, author dance clips on top. Cape Tripo rig is method reference only.
**BROTHERMAN flex/open-hands:** source drawings first (prompt ready), then cut swaps exactly like v3 point-hand: flex UpperArm+Forearm+Fist as one swap set per side on existing shoulder/elbow pivots, Hand_Open_L/R + Hand_Grab on existing wrist pivots, same plane/z, underlap named, gate floors raised (never lowered), proof sheet vs concept. No rotating hanging arm into a fake flex.

## 4. Paid vs free — exactly
- **PAID, waiting Marq's money word, do not spend:** (1) Hugging Face dancer GPU run (~$1 per task brief) generating 4 concept images (3 solo + group; sheet poses if same session) → lands in `concepts/` + manifest.json with model/seed/prompt. (2) FLUX Kontext BROTHERMAN edits (flex / open palms / grab) from locked v3 reference.
- **FREE first / already done:** this pack, all prompts, dancers.py rig, GLB inventory proof, cut-out rig build + gate + proof renders once source art exists (local python/PIL), i2v prep (start/end frames + prompt) — actual i2v generation only under ready-before-credits with Marq picking take; existing Flow/Higgsfield free credits are his call vs the ~$1 HF route, not spent here.
- Order on his word: generate concepts → he approves look → cut rigs → dance proof video (video, not stills) → i2v only if still wanted.
