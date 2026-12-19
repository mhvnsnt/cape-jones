# Round 6 lane E — dancers + BROTHERMAN + Duet standard (Dec 18 2026, 20:52 CST order)

No credits spent. Paid Hugging Face dancer concepts + FLUX Kontext BROTHERMAN
flex/open-hand source drawings still wait on Marq's money word. Everything here is
free-route: existing repo material + labelled concept v1 sheets.
Coordinator lands main + dev log; this lane did not push GitHub.
Gate: `DUET_STANDARD.md`.

## What actually exists (repo evidence, checked this round)
- Velvet/Roxie/Sable: design + working procedural 2D rig EXIST in cape-jones
  (`production/cold-open-pensive-window/DANCERS.md`, `concepts/PROMPTS.md`,
  `tools/dancers.py` 662 lines, proof `r1-dancers-lineup.png`,
  `r5-velvet-curly-bangs-closeup.png` f67221dd/3057e1d4). Generated concept art
  does NOT exist (`concepts/` = PROMPTS.md only); `rigs/` was empty. Roxie/Sable
  have no dedicated art paths — names/palettes live in DANCERS.md/PROMPTS.md/dancers.py.
- BROTHERMAN: accepted Rig Jones 3 exists (`production/2d-parking-lot/brotherman-v3/`,
  15 cut parts + point/bandana/fullhair swaps + `rig_v3.json` measured pivots).
  Drawn flex-arm and open/grab-hand swaps do NOT exist — repo's own named gap.

## Deliverables
- `DUET_STANDARD.md` — Duet workflow distilled as this round's gate checklist.
- `concept/velvet-concept-v1.png`, `roxie-concept-v1.png`, `sable-concept-v1.png`
  (2530x1280: front rig-source / arms-up / hip-sway / head close-up, palette labelled),
  `concept/group-lineup-v1.png`, `concept/brotherman-pose-sheet-v1.png`
  (rest / double-bicep flex / open-arms crowd / point+laugh). All eye-checked.
- `rigs/{velvet,roxie,sable}/` — 7 layered transparent part PNGs each (hair back,
  arm L/R, leg L/R, torso+outfit, head+hair front) in shared pivot space + `rig.json`
  (design palette, neutral pose, joint positions, dance_pose driver).
- `rigs/brotherman/` — 15 Rig Jones 3 part PNGs + `HandL_point.png` + `pose_rig.json`
  (joints, offsets/pivots/parents/z, 4 pose rigs: rest/flex/open_arms/point_laugh).
- `video/dancers-dance-loop-v1.mp4` — 8s 1280x720 24fps, all three dancing
  (styles 0/1/2, record-scratch freeze beat at 7s), names labelled.
- `video/brotherman-flex-laugh-loop-v1.mp4` — 8s 1280x720 24fps:
  rest → double-bicep flex pump → point+laugh bounce → flex hold.
- `build_dancers.py`, `build_brotherman.py` — reproducible builders (pycairo in
  `.pylibs/`, free pip install; source material in `source/`).

## Exact state per character (% only on proof)
- Velvet: concept v1 sheet + layered rig + dance video DONE from her existing rig
  (curly bangs over eyes, cheetah one-piece, gold hip ring). Final likeness still
  needs Marq approval of concept v1 and/or the paid generated concept. 70% to
  show-ready (sheet/rig/dance proven; approved final concept + cut-from-concept
  rig owed).
- Roxie: same state — concept v1 (fire-red bangs over eyes, tiger bandeau set,
  tallest), layered rig, dance video. 70% (same owed items).
- Sable: same state — concept v1 (chestnut waves, eyes visible, snow-leopard
  strappy two-piece, widest hips), layered rig, dance video. 70%.
- BROTHERMAN: 4 pose rigs + flex/laugh video DONE from accepted Rig Jones 3 parts;
  likeness per docs/BROTHERMAN.md (bald top, long blond sides, horseshoe mustache
  as hair, seafoam tank/pink text, tie-dye tights, no bandana in these poses).
  75% to pose-complete (drawn flex-arm + open/grab hand swap source art owed).

## Defects named (eye-checked, not hidden)
- Dancers are the existing vector rig look, not generated concept art — flat
  cartoon, same base body reskinned (by design), pink heels on all three
  (prompts say black platform heels — rig shoe colour owed), no 3/4/side/back
  sheet panels yet, head close-up crops tight on Roxie bangs.
- BROTHERMAN flex/open/point poses rotate cut parts at socket pivots: dark
  underlap wedges show at raised elbows/shoulders, forearm shading reads
  upside-down in flex, open-arms hands are still fists (open-hand swap owed),
  point finger reads small at full-body scale. Drawn swap source art fixes all
  four — that is the paid FLUX item waiting on Marq's money word.
- Videos are silent, no music/voice; dance loop freeze beat is a held pose.

## Ranked next steps
1. Marq verdict on concept v1 sheets (Velvet/Roxie/Sable look + BROTHERMAN poses).
2. On his money word: HF dancer concepts (~$1) + FLUX BROTHERMAN flex/open-hand
   source drawings, then cut-from-concept rigs (Rig Jones 3 method) + gate.
3. Black platform heels + 3/4/side/back panels in dancers.py; socket underlap
   paint for raised BROTHERMAN arms.
4. Coordinator: land this folder's deliverables to cape-jones main + dev log
   verbatim, verify on origin/main.

## Verdicts applied during this lane
- Pace (Dec 18 21:19 CST): Duet rapid-fire small finished waves with proof is the
  pace bar — this lane ships sheets+rigs+2 videos in one wave, coordinator lands
  small, no giant-round hold.
- Dancers (Dec 18 21:26 CST): Velvet bang was too low covering nose/face —
  FIXED: lowest curl row raised above the nose to Roxie's level, curly texture
  kept, eyes still covered (`source/dancers.py` patch, sheets/rigs/dance video
  rebuilt and eye-checked). Coordinator: land the same bang patch into repo
  `production/cold-open-pensive-window/tools/dancers.py`.
- Quality bar (21:26): concept art for all three must reach Cape Jones
  rigs/concepts + approved BROTHERMAN concept style/level. Plain state: these
  v1 vector sheets do NOT reach that level yet — they are the existing rig look.
  Reaching BROTHERMAN-concept level is the generated-concept route (paid HF,
  waiting Marq's money word) then cut-from-concept rigs. Not claimed done.
