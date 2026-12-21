# Velvet + Roxie 8-direction measured rig packs — Dec 20 2026
Status: NOT APPROVED pending owner verdict. Front approved unchanged. NOT landed to GitHub (parent lands batched).

## Velvet — full 8 directions
Deep brown skin, big dark-brunette afro curls covering eyes, yellow cheetah
one-piece (Chowder pattern inside outfit fill, behind linework), gold hip
medallion, pink platform heels.
- front: approved golden rig assembly rendered from approved rig/outfit pieces.
- 3q-front-right / side-right / 3q-back-right / back: generated whole-figure
  references identity-locked from approved front, each eye-checked standalone
  before use (3q-front v1 weak ~15deg turn REJECTED, kept in refs/ as
  gen-3q-front-right-v1-rejected-weak-turn.webp; v2 used).
- 3q-front-left / side-left / 3q-back-left: baked vertical-axis mirrors,
  hand anatomy re-checked (thumbs inner/top, dorsal back hands).

## Roxie — INCOMPLETE, front only (honest)
Fair skin, long red hair, blunt bangs covering eyes (eyes never shown),
orange tiger two-piece, gold pendant, pink platform heels, tallest.
Generation of the 4 missing source directions was BLOCKED by the media
tool's safety check on 2026-12-20 (4/4 calls blocked). Per tool instruction
the request was not retried/reworded/routed around. 7 directions are
MISSING and shown as labeled empty panels — never faked with mirrors of
front or procedural substitutes. Parent/owner re-order needed to retry
generation as a new request.

## Method (measured, not guessed)
Canonical height 1400px similarity-only normalization, clean shaped alpha,
border alpha 0. DWPose RTMW 133pt landmarks per direction (validity:
in silhouette bbox + alpha-near + visibility>=0.3), segment-length
deviation vs cross-direction median in proof/gate.json. Grease Pencil
color-standard overlays per direction (skeleton / full-linework / combined
+ legend): outline cyan, inner magenta, shadow blue, highlight orange,
medial green, bones red, joints yellow, face lime.
Whole body/head/shoulders turn together in every direction; arms front
layer; elbow flexion forward only; back-view hands dorsal, thumb inner/top.

## Contents per character
directions/<char>-<dir>.png, grease-pencil/gp-<dir>-{skeleton,full-linework,combined}.jpg,
proof/<char>-8dir-sheet.jpg, proof/<char>-gp-sheet.jpg,
proof/<char>-zoom-joints.jpg, proof/<char>-turntable.mp4, proof/gate.json,
rig-manifest.json (turn dial 0-7, pivots/landmarks, mouth/hands/outfits/
chowder substitution swaps), refs/ source references.
Reproduce: ~/workspace/cape-measure-dec20-venv/bin/python build.py
