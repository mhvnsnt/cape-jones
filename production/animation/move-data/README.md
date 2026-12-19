# Wave 3 — Pantera move-data decode (2026-12-18)

One small finished piece: the full Pantera-base move table decoded from
`kinmot.bin` + `kin.mvl` (wave-2a landing) and joined to the clip banks
(`kinrotsm.arc` own / `common.arc` / inline in `kinmot.bin`), plus five NEW
clean 0xC8 show-clip candidates extracted ready to bake. No GitHub push
(parent lands). Rigs/walk untouched (round-6 crew).

## Files
- `pantera-move-table.json` / `.csv` — 2,787 moves: id, move + anim names
  exactly as in file, anim_id, bank (own/common/inline), bank file, clip
  index, clip format (0x64/0xC8), clip frames, damage, hit_condition_idx,
  resolved flag. Source sha256s in the JSON header.
- `pantera-movelist-mvl.json` / `.csv` — 231 `kin.mvl` display entries
  (English + Japanese display name and command, as in file). The .mvl entry
  carries no motbin move_id field (rest is command-icon data), so it is
  deliberately NOT joined to motbin ids by guess.
- `decode_pantera_moves.py` — reproducible decoder (uses held
  `t7_anim64.py` for 0x64 frame counts; layout documented in its docstring).
- `clips/candidates-0xc8-show-clips.json` + 5 `clips/*_0xC8.bin` — extracted
  candidates (below), lossless BE→LE prep, same as
  `t7_c8_pantera_stance_bake.py --prep`.

## Counts (exact denominators, validated against INVENTORY.md)
- Moves resolved to a clip: **2,787 / 2,787** (0 unresolved, 0 decode errors).
  By bank: own 1,037 · common 1,628 · inline 122 (all resolved).
  By format: 0x64 2,673 · 0xC8 114. Unique clips referenced: 1,774.
  First-MOTA bank sizes: own 1,138 · common 1,711 · inline 122.
- Attacks (damage > 0, via hit_conditions): **552 / 552 resolved** =
  **467 own + 71 common + 14 inline** — exact inventory match.
- Own-bank census across all MOTA blocks: **1,154 unique clips =
  1,031 0x64 + 123 0xC8, 150,531 0x64 frames** — exact inventory match.
- Spot checks vs `t7_generic_slots/kin.json`: stance `Kg_sKAM00_`
  0x4084 → own clip 132 (0xC8, 60f); `Kg_sWALKF` 0x40CF → own clip 207 (0x64).
- Cross-check: name/anim/anim_id sequence matches the held
  `kinmot.json` in mhvnsnt/game-reverse-engineering for all 2,787 moves
  (read-only check; table itself is decoded from the .bin).

## Method
`kinmot.bin` string table at byte 744; header section offsets are relative
to 744. Moves: header pair (959212, 2787), 176 B records from
744+959212−40 (offset points at the +40 name field); +40 name, +48 anim
(both rel. to 744), +56 anim_id, +136 hit_condition_idx. Hit conditions:
(165152, 838), 24 B records, damage = u32 at +8. Bank rule from
`t7_clipmap.py`: `anim_id & 0xC000` → 0x4000 own / 0x8000 common /
0x0000 inline, clip = `anim_id & 0x3FFF`, first MOTA block.
Clip frames: 0xC8 header u32 BE; 0x64 `Anim64.length`.
`kin.mvl`: MVLT, 231 entries × 372 B at 105072; first 16 u32 are string
offsets rel. to 32 (8 languages × name/command); EN name [1], EN command [5].

## Sample rows
| id | move | anim | bank | clip | fmt | frames | dmg |
|---|---|---|---|---|---|---|---|
| 1423 | Kg_sKAM00_ | nakg_kg2kam(DVD) | own | 132 | 0xC8 | 60 | 0 |
| 1424 | Kg_sWALKF | ygco_fwalk00(DVD) | own | 207 | 0x64 | 20 | 0 |
| 1549 | Kg_rp00 | ygkg_rp00(DVD) | own | 315 | 0x64 | 40 | 10 |
| 1553 | Kg_lk00 | ygvt_lk00(DVD) | own | 317 | 0x64 | 61 | 25 |
| 368 | vra_1p_m1_04 | vlc_round2co_co_04_a_m1_1p(DVD) | common | 78 | 0xC8 | 220 | 0 |
| 1592 | Kg_lp00F | kgkb_s3_lp00 | inline | 103 | 0x64 | 38 | 7 |

MVL sample: #0 "Rage Art" / "During Rage …", #2 "Palm Strike to Head Jammer"
(command glyphs are private-use codepoints in file, kept verbatim).

## NEW 0xC8 show clips — extracted, GLB bake blocked precisely
Only 114 moves play 0xC8 clips: the `vra_*` round-intro family plus the
stance clip. Five NEW intro candidates extracted to `clips/`:
`vra_1p_m1_01` (common 75, 90f), `vra_1p_m1_02` (common 76, 60f),
`vra_1p_m1_03` (common 77, 80f), `vra_1p_m1_04` (common 78, 220f),
`vra_1p_90_kg` (common 464, 90f) — all 23 tracks, hashes in the candidates
JSON. Names are file names only; no invented show labels yet.

GLB bake did NOT ship, blocker: the held anim-decode tools reference
`t7_c8_stance_bake.py` (from `t7_move_bake.py`) but that file is not in the
landing, and neither are the TekkenMannequin .blend, the
BlenderTekkenAnimationImporter plugin, or a Pantera GLB locally
(blender itself is present at /usr/bin/blender). Baking without the proven
plugin path would mean guessing the 0xC8 euler application — gated, not
shipped. Next step: pull those four items from western-heart
(`tools/anim/` + mannequin + plugin) and bake the five .bin clips through
`t7_c8_pantera_stance_bake.py`'s proven transfer, then video proof.

## Defects / gates carried
- 0x64 crumple defect unchanged: 2,673 moves reference 0x64 clips; table
  gives format/frames only, no guessed rotation. Bakeable-clean today =
  the 114 0xC8 moves (intro family + stance).
- .mvl ↔ motbin join: no id field in file; unjoined on purpose.
- Active/startup frames are not in the table: the converter's active-frame
  derivation was not reproduced from the .bin alone, so nothing guessed.
  Damage and clip frames are file-proven.
