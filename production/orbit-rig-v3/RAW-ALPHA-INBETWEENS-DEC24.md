# Raw-alpha in-betweens — Dec 24/25

Owner law: raw clean alphas untouched as generated/approved. NO palette
correction, NO smoothing, NO resample/registration warp, NO flood-key repair,
NO crossfade. Disapproved UNUSED blocklist (assets/UNUSED-BLOCKLIST.json,
712 hashes) enforced, 0 in render.

## Method
359 path in-betweens redrawn between consecutive 360 keys
(proof/raw-ib/targets.json: pole-top, pitch rows +75..-75 with near-pole
p±82.5 interleaved, pole-bottom), identity/palette-by-prompt/scale locked,
anchor-referenced generation on solid magenta, exact 800x1200 panel crop
(or single-panel) + ONE magenta-dominance key. Nothing else touches outputs.
Quarantined tooled in-betweens (assets/inbetween-path) NOT reused — all 359
redrawn raw, including the 9 previously missing and 11 identical slots.

## Honest counts
- First full gate over 359: 114 files FAIL (61 speckle, 37 palette,
  31 sharpness, 1 edge crop; 130 FAIL lines).
- 15 gate-PASS staging candidates promoted after visual check.
- Sequential regen waves resolved remaining gate failures.
- Distinctness wave: 21 cells ahash dist<=2 to an anchor; 19 replaced
  gate-PASS + dist>2 + visually midway. ib-103 (da1/db3) and ib-316
  (da8/db1) resisted 4+ and 11 further attempts across both/A-only/B-only
  ref tactics; kept as gate-PASS flagged near-anchor cells, NOT identical.
- Exact total generation attempts across all regen children was not
  centrally logged; not invented here.
- Final full gate 2026-12-25: GATE PASS, 4,669 checks, 0 FAIL.
- Final audit proof/raw-ib/audit-359.json: 359 total, 359 distinct sha256,
  358 distinct ahash16, 0 blocklisted, 0 edge-touch, 0 ahash-identical to
  an anchor, 2 dist<=2 (ib-103, ib-316), min margin 3px.

## Render
proof/render_orbit_raw.py: exact drawn frames + holds only, zero
blend/crossfade, blocklist-asserted per file. Same spiral path/duration
as keys-only.
- 48fps primary: 3159f, 65.81s, 719 unique drawn (360 keys + 359 ib)
  = 10.92 unique/sec vs keys-only 360/65.81 = 5.47 unique/sec
- 24fps: 1580f, 65.83s, 719 unique; 16fps: 1053f, 65.81s, 719 unique
- Motion updates double keys-only at same fps/duration.

Gate PASS != owner approval. Verdict pending.
— Muse Cape (raw-alpha in-betweens lane)
