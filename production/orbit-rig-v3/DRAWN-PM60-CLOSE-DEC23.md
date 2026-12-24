# p-60 row close — clean 178 → 202 (Dec 23)

Extreme low-angle row (camera far below looking up 60°) integrated in gap
order, batches of 3, via `proof/integrate_clean.py` with spec
`proof/integrate-pm60-spec.json`. All 24 drawn fills verified present in
`assets/cells354-drawn/pm60-*/cell-y*_p-60.png` before integrating.
p-60 row now 32/32 yaw in the clean manifest (8 anchors y0–y315 step 45
+ 24 drawn fills step 11.25). Clean count 178 → 202/354. No other rows
touched. **Pending owner verdict on all 24** — integration/gate PASS is
not approval, and the flags below (esp. y348.75) are owed his eye.

## Batches / sheets / gate

| Batch (p-60) | Sheet | gate.py |
|---|---|---|
| y11.25 / 22.5 / 33.75 | proof/clean-181-sheet.png | PASS (lap 4982.5) |
| y56.25 / 67.5 / 78.75 | proof/clean-184-sheet.png | PASS (lap 5110.5) |
| y101.25 / 112.5 / 123.75 | proof/clean-187-sheet.png | PASS (lap 4982.4) |
| y146.25 / 157.5 / 168.75 | proof/clean-190-sheet.png | PASS (lap 5062.6) |
| y191.25 / 202.5 / 213.75 | proof/clean-193-sheet.png | PASS (lap 4933.6) |
| y236.25 / 247.5 / 258.75 | proof/clean-196-sheet.png | PASS (lap 5013.9) |
| y281.25 / 292.5 / 303.75 | proof/clean-199-sheet.png | PASS (lap 5111.6) |
| y326.25 / 337.5 / 348.75 | proof/clean-202-sheet.png | PASS (lap 5028.4) |

Each with `clean-<n>-manifest.json` + sheet `.gate.json`; NEW labels mark
only the latest batch. Final clean-202 sheet viewed: p-60 row (entries
162–193) turns monotonically front → right → back → left → front, no
side-flip, identity/palette consistent at sheet scale, huge soles /
tiny head low-angle read holds. Manifest check: 202 entries, no duplicate
labels or files, p-60 entries exactly 32.

Row-wide honest note: the p-60 anchors themselves are height-inconsistent
in-cell (y0 h932, y45/y315 h1015, y90–y270 h1120), so several fills
interpolate between mismatched anchor heights — steps flagged per gap
below are partly inherited from the anchors, not only the fills.
All fills: generated one at a time, identity-locked to anchors, magenta
key, palette-locked cowl target (90,30,90), no warp/composite/transform,
each gap lane gate PASS on cells+strip+proofs (see per-gap docs in
`proof/drawn-pm60-*/`).

## Flags by gap (from proof/drawn-pm60-*/DRAWN-*.md, honest)

- **Front-right y11.25/22.5/33.75** (`drawn-pm60-front-right/`): y11.25
  took 6 calls — 5 snapped to the y22.5 pose, rejected/archived
  superseded; accepted cell is narrower than anchors (w712) with far
  sole still diagonal. y33.75 scale-registered short of target
  (h974/top194 vs h994/top174). ahash16 neighbor 17/15/13/29.
- **Right y56.25/67.5/78.75** (`drawn-pm60-right/`): 0 rejects. y45
  anchor is a row outlier (h1015 vs fills ~1103–1110), so fills sit
  ~90px taller than the y45 anchor in-cell. Widths: y56.25 w767 wider
  than y45 anchor w736; y78.75 w592 narrower than y90 anchor w616
  (boot-sole orientation); torso narrowing monotonic. ahash16 33/46/26/21.
- **Back-right y101.25/112.5/123.75** (`drawn-pm60-back-right/`):
  cleanest gap, no rejects in final reads, monotonic profile → back.
  y112.5 cowl mode (83,29,82), delta [7,1,8] vs target — within gate
  tolerance, not exact. ahash16 23/57/27/31.
- **Back y146.25/157.5/168.75** (`drawn-pm60-back/`): first y168.75
  rejected (read as the y135 anchor itself), regen accepted. Fill cowl
  caps run smaller than anchors. y146.25→y157.5 step is small
  (ahash16 14, similar hem/soles). Scale-normalized single-resample
  (first pass heights 1091/1106/1038 → 1115/1116/1111). ahash16 26/14/42/30.
- **Back-left y191.25/202.5/213.75** (`drawn-pm60-back-left/`): y191.25
  both-anchor calls overshot to a y202.5-like read twice (rejected);
  accepted cell drawn from the y180 anchor alone with a tiny-turn spec.
  Step sizes uneven: y180→y191.25 small, y191.25→y202.5 larger,
  y202.5→y213.75 small. Fills' capes run wider than the y225 anchor.
  ahash16 9/28/31/22.
- **Left y236.25/247.5/258.75** (`drawn-pm60-left/`): first y258.75
  rejected (head/jaw pointed image-left, opposite the profile), redrawn
  facing image-right; cape broader than the y270 anchor. y247.5 has
  1 strict magenta-like opaque px (507,84). ahash16 36/47/35/34.
- **Front-left y281.25/292.5/303.75** (`drawn-pm60-front-left/`):
  first y281.25 rejected too-turned (~y292.5); accepted y281.25 line is
  softer than anchors (sharpness 1356.8 vs 3768.4/3849.7, still > floor
  400) with two small cowl-top points, and sits close to the y270 anchor
  (ahash16 7) with the big step to y292.5 (60); distance-from-y270 is
  NOT monotonic (7/65/64/68). y292.5/y303.75 silhouettes close (ahash16
  13), distinguished by chest/eyes/emblem/boot/cape. ahash16 7/60/13/18.
- **Front y326.25/337.5/348.75** (`drawn-pm60-front/README-pm60-front.md`):
  **strongest flag in the row** — y348.75→y0 anchor ahash16 = 3,
  silhouette very close to the y0 anchor (sole splay/cape/buckle differ
  in strip); lane doc says owner verdict owed before counting y348.75
  clean unique. It is integrated here per integration direction, NOT
  pre-approved. Height step y337.5 (h1056/top112) → y348.75
  (h923/top235) lands in one step (mirrors anchors' own h1015→932
  drop). y326.25 step from y315 anchor is large (ahash16 44, chest
  already fairly frontal). First y348.75 rejected (~y337.5).
  ahash16 44/24/35/3.

## Next

Owner verdict on the 24 (sheets 181–202, strips in `proof/drawn-pm60-*/`),
y348.75 first. Remaining clean gaps are the p-75 row fills + poles
(entries after p-60 in clean-202 are still anchors only).

— Muse Cape
