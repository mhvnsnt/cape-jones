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

Wave 2b landed 2026-12-19: next cast bank `dncrotsm.arc` (5,446,560 B,
dance/idol movement for the dancers) + `../move-data/dncmot.bin`, `dnc.mvl`,
decoded move table 2,183/2,183 resolved. Detail, counts and Pantera-baked
proof video: `DNC-BANK-2026-12-19.md`, `dnc-bank-manifest.json`, `proof-dnc/`.
