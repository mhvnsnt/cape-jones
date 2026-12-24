# Clean-354 full duplicate/perceptual audit (Dec 23)

Full pairwise audit of all 354 cells in `proof/clean-354-manifest.json`
(11 pitch rows +75…−75 × 32 yaw + 2 poles) at main head `b46e3d61`.
**No drawing/redrawing, no new cells in this lane.** Script:
`proof/audit_clean354.py`; machine-readable results:
`proof/clean-354-audit.json` (integrity, thresholds, per-row counts,
every pair dist ≤20, per-cell sha256). All rows remain pending owner
verdict except the early p+75/p+60 approvals; gate PASS is not approval.

## Method

ahash16 reused verbatim from the lane audits
(`proof/drawn-*/build_proofs.py`, byte-identical implementation in all
98 lane scripts): RGBA composited over (40,40,50,255), convert `L`,
resize 16×16 (PIL default resample), bit = pixel > mean; distance =
Hamming distance over 256 bits. All 62,481 pairs computed.

Adjacency classes: **yaw-neighbor** (same pitch, Δyaw 11.25°),
**pitch-neighbor** (same yaw, adjacent 15° pitch row — the pitch
quantization axis), **diagonal** (Δyaw 11.25° + adjacent pitch row),
**pole-adjacent** (pole vs its ±75 row), **non-adjacent** (everything
else — the real duplicate defect class).

Flag criteria, defined explicitly so the headline does not overclaim:

- **Tier 1 — not a clean unique step:** cell in any dist-0 pair.
- **Tier 2 — redraw candidate pool:** cell in any dist ≤3 pair that is
  pitch-neighbor, yaw-neighbor, or non-adjacent. Diagonal ≤3 pairs are
  reported but excluded from tier 2 (diagonal neighbours can
  legitimately silhouette-match at 16×16).
- Dist 4–20 is reported for context only. ahash16 is a coarse 16×16
  silhouette hash; mid-pitch rows legitimately produce many ≤20 pairs,
  so ≤10/≤20 counts are **not** defect counts.

## Manifest integrity — PASS

- 354 entries; rows p+75/p+60/p+45/p+30/p+15/p0/p−15/p−30/p−45/p−60/
  p−75 = 32 each, pole-top + pole-bottom = 1 each.
- No duplicate labels, no duplicate files, no missing files.
- All 354 files exist, **all 800×1200 RGBA — poles included**
  (pole-top_p+90 and pole-bottom_p-90 both 800×1200 RGBA).
- **354 distinct sha256** (no pixel/file copies anywhere).
- **343 distinct ahash16** of 354.
- Cosmetic: two labels still carry the integration ` NEW` suffix
  (`y337.5 p-45 NEW`, `y348.75 p-45 NEW`); labels otherwise unique.

## Headline honest count

- **11 dist-0 pairs, 22 cells involved, pairs mutually disjoint** —
  so at minimum **11 cells are not clean unique steps** by the
  ahash-0 criterion (one redundant side per pair; for the 9
  pitch-neighbor pairs the redundant side is the intermediate
  p±15 cell). Clean-unique ceiling by ahash16: **343/354**.
- Tier 2 (≤3, non-diagonal): **47 pairs involving 72 cells**. That is
  the redraw-candidate *pool*, not a defect count — many involved
  cells are the anchor side of a pair, and some ≤3 yaw-neighbor pairs
  are front/back/profile sectors where an 11.25° step is genuinely
  subtle at 16×16. Owner eye decides which side redraws.
- No cell is a file/pixel copy of another (354 distinct sha256);
  every dist-0 pair is two separately drawn cells whose 16×16
  silhouettes coincide.

## Pair counts by threshold and class

| dist | pairs | yaw-nbr | pitch-nbr | diagonal | pole-adj | non-adjacent | cells involved |
|---|---|---|---|---|---|---|---|
| 0 | 11 | 0 | 9 | 1 | 0 | 1 | 22 |
| ≤3 | 52 | 17 | 17 | 5 | 0 | 13 | 74 |
| ≤5 | 79 | 28 | 20 | 9 | 0 | 22 | 91 |
| ≤10 | 192 | 57 | 35 | 30 | 2 | 68 | 149 |
| ≤20 | 839 | 153 | 88 | 118 | 4 | 476 | 300 |

Per-row pair counts (pair counted in both rows it touches):

| row | ≤0 | ≤3 | ≤5 | ≤10 | ≤20 |
|---|---|---|---|---|---|
| pole-top +90 | 0 | 0 | 0 | 0 | 1 |
| p+75 | 0 | 1 | 1 | 4 | 28 |
| p+60 | 0 | 2 | 3 | 5 | 34 |
| p+45 | 0 | 1 | 2 | 13 | 139 |
| p+30 | 6 | 18 | 30 | 71 | 262 |
| p+15 | 7 | 14 | 25 | 66 | 268 |
| p0 | 2 | 10 | 21 | 60 | 229 |
| p−15 | 3 | 12 | 13 | 34 | 175 |
| p−30 | 3 | 14 | 14 | 22 | 134 |
| p−45 | 0 | 1 | 1 | 4 | 45 |
| p−60 | 0 | 2 | 2 | 6 | 42 |
| p−75 | 0 | 4 | 8 | 14 | 42 |
| pole-bottom −90 | 0 | 0 | 0 | 2 | 3 |

The ≤20 mass sits in p+30/p+15/p0/p−15/p−30 — expected: near-eye-level
silhouettes differ least at 16×16, and the mirrored-anchor convention
(below) makes cross-row mirror pairs land close. The extreme rows
(p±60, p±75) and poles are clean at every tight threshold.

## Every ahash-0 pair (11)

Pitch-quantization (intermediate cell = redundant side, redraw
candidate):

1. `y56.25 p+15` = `y56.25 p+30`
2. `y67.5 p+15` = `y67.5 p+30`
3. `y101.25 p+15` = `y101.25 p+0`
4. `y112.5 p+15` = `y112.5 p+30`
5. `y123.75 p+15` = `y123.75 p+0`
6. `y146.25 p+15` = `y146.25 p+30`
7. `y33.75 p-15` = `y33.75 p-30`
8. `y45 p-15` = `y45 p-30`
9. `y123.75 p-15` = `y123.75 p-30`

New findings beyond the close docs:

10. **Non-adjacent: `y11.25 p+30` = `y348.75 p+30`** (22.5° apart,
    both dist 1 from `y0 p+30`). The p+30 front sector is compressed:
    three cells (y348.75/y0/y11.25) span two ahash steps. At least one
    of y11.25/y348.75 p+30 is not a clean unique yaw step. This is the
    only non-adjacent dist-0 pair in the grid.
11. **Diagonal: `y315 p+15` = `y303.75 p+30`** (also dist 2 from
    `y315 p+30`, dist 2 from `y326.25 p+30`) — y315 p+15 leans steep
    and a yaw-step left, consistent with its close-doc flag.

Pairs 1–9 confirm the close-doc flags exactly (p+15 six cells,
p−15 three cells); no additional pitch-quantization dist-0 pairs
exist in p±45 or anywhere else.

## Full flagged list — tier 2 (dist ≤3, non-diagonal), grouped by row

Grouped by the intermediate/candidate row where one side is p±15/p±45,
else by the pair's row. Redraw candidate = intermediate-row cell for
pitch-neighbor pairs; for yaw-neighbor/non-adjacent pairs the owner
picks the side (anchor flaws noted below).

### p+75 (1)
| dist | class | a | b |
|---|---|---|---|
| 1 | yaw-neighbor | y123.75 p+75 | y135 p+75 |

### p+60 (1)
| dist | class | a | b |
|---|---|---|---|
| 3 | yaw-neighbor | y0 p+60 | y11.25 p+60 |

### p+45 (1)
| dist | class | a | b |
|---|---|---|---|
| 3 | pitch-neighbor | y202.5 p+60 | y202.5 p+45 |

### p+30 (8)
| dist | class | a | b |
|---|---|---|---|
| 0 | non-adjacent | y11.25 p+30 | y348.75 p+30 |
| 1 | yaw-neighbor | y0 p+30 | y11.25 p+30 |
| 1 | yaw-neighbor | y0 p+30 | y348.75 p+30 |
| 1 | non-adjacent | y135 p+30 | y236.25 p+30 |
| 2 | yaw-neighbor | y303.75 p+30 | y315 p+30 |
| 2 | non-adjacent | y303.75 p+30 | y326.25 p+30 |
| 3 | non-adjacent | y258.75 p+30 | y281.25 p+0 |
| 3 | non-adjacent | y270 p+30 | y281.25 p+0 |

(`y135 p+30` = `y236.25 p+30` dist 1 is the mirrored p+30 back sector
matching its own mirror yaw — see convention summary. The y258.75/
y270 p+30 ↔ y281.25 p+0 pairs are the same mirror effect across rows.)

### p+15 (11)
| dist | class | a | b |
|---|---|---|---|
| 0 | pitch-neighbor | y101.25 p+15 | y101.25 p+0 |
| 0 | pitch-neighbor | y112.5 p+30 | y112.5 p+15 |
| 0 | pitch-neighbor | y123.75 p+15 | y123.75 p+0 |
| 0 | pitch-neighbor | y146.25 p+30 | y146.25 p+15 |
| 0 | pitch-neighbor | y56.25 p+30 | y56.25 p+15 |
| 0 | pitch-neighbor | y67.5 p+30 | y67.5 p+15 |
| 1 | pitch-neighbor | y270 p+30 | y270 p+15 |
| 1 | pitch-neighbor | y90 p+30 | y90 p+15 |
| 2 | pitch-neighbor | y315 p+30 | y315 p+15 |
| 3 | pitch-neighbor | y157.5 p+30 | y157.5 p+15 |
| 3 | pitch-neighbor | y90 p+15 | y90 p+0 |

### p0 (4)
| dist | class | a | b |
|---|---|---|---|
| 2 | yaw-neighbor | y0 p+0 | y11.25 p+0 |
| 2 | yaw-neighbor | y180 p+0 | y191.25 p+0 |
| 3 | yaw-neighbor | y213.75 p+0 | y225 p+0 |
| 3 | yaw-neighbor | y33.75 p+0 | y45 p+0 |

### p−15 (10)
| dist | class | a | b |
|---|---|---|---|
| 0 | pitch-neighbor | y123.75 p-15 | y123.75 p-30 |
| 0 | pitch-neighbor | y33.75 p-15 | y33.75 p-30 |
| 0 | pitch-neighbor | y45 p-15 | y45 p-30 |
| 1 | yaw-neighbor | y33.75 p-15 | y45 p-15 |
| 1 | pitch-neighbor | y56.25 p-15 | y56.25 p-30 |
| 2 | non-adjacent | y315 p-15 | y33.75 p-30 |
| 2 | non-adjacent | y33.75 p-15 | y315 p-15 |
| 3 | non-adjacent | y270 p-15 | y101.25 p-30 |
| 3 | non-adjacent | y315 p-15 | y45 p-30 |
| 3 | non-adjacent | y45 p-15 | y315 p-15 |

(The y315/y33.75/y45 cross pairs are mirror-yaw matches — 360−315=45 —
direct evidence of the split mirrored convention in this row.)

### p−30 (5)
| dist | class | a | b |
|---|---|---|---|
| 1 | yaw-neighbor | y0 p-30 | y11.25 p-30 |
| 1 | yaw-neighbor | y33.75 p-30 | y45 p-30 |
| 2 | yaw-neighbor | y213.75 p-30 | y225 p-30 |
| 3 | yaw-neighbor | y258.75 p-30 | y270 p-30 |
| 3 | yaw-neighbor | y315 p-30 | y326.25 p-30 |

### p−45 (1)
| dist | class | a | b |
|---|---|---|---|
| 2 | pitch-neighbor | y202.5 p-45 | y202.5 p-60 |

### p−60 (1)
| dist | class | a | b |
|---|---|---|---|
| 3 | yaw-neighbor | y0 p-60 | y348.75 p-60 |

### p−75 (4)
| dist | class | a | b |
|---|---|---|---|
| 2 | non-adjacent | y135 p-75 | y168.75 p-75 |
| 3 | non-adjacent | y157.5 p-75 | y180 p-75 |
| 3 | yaw-neighbor | y168.75 p-75 | y180 p-75 |
| 3 | non-adjacent | y180 p-75 | y225 p-75 |

Diagonal ≤3 (reported, not tier 2): `y303.75 p+30`=`y315 p+15` dist 0;
`y33.75 p-15`/`y45 p-30` and `y45 p-15`/`y33.75 p-30` dist 1;
`y258.75 p+15`/`y270 p+0` and `y326.25 p+30`/`y315 p+15` dist 2.

Known near-dup flags from close docs, confirmed: `y348.75 p+30` dist 1
vs y0 (above), `y348.75 p-60` dist 3 vs y0 (above), `y348.75 p-75`
dist 5 vs `y0 p-75` (yaw-neighbor, just outside tier 2). Pole
separation: pole-top's nearest cell is `y0 p+75` at dist 20 (healthy);
pole-bottom's nearest are `y11.25 p-75` dist 8, `y348.75 p-75` dist
10, `y0 p-75` dist 11 — the bottom pole already sits close to the
p−75 front sector.

## Mirrored-convention + anchor-flaw summary (from close docs)

- **p+30 back sector mirrored** vs p0/p+60: y123.75, y135, and all of
  y202.5/213.75/225 carry swapped prominent-arm/cape sides. p+15 and
  p+45 fills follow p0/p+60 orientation, so pitch steps into p+30 read
  large (ahash 48–79) there. Audit corroboration: `y135 p+30` matches
  its mirror yaw `y236.25 p+30` at dist 1.
- **p−30 mirrored vs p0 across most sectors** (front y22.5, front-right,
  back-right, back, back-left2, left, front-left, front-left2, front2).
  **p−15 split the difference**: front-right/back/back-right cells
  follow p−30 orientation; front y22.5, back-left2, left, front-left,
  front-left2, front2 follow p0. The row has no uniform convention
  until the owner rules which side the negative rows carry; pitch
  steps flip side at one boundary or the other. Audit corroboration:
  mirror-yaw dist 2–3 pairs between p−15 front-left and p−30
  front-right cells (table above).
- **p−45** inherits the same mirrored-anchor problem (close doc);
  audit shows p−45 itself is otherwise clean (1 tier-2 pair:
  y202.5 dist 2 vs p−60).
- **p−75 anchor flaws**: y135/y180/y225 anchors all read near-symmetric
  straight-back (y180↔y225 dist 3, y135↔y180 dist 5, y135↔y168.75
  dist 2 non-adjacent) — no true turn in the y135/y225 anchors for
  fills to interpolate from; y315 anchor reads near-front and large,
  so turn increases y315→y326.25 before decreasing. Anchors also
  height-inconsistent in-cell (y0 h790 … y90–y270 h~1001–1009).
- **p−60 anchors height-inconsistent** (y0 h932, y45/y315 h1015,
  y90–y270 h1120); fills interpolate mismatched heights.
- **Steep/shallow leans** (not duplicates, owner-eye items): p+15
  y11.25/y315/y326.25 steep, y22.5/y292.5 shallow; p+45 y56.25 steep,
  y202.5 dist 3 to p+60; p−15 right/left sectors shallow toward p0,
  front-right steep toward p−30; p−45 y202.5/y213.75 near p−60
  (dist 2/6), y78.75 −5.7% scale. Full per-cell list in
  `DRAWN-*-CLOSE-DEC23.md`.

## PROPOSAL — +6 cells to reach 360 — OWNER VERDICT REQUIRED, NOT DRAWN

The owner's 360 target needs 6 cells beyond the 354 grid; the exact
+6 spec is **not owner-approved**. Nothing below is drawn or counted.
Proposal: symmetric near-pole rings at p±82.5 (halfway between the
±75 rows and the poles), 3 yaw each at 120° spacing, identity-locked
to the pole + nearest p±75 cells:

| proposed label | anchors |
|---|---|
| y0 p+82.5 | pole-top_p+90 + y0 p+75 |
| y120 p+82.5 | pole-top_p+90 + y112.5/y123.75 p+75 |
| y240 p+82.5 | pole-top_p+90 + y236.25/y247.5 p+75 |
| y0 p-82.5 | pole-bottom_p-90 + y0 p-75 |
| y120 p-82.5 | pole-bottom_p-90 + y112.5/y123.75 p-75 |
| y240 p-82.5 | pole-bottom_p-90 + y236.25/y247.5 p-75 |

Honest caveats for the verdict: (1) the top gap justifies it —
pole-top's nearest cell is dist 20 away, the largest pole gap in the
grid; (2) the bottom is riskier — pole-bottom already sits dist 8–11
from the p−75 front sector, so p−82.5 cells (esp. y0) may
pitch-quantize against pole-bottom/p−75 exactly like the p±15 cells
did, and would need the same ahash-0 gate before counting; (3) yaw
120/240 have no exact p±75 anchor (anchors at 112.5/123.75 and
236.25/247.5), so those four cells lock to a yaw pair + pole. If the
owner prefers, alternatives are 6 top-only cells (p+82.5 × 6 yaw
step 60) or a different split — owner's call, not drawn either way.

— Muse Cape
