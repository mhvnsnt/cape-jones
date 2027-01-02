# Cape Ep1 V36 — facing-forward stairs, turn to Cape, shadow/lighting level-up — Muse Fringe

Jan 1-2, 2027. Owner: Pantera facing like walking down stairs not
sideways, turn face Cape Jones in front, then attacks (proof scene;
whole episode talk cutscene first, no attacking after stairs, then
HUD/fight). Level up shadows, highest decomp held pull/wire, audit
decomps for everything, upgrade proactively.

## Facing root cause + fix
Pantera authored facing is diagonal in clip space; V35 yaw180 put
facing across velocity = sideways descent. Measured toe/lateral
facing per clip, set descent yaw313 (facing = -x down stairs),
turn yaw313->223 smoothstep to face Cape, talk/intro yaw223,
final walk-to-marks turn back to forward. Locked walk/clips/models
untouched, placement yaw only.
Gate proof 324 frames: descent facing·velocity min 0.969, turn-end
facing·Cape 0.884, attacks facing Cape (9/147 frames negative =
authored spin in medium/heavy), backward joints 0, ground sensed
1.25->0 descending, capsule hits 0.

## Shadows / lighting (highest standard held)
No Tekken 8/GTA5/Euphoria bytes held (exact gap, audit doc); wired
UE5-class system T8 uses in painter: key directional shadow map
2048 PCF soft + normal offset, two pink neon lamp shadow maps
1024, shadow-occluded specular reflections, hemisphere ambient,
rim, fog, bloom, ACES filmic tonemap. Flat shadow discs shrunk to
contact AO only; cast shadows are real (columns/fighters on floor,
stairs). Static arena shadow cached, fighters dynamic merged.

## Proof + episode
`stair-facing-shadow-proof-v36.mp4` 10.8s: facing-forward descent,
turn face Cape, proof-only attacks. Episode cutscene script wired
V36 layer (talk first verbatim only, no attacks after stairs, HUD
pops at marks); full cutscene render OWED, stopped 133/792 frames
shared-CPU rate, script resumes existing frames. V34 current.

## Defects plain
Sole penetration max 2.31cm, 19 proof frames over 1cm (toe over
tread edge facing forward; boot-sole tolerance, named). Painter
not in-engine; floor pink strong (V34 look kept); per-vertex
shadow resolution; no voice/announcer; throat-slice/T8 Niagara
not held. Full fight segment not re-rendered V36 (locked frames).

— Muse Fringe
