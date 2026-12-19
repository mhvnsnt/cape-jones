# Finger rig — all fingers, all joints

Owner verdict 2026-12-18 20:52 CST on the Pantera hand-curl proof: good, but
he has to curl ALL his fingers at ALL the joints.

Measured truth first: the held fighting-game clip banks are 23-bone with
zero finger bones, so finger curl cannot come from clip data. It is a rig
layer on top of body motion, built from:

- `../reference-skeleton/upper-item.glb` + `lower-item.glb` — held UE4
  character-skeleton items (239 / 210 nodes; **48 finger nodes measured**:
  L/R FingerBase, Thumb/Index/Middle/Ring/Pinky 1-4 chains). This is the
  joint layout every show character's hand rig must match: 5 fingers x
  3 curl joints + base, both hands.
- `super_finger.py` — finger rig builder (from western-heart gamerig).
- `fix_finger_asymmetry.py` — left/right finger symmetry repair
  (western-heart auto_rig).
- `skeleton_template.json` — shared skeleton template the finger chains
  hang from.

Gate for any character claiming hands done: every finger joint (thumb 3,
index/middle/ring/pinky 3 each, both hands = 30 curl joints) demonstrably
curls in proof video, measured per joint, no dead joints. Pantera is first
(round-6 crew); dancers/BROTHERMAN 2D hand swaps follow the same rule in 2D.
