# Tekken 7 held material → cape-jones show-use inventory (Dec 18, 2026)

Research lane only. Nothing pushed, cape-jones untouched. Sources read via `gh api`
trees (recursive; western-heart root + teardown truncated, re-run per top-dir).
Local copies of teardown docs: `teardown-*.md` beside this file.

## Headline truth

The Tekken 7 material is NOT mainly in western-heart. It lives in
**`mhvnsnt/game-reverse-engineering` (GRE, 6.5 GB repo)** as a real DATA-grade
extraction, and western-heart holds the *tools + baked results* built on it.
`mhvnsnt/teardown-tekken7` (36 KB, 6 docs) is DOCS-grade systems writing.
**Finger warning up front:** Tekken 7 fight clips are **23-bone, no finger
bones at all** (TEARDOWN §5). Pantera curling ALL fingers at ALL joints cannot
come from T7 clip data — it comes from the UE4 character skeleton inside the
pakchunk0 item GLBs + western-heart's own finger-rig tools (below). T7 gives
body motion; fingers are a rig layer on top.

## 1. teardown-tekken7 (all 6 docs read)

- `TEARDOWN.md` — systems: 4-limb command input/notation + state prefixes
  (FC/WS/BT/SS/stance), frame-data row schema (command, hit level, damage,
  startup, block/hit/CH advantage, tags with frame windows, transitions,
  recovery), crush/power-crush/homing/screw/CH/Rage/throws, animation banks
  (mothead `mot.bin` → bank bits: 0x4000 = own `rotsm.arc`, 0x8000 = common,
  0x0000 = inline; MOTA clips 0xC8 raw / 0x64 compressed, 23 bones),
  stages/wall/balcony+floor break, customization item tables (CI/CCI),
  select/menus. NOT REACHED: retail binary code, combo scaling formula,
  exact Rage threshold, per-character frame tables in that repo.
- Measured King bank: 6 MOTA blocks, 1,031 0x64 + 123 0xC8 clips, 150,531
  frames, 0 decode errors; clipmap join 467/552 attacks (85%) resolve,
  71 on common bank, 14 inline. Open defect: 0x64 clips pose crumpled vs
  0xC8 control (per-bone reference frame unknown; lane rule: no guessed
  rotation ships).
- `TRANSFER-MAP.md` T1–T12 → Western Heart (movesets, input, combat-core,
  throws, Rage, decoder+clipmap, common-bank join, stages, customization
  consumer, select/menu layout, health 180, step-plan programme).
  Non-transfers: no T7 character/model/costume/name/voice/logo/stage
  name/music/UI art ships — motion data + system shapes only.
- `WIRING-PLAN.md` — most already wired in western-heart (T1,T6,T8,T9,T10b,
  T10c,T11); queued: input/combat classes, clipmaps for 5 more fighters,
  rigs; PR-ready: 0x8000 common-bank join; blocked: 0x64 joint-frame fix.
- Blocker named there (retail .paks + exe from his PC) is largely moot:
  GRE already holds decrypted pakchunk0/1 + tkdata (below). No downloads.

## 2. game-reverse-engineering — the actual Tekken 7 extraction

### `teardown/tekken7-steam/` — 9,550 files, 5,605 MB (complete, not truncated)
| Subtree | Files | Size | Show use |
|---|---|---|---|
| `pakchunk1/decrypted/TekkenGame/Content/Stage/…` | ~6,700 uasset | ~3,830 MB | **Stages/arenas**: stg01 853f/467MB, stg06 1,226f/498MB, stg04 829f/256MB, stg10 427f/288MB, stg03 190f/278MB, stg05 260f/200MB, stg11 244f/182MB, stg12 338f/158MB, stg16 340f/125MB, stg18 217f/118MB, stg17 111f/61MB, stg08 85f/63MB, stg19 82f/31MB, stg21 62f/21MB, stg20 21f, stg15 46f, stg14 35f + ENV prop sets (ring/wall/buildings/cars/heli) + `stgChr_Cust` 13f, `stgChr_view` 6f (customization/viewer stages) |
| `…/Content/Demo/StoryMode/` | 97 uasset | 108 MB | **Cutscenes**: story demo anim uassets (e.g. `DF/s13003c106/anim/s13003c106_cBS7.uasset`) — camera/cutscene reference + paired-character anim |
| `…/Content/Character/Common/` | 263 uasset | 100 MB | Shared character BP/materials/shader (cloth material instances `MI_CH_Base_machieru_cloth01` etc.) |
| `…/Content/Mob/` | ~200 uasset | ~30 MB | Crowd/mob skeletal meshes + **Skeleton + PhysicsAsset uassets** (41 skeleton, 63 physics-asset files repo-wide here) — physics/cloth reference |
| `pakchunk0/models/Character/Item/Meshes/<code>/…` | 200 GLB | 102 MB | **Customization parts already GLB**: per-character Head/Upper/Lower/Hair items (ask 18, dnc 14, hei 10, asa 8, kin 7…), 1 Full_Body (`bs7_bdf_1p/SK_CH_bs7_bdf.glb`). Skinned to UE4 skeleton = **finger-bone source** |
| `pakchunk0/textures/…` + `pakchunk0_P/…` | 1,138 | 274 MB | Item/skin textures (incl. hand diffuse/normal `T_CH_female_hand_N.webp`), customize UI |
| `tkdata/mothead/` | 407 | 938 MB | **Animation banks** (also duplicated as `teardown/tkdata/`, 508f/561MB — same mothead, use one copy) |

### `teardown/tkdata/` (canonical mothead copy) — 508 files, 561 MB
- `mothead/mask/*rotsm.arc` — **57 character clip banks, 352.5 MB**
  (largest lil 19.6, yhe 15.0, hei 14.9, bs7 13.0, kzm 12.9, kin 7.8 MB)
  + `common.arc` 5.0 MB (shared 0x8000 bank).
- `mothead/bin/*mot.bin` — 57 move tables, 182.1 MB; decoded
  `mothead/json/*mot.json` 54 files, 361.9 MB (in tekken7-steam copy).
- `mothead/movelist/*.mvl` 53f/6.5MB, `mothead/nua/` 126f, `.nhb/.vbn` 59+59,
  `list/` 209 UI/system `.bin` (incl. `customize.bin`,
  `customize_chara_list.bin`, `stage_list.bin`), `dictionary/` 5f.
- Every file < 20 MB → all fit GitHub blob API individually.

### `tekken7/` (curated pulls) — 86 files, 236 MB
- `stages/mishima-dojo/mishima-dojo.glb` 5.5 MB (ready stage GLB) +
  `arenas/mishima-dojo-map-2_17_24.rar` 40.8 MB.
- `models/` FBX zips: eddy 34.5, asuka 30.3, steve 26.9, xiaoyu 17.4,
  heihachi rar 10.2 MB (+ xiaoyu-t8 39.9 MB — T8, flag separately).
- `king/` 63f/24.5MB (Pantera base reference), `customization/` 10f/4.3MB,
  `tools/` 1.2 MB. All < 50 MB/file.

### Other GRE Tekken dirs (relevance only)
`tekken8/`, `tekken6/`, `tekken5/`, `tekken3/`, `tekken-tag-tournament-2/`,
`rigs/burger/` (49f/265MB, T7-based Burger rig + snapshots, dup 74.7MB GLBs),
root `tekken-model-catalog.md`, `tekken-model-pull-all.md`,
`tekken-missing4-catalog.md`. Not T7-show priority.

## 3. western-heart (26.9 GB repo; root tree truncated at 62,597 blobs/28.2 GB)

Tekken-derived / show-useful slices (per-dir trees, complete unless noted):
- `tools/anim/t7_*.py|mjs|json` — **105 files, 0.8 MB: the decoder suite.**
  `t7_anim64.py` (0x64 decoder, GPL-3.0 TKMovesets2 port), `t7_clipmap.py`,
  `t7_move_bake.py`, `t7_graph_bake/import/pack.py`, `t7_hit_reaction_bake.py`,
  `t7_throw_pairs_export.py`, `t7_c8_pantera_stance_bake.py`,
  `t7_show_bank.py`, `t7_codes.json`, generic-slot JSONs for 15 fighters.
  Plus `tools/open-source/tkmovesets/` (TKMovesets2 source).
- `tools/auto_rig/` 363f/5.1MB — auto-rig + **`fix_finger_asymmetry.py`**,
  `skeleton_template.json`, retarget/skin backends; `tools/rig_repair/`
  incl. `finger_symmetry.py`; `tools/open-source/gamerig/rigs/game/limbs/
  super_finger.py` (finger rig builder); `tools/retarget/`, `anim-retarget/`.
- `anims/show/cape-jones/` — **16f/2.5MB already show clips** (idle,
  guard_stance, prefight_intro, talk_gesture, react_anger/laugh, sit_idle,
  sit_stand GLBs ~0.2MB each) — proof the T7→show bake route exists.
- `roster/pantera/` 125f/280.8MB (attires incl. leopard-king GLB 81.6 MB —
  chunking; anatomy/morph proofs); roster total 1,203f/6,820MB, many
  60–92 MB GLBs (chunk or skip; show needs Pantera + shared rig, not all).
- `arenas/drafts/` 150f/24.6MB (18 GLB, 32 OBJ, stage atlases `t3/stg_*`);
  `stages/cape-house/STAGE-SPEC.md` only. Real stage weight is GRE uassets.
- `customization/` 9,990f/645.5MB — parts 4,433f/412.9MB, parts-converted
  5,189f/138.6MB (1,980 GLB), decal/reskin/eye libraries, creation-suite UI;
  outliers megami-hair 81.3 MB, bannon-mask 59.4 MB (chunk).
- `moveset-library/` 340f/595.1MB (movesets-v2 152f, animations 80f,
  clips 67f/566MB mostly DOA chunks — low T7 relevance).
- `game/js/` T7 systems already wired (movesets/input/combat-core/stages/
  customization-consumer/select-t7-layout/menu-t7-layout per WIRING-PLAN);
  `game/` total 6,228f/4,219MB in truncated root listing.
- NOT show material: `raw/` 41,088f/21.4GB (ISOs in 99MB parts etc.),
  `teardown/` 51,889f/5.1GB truncated (aki-n64, king-of-colosseum-2,
  eastern-mind — Eastern Mind is show-relevant soul, separate lane).

## 4. Other mhvnsnt Tekken repos
- `Tekken3Recompiled-private` 145 MB — Tekken 3 recompilation (codegen,
  modding docs). Legacy reference only; Chatur's base, not T7 show material.
- `teardown-tekken7`, `western-heart`, `game-reverse-engineering` above.
  No other tekken-named repos found.

## 5. In vs missing (exact)
IN HAND: 57/57 rotsm banks + common.arc; 57 mot.bin / 54 mot.json;
decrypted pakchunk0 (200 item GLBs + textures) and pakchunk1 (7,572
uassets: stages ~3.8GB, StoryMode demo 108MB, character common, mobs);
decoder+clipmap+bake tools; baked show clips; customization parts library;
stage GLB (Mishima Dojo) + arena drafts.
MISSING / NOT REACHED: finger animation data (does not exist in T7 clips —
23-bone); decoded stage GLBs for stg01–stg21 (uassets need UModel/UE export
step, not yet GLB except Mishima Dojo); cutscene camera tracks as data
(StoryMode anim uassets held, camera not separated); 0x64 joint-frame fix
(crumple defect, gated); cloth solver data beyond material instances +
PhysicsAssets; retail exe code (not needed for show use).

## 6. Ranked wave plan → cape-jones show-use folders (no Tekken silos)

All waves: private-reference data wired by use; identity-bearing T7
names/models/costumes never ship as-is (TRANSFER-MAP rule). Blob API limit
assumed ~50 MB/file safe (hard ~100 MB); chunk only where flagged.

- **Wave 1 — Finger/hand rig + decoder core (~15 MB, all blob-API)**
  `tools/anim/t7_anim64.py, t7_clipmap.py, t7_move_bake.py, t7_codes.json`
  + `tools/auto_rig/fix_finger_asymmetry.py, skeleton_template.json` +
  `tools/rig_repair/finger_symmetry.py` +
  `tools/open-source/gamerig/.../super_finger.py`
  → `characters/shared-rigs/finger-rig/` + `production/tools/anim-decode/`.
  Plus 2–3 pakchunk0 item GLBs as UE4-skeleton reference (kin hand/upper)
  → `characters/shared-rigs/reference-skeleton/`. This is the Pantera
  all-fingers-all-joints unlock; prove curl on Pantera first.
- **Wave 2 — Show animation banks (~370 MB, all files <20 MB blob-API)**
  GRE `tkdata/mothead/mask/*.arc` (58f/358MB) + `movelist/` →
  `production/animation/banks/`; WH `anims/show/cape-jones/` →
  `characters/cape-jones/animation/` (already show-named). Bake per
  character on demand with Wave-1 tools; don't bake all 57 up front.
- **Wave 3 — Move/frame data (~550 MB, blob-API)**
  `mothead/bin/*.bin` (182MB) + `mothead/json/*.json` (362MB) +
  `list/customize*.bin, stage_list.bin` → `production/animation/move-data/`
  + `production/customization/tables/`. (JSON optional if bin+decoder kept;
  dropping JSON saves 362 MB.)
- **Wave 4 — Stages reskinnable (~120 MB first, then per-stage)**
  `tekken7/stages/mishima-dojo.glb` + WH `arenas/drafts/` (24.6MB) +
  GRE `stgChr_Cust/stgChr_view` uassets → `production/stages/`.
  Then export stg01/stg06/stg04… uassets→GLB one stage per PR
  (125–498 MB raw uasset per stage; exported GLB far smaller; biggest
  single uasset 37.3 MB still blob-API-legal). Never bulk-copy 3.8 GB.
- **Wave 5 — Cutscene/camera (~110 MB, blob-API)**
  GRE `Content/Demo/StoryMode/` 97 uassets → `production/cutscenes/reference/`
  + WH `t7_show_bank.py`/show clips wiring → `production/cutscenes/`.
  Camera tracks still need extraction from uassets — named gap.
- **Wave 6 — Customization parts (~550 MB selective, 2 files chunk)**
  GRE pakchunk0 item GLBs+textures (200 GLB/102MB + 469 webp/224MB) →
  `characters/shared-parts/`; WH `customization/parts-converted/` (138.6MB)
  → same, deduped. Skip megami-hair 81.3MB/bannon-mask 59.4MB or chunk.
- **Wave 7 — Cloth/physics reference (~35 MB, blob-API)**
  Mob Skeleton/PhysicsAsset uassets (104f/~1.4MB) + Character/Common cloth
  material instances → `production/physics/reference/`. Reference only;
  show cloth stays fitted-real-material per standing law.
- **Not waved:** western-heart `raw/` 21.4GB, roster bulk GLBs >50MB
  (chunk only Pantera leopard-king 81.6MB if show needs it), DOA clips,
  T8 xiaoyu, Tekken3Recompiled.
