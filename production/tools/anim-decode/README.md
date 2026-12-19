# Animation decode tools (show use)

Decoder/bake core brought in from western-heart (owner order 2026-12-18
20:52 CST), organised by what the show uses it for: turning held
fighting-game animation banks into show clips for 3D characters and
Western Heart cast appearing in Cape Jones.

- `t7_anim64.py`, `t7_anim64_to_c8.py`, `t7_clip_formats.py` — clip bank
  decoding (0x64 compressed / 0xC8 raw; 23-bone body clips, no fingers).
- `t7_clipmap.py`, `t7_codes.json`, `t7_generic_slots.py` +
  `t7_generic_slots/{kin,pan}.json` — move-to-clip mapping; kin = Pantera's
  base bank, pan = Pantera generic slots.
- `t7_move_bake.py`, `t7_move_resolve.py`, `t7_show_bank.py`,
  `t7_c8_pantera_stance_bake.py` — bake resolved clips to show GLBs.
- Already-baked show clips live in `characters/cape-jones/animation/show/`
  (12 clips: idle, walk, run, talk_gesture, react_anger/laugh, sit_idle,
  sit_stand, guard_stance, prefight_intro, drink, wave).

Known defect carried honestly: 0x64 clips can pose crumpled (per-bone
reference frame not fully solved in western-heart); no guessed rotation
ships. Banks themselves (57 character banks + common) are Wave 2, see
`docs/TEKKEN-SHOW-WAVES-2026-12-18.md`.
