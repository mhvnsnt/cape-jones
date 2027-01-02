# Cape Ep1 V35 — arena collision + Euphoria-style foot IK — Muse Fringe

Jan 1-2, 2027. Owner: collision on arena and models so they don't
clip stairs/floor fighting; start by stairs needs Euphoria-style IK
stepping sensing stairs, GTA5/Tekken decomp help.

## Exact held vs gap (pre-done first)
No Euphoria / GTA5 / Tekken 8 IK, PhysicsAsset or decomp bytes held
(T8 content still 0/7 classes, Xbox owned no PC, readable PC copy =
owner money word; no pirated/fake claim). Wired instead the industry
standard those engines use, as an additive layer on locked V34:
arena collision heightfield + character capsule pushout + two-bone
analytic foot IK with ground sensing. Extraction day = swap values
via registry route, system shape already matches.

## Collision world (exact V34 geometry)
`collision_v35.py` + `temple-arena-collision-v35.json`: floor,
13 steps (tread tops 0.25..3.25, exact x/z extents), top landing,
cheek walls/platforms/side walls/portal boxes, 10 columns
(plinth+shaft radius), 2 lamps, 12 stepping stones. Heightfield
`ground_height(x,z)` = highest walkable surface; capsule radius
0.34 pushout vs columns/lamps/walls (step-up <=0.30 onto treads,
risers resolved by heightfield+IK, not wall pushout).

## Euphoria-style IK stepping
Per foot, every frame: sense ground under foot/toe/toe-tip, plant
weight full when sole at/below surface or slow+low, zero in swing
(authored lift preserved, locked walk untouched). Two-bone analytic
IK, pole = authored knee plane (knee never flips/backward), sole
pitched flat on tread, foot aligned to ground normal. Pelvis
follows highest planted tread, fast up / slow down weight settle.
Root cause fixed: Pantera started at x=2.3 = ON step 0 (top 0.25)
but rendered at floor height, clipping through the tread. V35 he
stands on the tread and steps down sensing each step.

## Proof
`collision-ik-proof-v35.mp4`: A) Pantera descends 4 treads to floor
locked walk + IK. B) fight at stair base, King t3 dash/light/block/
medium/heavy/walk-back vs Cape, capsule vs riser, feet planted.
Gate `gate-v35-proof.json`: 311 frames, max sole penetration
Pantera 0.0158m / Cape 0.0, 2 frames over 1cm, backward joints 0,
Pantera ground sensed 1.25 -> 0.0 descending. Cutscene script
`render_cutscene_v35.py` wired with collision layer (Pantera on
tread at start, steps down); full episode re-render OWED - disk
quota exceeded repeatedly + render load stopped it at 100/764
frames, V34 episode remains current until that render lands.
Fight exact V34/V31 frames on arena floor (heightfield 0 at fight
marks, not re-posed, locked).

## Locked / untouched
V34 arena, models, walk/idle, cape cloth, verbatim lines, no combo
counter, HUD pop. Collision/IK layer only; clips exact authored,
placement/root-height/leg-IK adjustment only.

## Defects plain
Painter not in-engine (collision/IK proven in painter pipeline,
JSON drops into engine); sole penetration tolerance boot-sole
~1-2cm frames named in gate; cape cloth hem not heightfield-gated;
fight segment locked frames not re-simulated (proof B covers fight
collision at stairs); no voice/announcer; throat-slice clip not held.

— Muse Fringe
