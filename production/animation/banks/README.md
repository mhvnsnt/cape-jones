# Animation banks (show use)

Wave 2a landed 2026-12-18: Pantera's base bank first, because Pantera is
in the show now.
- `kinrotsm.arc` 7,794,048 B — King/Pantera-base clip bank (0x4000 bank).
- `common.arc` 5,049,396 B — shared bank (0x8000) every character joins.
- Move data beside it: `../move-data/kin.mvl`, `../move-data/kinmot.bin`.
Decode/bake with `production/tools/anim-decode/` (t7_clipmap joins moves to
clips; measured in western-heart: 467/552 King attacks resolve, 71 common,
14 inline). Body clips are 23-bone, no fingers — finger curl is the rig
layer in `characters/shared-rigs/finger-rig/`.
Remaining Wave 2: other 56 character banks (total 57 + common, 358 MB),
landed per character as cast needs them, not bulk. Known defect: 0x64
clips can pose crumpled; no guessed rotation ships.
