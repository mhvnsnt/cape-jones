# Drawn p+0 back-left → left profile in-betweens (Dec 23) — COMPLETE 3/3

Gap y225 p+0 (back-left 3/4, eye-level) to y270 p+0 (left profile,
eye-level). Generated ONE AT A TIME (separate calls, 1280x1920), newly
drawn, identity-locked to both anchors plus approved front
cell-y0_0_p+0.png passed each call. NO warp / composite / transform.
Solid magenta background, full body fills frame height.
Process adapted from proof/drawn-p30-left/ (process_p0_left.py): magenta
flood key incl. enclosed pockets (signature mean_r>120, mean_g<12; plus
documented deviations >50px mean_r>120 and >=20px mean_r>140),
palette-locked cowl target (90,30,90), alpha restore, raw resized once
(LANCZOS) to 800x1200, mild unsharp RGB-only percent60 x3.
Enclosed pocket px keyed: y236.25: 2923, y247.5: 0, y258.75: 0.
Strict magenta-like opaque px after key (r>200, g<60, b>150): 0 / 0 / 0
(halo audit 0, semi-transparent purple px 0 all three).

y236.25 p+0 completed Dec 23 from requeued generation
raw236/media-generation-draw-one-full-body-cartoon-sup-0-21cb1483-ed6e-495b-a368-99cd6408ad6b.webp
(first call had failed `service_overloaded`). y247.5/258.75 cells were
NOT reprocessed in this lane (existing hashes preserved:
6130e4cf7c1d / f1ea77b85cd3); palette-correction.json entries merged.

Honest generation notes: y258.75 first generation REJECTED as
near-duplicate of y270 anchor (ahash16 dist 1) and redrawn once with
swapped anchor order + broader cape/far limbs; redraw used (dist 6),
reject retained in proof/drawn-p0-left/raw/ (446ea82e). Redraw background
was darker magenta-purple, flood key clean. y247.5 reads slightly
back-ward of exact halfway, so the y236.25→y247.5 step is the smallest
in the row (neighbor ahash16 dist 7, cf. y258.75→y270 dist 6) — main
delta is tan cheek width. Likeness lock: strip viewed, identity/
costume/proportions hold, monotonic back-left → profile, eyes all-white
NO pupils (y236.25/y247.5 tiny slivers, y258.75 clear). Owner verdict
on angle reads.

- y236.25 p+0 — just past back-left toward left, broad cape image-right,
  near arm image-left, narrow tan cheek sliver, tiny all-white eye
  sliver no pupil, eye-level
- y247.5 p+0 — halfway back-left to left profile (slightly back-ward),
  broad cape image-right, tan cheek/jaw band, tiny all-white eye sliver
  no pupil, eye-level
- y258.75 p+0 — nearly left profile, clear all-white eye no pupil, tan
  jaw profile, purple emblem sliver, far arm/leg visible, cape broader
  than profile anchor, eye-level

Scale lock: alpha bbox heights 1102 / 1103 / 1102 (tops 56 / 55 / 57)
vs anchors h1120 top48 — y236.25 deviation 1.61%, inside the >3%
registration threshold, so no scale registration (single resample from
raw; registration path implemented, unused).
Palette: generated cowl modes (91,28,95) / (106,28,118) / (102,26,120),
measured correction to (90,30,90), after modes (90,30,90) / (89,30,90) /
(90,30,90), semi-transparent purple px 0, halo 0.

Cells: assets/cells354-drawn/p0-left/cell-y236_25_p+0.png (38e56a8c1b02),
cell-y247_5_p+0.png, cell-y258_75_p+0.png (+ .gate.json sidecars: sources
both anchors + front, resamples 1, palette cape-current,
cowl_target [90,30,90], signed)
Strip: proof/drawn-p0-left/strip-p0-back-left-to-left.png (+ sidecar)
Proofs: proof/drawn-p0-left/proof-cell-y236_25_p+0.png,
proof-cell-y247_5_p+0.png, proof-cell-y258_75_p+0.png
Audit: proof/drawn-p0-left/audit-p0-left.json (missing: [])
Neighbor ahash16 distances: 29 / 7 / 22 / 6 — 0 identical.
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 3258.6 / 2134.1 / 2013.1, floor 400; cowl mode delta
[0,0,0] / [1,0,0] / [0,0,0]).
Clean sheet: NOT built in this lane per parent instruction (parent
integrates). No git push.

— Muse Cape
