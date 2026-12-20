# BROTHERMAN full-GP rig v16
Owner Dec 20 12:07 CST: intro v4 point hand too small baby hand, scale and
wrist positioning wrong; gate/standard stop baby hands + disconnected
wrists. Intro v4 itself APPROVED as test clip Dec 20 12:06 CST.
Root cause measured: point canon 134 was total bbox incl cuff, art scale
0.931 vs fist/open/grab 1.31-1.35, alpha area 5180px vs fist 8072, and art
cuff/black band showed between tape and palm reading disconnected.
Fix: point canon 188 (scale 1.306, scale parity with every swap hand),
proximal 23% cuff/black band cropped like every other swap hand (forearm
tape is the band), wrist anchor 10px overlap under tape, y = sensed palm
axis. Result 145x94, area 7861 (0.97x fist), visible length 135.
Gate proof/gate-v16.json independent checks (never canon==len): every hand
type/side area vs fist 0.70-1.40, visible length >=85, swap scale vs
median 0.82-1.22, wrist junction band bg <=2 every pose both sides incl
intro_point/point_both, border alpha 0. Baby hand or disconnected wrist
FAILS before showing, every rig (permanent lock).
APPROVED highest version Dec 20 12:56 CST (intro v5 verdict: point hand
and hand scaling good, no crop window). v1-v15 SUPERSEDED; use v16 only.
