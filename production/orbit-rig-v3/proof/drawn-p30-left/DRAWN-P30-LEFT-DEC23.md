# Drawn p+30 back-left → left profile in-betweens (Dec 23)

Gap y225 p+30 (back-left 3/4 slightly-high-angle) to y270 p+30 (left
profile slightly-high-angle). Generated ONE AT A TIME (separate calls,
1280x1920), newly drawn, identity-locked to both anchors plus approved
front cell-y0_0_p+0.png passed each call. NO warp / composite / transform.
Solid magenta #FF00FF background, full body fills frame height.
Magenta flood key incl. enclosed pockets (signature mean_r>120, mean_g<12;
plus documented deviations in process_p30_left.py: enclosed >50px
mean_r>120 per p30-back-left precedent, and >=20px mean_r>140 — fringe
dilution otherwise left visible magenta remnants; cowl-highlight enclosed
components measured <=13px and preserved). Palette-locked
PALETTE-LOCK-DEC22, cowl target (90,30,90), alpha restore, raw resized
once (LANCZOS) to 800x1200, mild unsharp RGB-only percent60 x3.
Enclosed pocket px keyed: y236.25: 52, y247.5: 72, y258.75: 0.
Magenta-like opaque px after key: 0 / 0 / 0.

Honest generation note: first y247.5 generation REJECTED (overshot to
near-profile) and redrawn once with swapped anchor order; redraw used,
reject retained in proof/drawn-p30-left/raw/ (1591ed88). Redraw reads
slightly back-ward of exact halfway. Likeness lock: strip viewed, identity/
costume/proportions hold, eyes all-white NO pupils (y236.25 none visible,
y247.5 tiny sliver, y258.75 clear), monotonic back-left → profile from
y236.25 onward. Owner verdict on angle reads.

FLAG — anchor screen-direction inconsistency: the y225 p+30 anchor faces
image-RIGHT (cape image-left, cheek/arm image-right) while y270 p+30 faces
image-LEFT. The new cells follow the y270 facing direction (face
image-left, cape image-right) so the turn reads monotonic toward profile;
consequently y225→y236.25 neighbor ahash16 distance is large (61, mirror
flip between anchor and first fill), not a drawing-drift signal. Parent/
owner may want the y225 anchor itself re-examined.

- y236.25 p+30 — just past back-left toward left, broad cape image-right,
  near arm image-left, narrow tan cheek sliver, no eye, slightly high angle
- y247.5 p+30 — halfway back-left to left profile, cape narrower but still
  broad, tan cheek/jaw band, tiny all-white eye sliver no pupil
- y258.75 p+30 — nearly left profile, clear all-white eye no pupil, tan jaw
  profile, purple diamond emblem sliver, cape narrow strip image-right

Scale lock: alpha bbox heights 1105 / 1109 / 1102 (tops 56 / 46 / 55),
all inside 1090–1120 vs anchors h1120 top48 — no scale registration needed
(registration path implemented single-resample-from-raw in the process
script, unused this batch, documented in palette-correction.json as null).
Palette: generated cowl modes (102,31,114) / (104,28,117) / (107,31,121),
measured correction to (90,30,90), after modes (90,30,90) all three,
semi-transparent purple px 0, halo 0.

Cells: assets/cells354-drawn/p30-left/cell-y236_25_p+30.png,
cell-y247_5_p+30.png, cell-y258_75_p+30.png (+ .gate.json sidecars:
sources both anchors + front, resamples 1, palette cape-current,
cowl_target [90,30,90], signed)
Strip: proof/drawn-p30-left/strip-p30-back-left-to-left.png (+ sidecar)
Proofs: proof/drawn-p30-left/proof-cell-y236_25_p+30.png,
proof-cell-y247_5_p+30.png, proof-cell-y258_75_p+30.png
Audit: proof/drawn-p30-left/audit-p30-left.json
Neighbor ahash16 distances: 61 / 21 / 50 / 4 — 0 identical.
(y258.75→y270 = 4: nearly-profile cell is very close to profile anchor,
same pattern as y213.75→y225 in p30-back-left; y247.5→y258.75 = 50 is the
big step, consistent with y247.5 reading back-ward of halfway.)
GATE PASS all three cells + strip + individual proofs (gate.py exit 0;
cell sharpness lap 833.6 / 1256.6 / 1189.8, floor 400; cowl mode delta
[0,0,0] all three).
Clean sheet: NOT built in this lane per parent instruction (parent
integrates). No git push.

— Muse Cape
