# Cape Ep1 V38 — facing only — Muse Fringe

Jan 1-2, 2027. Owner: Pantera did not start facing straight down
the stairs, turn ended ~45deg off facing Cape. Root cause measured:
V37 yaw 313 descent / 223 talk was calibrated to skeleton toe/chest
axes, not visual mesh facing. Yaw sweep eye-check (camera -X):
frontal chest/face at yaw 270. Visual facing = -Head local Z.

Fix yaw placement ONLY, all else V37 locked: descent/start
313 -> 270 (straight down stairs, -X), turn 270 -> 180, talk
223 -> 180 (exact facing Cape, -Z), walk-to-marks 180 -> 270.
No clip/model/arena/camera/dialogue/HUD/fight change.

Facing gate, visual forward -Head Z horizontal, 764 frames:
- start idle f0-155 dot down-stairs (-X): min 0.9982 mean 0.9996
- descent f156-197 dot down-stairs: min 0.9969 mean 0.9987
- turn end f228-233 dot to Cape (-Z): min 0.9966 mean 0.9991
- talk neutral f320-439 dot to Cape: min 0.9955 mean 0.9994
- frame 0 fwd (-1.0,-0.005) dot 1.0; frame 231 fwd (-0.0037,-1.0) dot 1.0
Eye-checked start/descent/turn-mid/turn-end/talk/threat/marks
frames in proof-facing-v38.jpg: straight down stairs, turn ends
facing Cape exact, talk facing Cape.

Full single cut re-rendered cutscene 764/764 frames + locked V37
fight tail: 51.73s, 1280x720, 30fps, 1552 frames, ffprobe h264,
full decode DECODE_CLEAN, faststart. Talk verbatim first, no
attacks after stairs, no combo counter, HUD pops at marks, King
chain ending Pantera wins.

Gate: backward knees 0, 25 elbow sign flags intro gestures
eye-checked normal (same as V37), height 1.592-1.854 no crush,
collision sole penetration max 1.03cm, 0 over 2cm.
Defects plain: fight segment locked V34 composite shadows,
painter not in-engine, pink floor strong, no voice/announcer,
throat-slice/T8 bytes not held.

— Muse Fringe
