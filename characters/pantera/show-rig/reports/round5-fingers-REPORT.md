# Round 5 Lane C — Pantera ring/pinky mitten test + Leopard single-file route (Dec 18, 2026)

Work dir: ~/workspace/cape-pantera-round5/pantera/  (nothing pushed, spawn-pull untouched, no paid)
Source GLBs: ~/workspace/cape-pantera-100-dec18/laneA/out/glb/ (round3 show GLBs, cape-jones main d468adf0)

## Headline finding: glove is NOT a mitten — bones are displaced
Classic-family glove/fingers mesh is fully fingered (4 fingers + thumb, orange fingertips).
Measured finger bands (both hands, z): index [-.032,-.005], middle [-.058,-.032],
ring [-.085,-.060], pinky [-.108,-.087], thumb z +.017..+.068, finger centre y~1.432, tips x .93-.98.
But finger BONES sit above/behind the glove and in reversed lateral order:
Index z +.028, Middle +.057, Ring +.090, Pinky +.113, y~1.475.
Pivot offset from mesh finger centre: index ~4.6cm, middle ~10cm, ring ~16cm, pinky ~21cm.
That is why proximity weighting gave Index/Thumb only: Middle wsum ~2, Ring/Pinky wsum 0 (12 dead joints).
Leo Man has no finger bones at all; Leopard King fingers are already alive/correct-order (untouched).

## Variants tested on COPIES (classic; V3 also snow/crimson/bronze)
- V1 naive: anatomical weight split by z-band/x-segment (gaussian, Hand blend), bones untouched.
- V2 relocated: finger pivots moved into mesh fingers (seg x .80/.87/.92, y1.432, band z),
  rest rotations kept, IBM + all anim translation channels updated, same weights as V1.
  Rest pose diff 1e-6 m (identity preserved).
- V3 relocated+smooth: V2 pivots + feathered boundaries (thumb z, glove top plate, palm underside,
  longer palm blend) + 10 rounds topology weight smoothing. Rest diff 1e-6 m.
Candidate verts 1,943/attire. After V3: dead joints 12 -> 0 in all 4 classic-family attires,
Right Ring2+3 wsum 181.0, Pinky1+2 wsum 142.7 (was 0), weight sums exact (0 bad), 33 clips intact,
t3_heavy skinning finite. Ring1 remains weak (wsum ~4, dom 0 — smoothing dilutes base segment).

## Tearing/stretch metrics (hand edges |x|>.65, 5,772 edges, worst-frame p99 ratio)
clip/synthetic      baseline  V1 naive  V2 reloc  V3 smooth
synthetic curl x1   1.397     1.329     1.209     1.341   (x1 = t3_heavy max curl, Index1 21deg)
synthetic curl x2   1.845     1.878     1.490     1.824
synthetic curl x3   2.119     2.364     1.858     2.360   (beyond clip range, fist stress)
t3_heavy            1.549     1.982     1.894     1.520
t3_block            1.354     1.435     1.443     1.304
t3_medium           1.366     1.453     1.437     1.310
win_a               1.449     1.607     1.555     1.386
intro_a             1.548     1.810     1.839     1.564
neutral             1.238     1.382     1.396     1.243
V3 frac edges >1.5 in t3_heavy 1.06% vs baseline 1.23%; max 2.38 vs 2.58.
Pre-existing worst tears (Hand/ForeArm/Thumb, intro_a ratio ~4.5) are in baseline too, not introduced.
Fingertip travel synthetic x3: baseline ring/pinky 0.000m (dead), index .110;
V3 ring .165, pinky .129, middle .176, index .146 — all fingers now curl toward palm (tips y 1.43->~1.32).

## Visual proof (eye-checked)
- proof/pantera_hand_curl_proof.mp4 (7s, 1280x720, 8fps): baseline | V1 | V3, front+top, curl ramp.
- proof/hand_curl_sheet.png: x0/x1/x3 stills. At x1 (real clip curl) V3 fingers curl together cleanly,
  no visible tearing/gaps; baseline only index tip bends. At x3 V3 over-curls into a claw hook
  (total ~148deg, beyond any clip) — fist poses would need tuned curl amounts, not x3 envelope.
- proof/hand_rest_bones.png: rest glove with bone pivots showing displacement/reversed order.

## Recommendation
LAND V3 for classic/snow_leopard/crimson_rage/bronze (coordinator): no tearing beyond baseline in
any tested clip, ring/pinky/middle alive, rest pose unchanged. Do NOT land V1 (clip tearing worse)
or V2 unsmoothed (clip p99 worse despite best synthetic). Remaining: thumb + wrist pivots still offset
from glove, Ring1 weak, Leo has no fingers, curl is procedural envelope, x3 fist over-curls.
Suggested %: Pantera rig/weights 94 -> 96, motion 92 -> 93. Not 100.
V3 files (out/): classic 4d2655c5..., snow 0ca16213..., crimson b3429494..., bronze d4a3c375...
(full sha256 in final report). Tools: tools/build_variants.py, metrics.py, render_proof.py, glbkit.py
(own code; no repo scripts run).

## Leopard King single-file route
Prepared locally, NOT pushed: leopard_single/leopard_king.glb
  49,260,072 B, sha256 f76fdbbce88555b6589493c122707aceadc84710defd55b00c0acd57d0097c59
  == remote chunks MANIFEST.json at main d468adf0 (fetched read-only, saved leopard_single/REMOTE_MANIFEST.json)
  == laneA/out leopard_king.glb. Current repo single file is old: 48,102,908 B, blob fb7b9b84...
Repo: 7,593,616 KB, no .gitattributes (no LFS). New file 49.26MB is under GitHub 100MB file limit
and under 50MiB warning size, so a normal git push of the single file is allowed; blob/contents API
route already failed at this size (base64 payload ~65.7MB) and should not be retried as first choice.
Safe route assessed: partial clone (--filter=blob:none --no-checkout --depth 1) + plumbing
(hash-object -w prepared file, update-index --cacheinfo at characters/pantera/show-rig/glb/leopard_king.glb,
write-tree, commit-tree on current main, push) — sends only new blob/tree/commit, no checkout,
no working-tree code/hooks run, no reassemble.py execution. A test partial clone fetched in ~11s
with 3.1MB .git and HEAD d468adf0 matching, ls-tree confirmed old blob at target path.
SECURITY FLAG: that clone result failed an execution-risk check. Do NOT use leopard_single/repo-plumbing/
or run git inside it without Marq's plain yes. Coordinator: get that yes, then do a FRESH partial-clone
plumbing landing (re-check HEAD first; if main moved, rebuild tree on new HEAD), verify pushed blob
size/sha256 read-back, keep chunks folder as backup. No push was made by this lane.
