# Cape Ep1 V39 movement only — Muse Fringe
Jan 2 2027. Owner: walk down stairs/turn needs actual walking
animation blending fighting pose into walk, turn with actual steps
not floating rotate, remove rush step/Korean backdash look.

Root cause measured: held King 'walk' in Pantera GLB is ONE
forward step (0.333s, hips +0.552m = 1.66m/s), not a cycle.
V38 looped it full-rate over 2.3m in 1.4s = rush/KBD look.
Turn was 'neutral' idle with yaw rotating = floating rotate.
Final marks teleported anchor + rotated while walking.

Fix movement segment only, models/arena/dialogue/fight locked:
- Descent 2.8s: neutral fighting pose blends into walk steps
  over 0.9s, anchor ease-in-out avg 0.82m/s, clip phase from
  distance/stride, step-to-step crossfade at boundaries.
- Turn 1.8s: two actual walk steps, yaw 270->225->180 tied to
  steps, planted foot XZ locked via two-bone IK, blend to
  neutral at end. No floating rotate.
- Marks: stepped turn+walk from talk position, no teleport.
- Planted sole grounded exact (smoothed max 0.04m/frame),
  collision/IK V35 layer kept.
Talk shots unchanged locked V38 frames reused exact.
Gate 824 frames: descent facing dot down-stairs min 0.9969,
turn-end facing Cape dot 1.0, backward joints 0 in movement
(25 intro-gesture elbow flags unchanged, eye-checked before),
max hips jump 0.08m, sole penetration max 1.23cm, 0 over 2cm.
Full single cut 53.7s 1280x720 30fps, decode-clean faststart.
Movement proof 4.6s descent+turn.
Defects plain: held King step clip only, no T8 walk/turn cycle
bytes held (T8 content 0, PC copy owner money word); painter
not in-engine; fight segment locked V34 shadows; no voice.
— Muse Fringe
