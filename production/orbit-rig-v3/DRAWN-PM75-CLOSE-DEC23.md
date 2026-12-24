# p-75 row close — clean 202 → 226 (Dec 23)

Extreme worm's-eye row (camera far below looking up 75°) integrated in gap
order, batches of 3, via `proof/integrate_clean.py` with spec
`proof/integrate-pm75-spec.json`. All 24 drawn fills verified present
(800×1200 RGBA, each with `.gate.json` sidecar) in
`assets/cells354-drawn/pm75-*/cell-y*_p-75.png` before integrating.
p-75 row now 32/32 yaw in the clean manifest (8 anchors y0–y315 step 45
+ 24 drawn fills step 11.25). Clean count 202 → 226/354. No other rows
touched. **Pending owner verdict on all 24** — integration/gate PASS is
not approval, and the flags below (esp. the flawed back anchors and
y348.75) are owed his eye.

## Batches / sheets / gate

| Batch (p-75) | Sheet | gate.py |
|---|---|---|
| y11.25 / 22.5 / 33.75 | proof/clean-205-sheet.png | PASS (lap 5127.1) |
| y56.25 / 67.5 / 78.75 | proof/clean-208-sheet.png | PASS (lap 5233.9) |
| y101.25 / 112.5 / 123.75 | proof/clean-211-sheet.png | PASS (lap 5102.7) |
| y146.25 / 157.5 / 168.75 | proof/clean-214-sheet.png | PASS (lap 5170.0) |
| y191.25 / 202.5 / 213.75 | proof/clean-217-sheet.png | PASS (lap 5044.3) |
| y236.25 / 247.5 / 258.75 | proof/clean-220-sheet.png | PASS (lap 5120.1) |
| y281.25 / 292.5 / 303.75 | proof/clean-223-sheet.png | PASS (lap 5218.0) |
| y326.25 / 337.5 / 348.75 | proof/clean-226-sheet.png | PASS (lap 5130.5) |

Each batch was integrated and gated before the next (stop-on-FAIL; none
failed). Each with `clean-<n>-manifest.json` + sheet `.gate.json`; NEW
labels mark only the latest batch. Final clean-226 sheet viewed: p-75
row (entries 194–225) turns front → right profile → back → left profile
→ front, no side-flip, identity/palette consistent at sheet scale, huge
soles / tiny head worm's-eye read holds; the near-symmetric y135/y180/
y225 back anchors and the small-in-cell front anchors (y0/y315) are
visible as inherited steps (below). Manifest check: 226 entries, no
duplicate labels or files, p-75 entries exactly 32, pole-bottom last.

Row-wide honest notes: (1) The p-75 anchors are height-inconsistent
in-cell — y0 h790, y45 h908, y90–y270 h~1001–1009, y315 h890 — so front
fills interpolate between mismatched anchor heights and sit smaller
than side/back fills; steps flagged per gap are partly inherited.
(2) Back anchors y135, y180, y225 all read near-symmetric straight-back
(ahash16 y135↔y180 = 5, y180↔y225 = 3): there is no true turn in the
y135/y225 anchors to interpolate from/toward. Fills in the back,
back-left and left gaps were drawn to true turn geometry, so strip
steps into/out of those anchors gain or lose turn abruptly — anchor
flaw, not fill error, flagged for owner verdict (redrawn true-turn
y135/y225 anchors would sit one step beyond y146.25 / y213.75).
(3) y315 anchor reads near-front, not front-left 3/4, and large, so
turn increases y315 → y326.25 before decreasing to front.
All fills: generated one at a time, identity-locked to anchors, magenta
key, palette-locked cowl target (90,30,90), no warp/composite/transform,
each gap lane gate PASS on cells+strip+proofs (see per-gap docs in
`proof/drawn-pm75-*/`).

## Flags by gap (from proof/drawn-pm75-*/ docs, honest)

- **Front-right y11.25/22.5/33.75** (`drawn-pm75-front-right/`):
  y22.5 took 4 calls (3 snapped to y45 pose / off-scale, rejected);
  y11.25 retry overshot once (rejected), accepted barely-turned.
  Heights non-monotonic y22.5 h870 → y33.75 h859 vs interp 849 → 879,
  tops ~34px above interp; widths 687/718/723 between anchors
  w655/w760. y22.5→y33.75 step smaller than y33.75→y45.
  ahash16 neighbor 13/21/15/35.
- **Right y56.25/67.5/78.75** (`drawn-pm75-right/`): first y67.5
  rejected (too close to profile). y56.25 scale-registered ×1.0495
  (h889 → h933) and ends wider than the y45 anchor (w784 vs w760,
  boot/cape span + upscale); widths then narrow 657/608 to y90 w449.
  Top step y56.25→y67.5 (202→145) larger than other top steps.
  ahash16 neighbor 23/36/26/28; distance-from-y45 23→49→61→55 not
  monotonic (ahash artifact, strip read monotonic).
- **Back-right y101.25/112.5/123.75** (`drawn-pm75-back-right/`):
  y112.5 took 3 attempts on measured width (w611, w400 overshoot,
  w597 used). Width inversion y112.5 w597 → y123.75 w575 (22px,
  cape-corner flare) between anchors w449/w712. y101.25 cowl mode
  (90,30,89) delta [0,0,1]; y123.75 gate cowl (96,36,96) delta
  [6,6,6] — within tolerance, not exact. ahash16 29/33/12/41
  (y112.5↔y123.75 closest pair, still distinct).
- **Back y146.25/157.5/168.75** (`drawn-pm75-back/`): **anchor flaw**
  — y135↔y180 ahash16 = 5, both near-symmetric straight-back, so
  y135 → y146.25 appears to gain turn. First y146.25 rejected
  (near-repeat of anchors). y146.25 cowl cap smaller than anchors/
  other fills (corrected cowl px 1077 vs 2578/2484). y157.5→y168.75
  step small (ahash16 4). Widths 690/696/698. ahash16 24/22/4/3.
- **Back-left y191.25/202.5/213.75** (`drawn-pm75-back-left/`):
  **anchor flaw** — y180↔y225 ahash16 = 3, both near-symmetric, so
  y213.75 → y225 snaps back symmetric and loses the turn. 0 rejects.
  y202.5 cowl cap larger than anchors/other fills (2923 px vs
  1645/1657). y213.75 raw background dark magenta (mode (141,0,113))
  instead of #FF00FF — flood-keyed clean, flagged. Widths
  667/690/641. ahash16 16/28/22/35.
- **Left y236.25/247.5/258.75** (`drawn-pm75-left/`): **anchor flaw**
  — y225 reads near-symmetric straight-back, so first step gains
  turn; fills monotonic among themselves to y270 profile. 0 rejects.
  y258.75 w719 wider than both anchors (y225 w693, y270 w589; cape
  flare + near-sole span); widths 656/660/719. ahash16 35/41/39/33.
- **Front-left y281.25/292.5/303.75** (`drawn-pm75-front-left/`):
  first y303.75 rejected (too close to y292.5, dark-magenta bg).
  y281.25 far boot sole reads small; y303.75 head still turned, one
  dominant eye. Heights interpolate the anchor drop y270 h1009 →
  y315 h890 (978/949/919). Distance-from-y270 ahash16 24/41/37/60
  NOT monotonic (y303.75 cape spread). ahash16 neighbor 24/43/24/31.
- **Front y326.25/337.5/348.75** (`drawn-pm75-front/README-pm75-front.md`):
  **strongest flags in the row** — y315 anchor reads near-front (not
  3/4) and large, so turn increases into y326.25; and y348.75→y0
  anchor ahash16 = 5, silhouette close to the y0 anchor (cape/sole
  splay and scale differ in strip) — lane doc says owner verdict owed
  before counting y348.75 clean unique; integrated here per direction,
  NOT pre-approved. Widths 758→759→681→744→655 non-monotonic
  (y348.75 cape spread w744 vs interp w681, height in lock h792).
  y337.5 registered ×0.8927 (h941 → h840). Rejects: y326.25 ×2,
  y337.5 ×1, y348.75 ×1. ahash16 11/15/21/5.

## Next

Owner verdict on the 24 (sheets 205–226, strips in
`proof/drawn-pm75-*/`), y348.75 and the y135/y225/y315 anchor flaws
first. With p-75 integrated, every pitch row in the clean manifest is
32/32 yaw; remaining to 354 is owner verdicts/redraws on flagged cells
and anchors, not missing fills.

— Muse Cape
