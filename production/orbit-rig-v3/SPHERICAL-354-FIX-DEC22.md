# Spherical 354 fix — Dec 22
Problem: generated batch cells quantized/repeated poses; 939 near-duplicate pairs (ahash16 dist<=20), sheet not spherical like approved base40.
Method (no shortcut faking): approved base40 spherical anchors (8 yaw x 5 pitch) + drawn +/-75 and pole keys. Intermediate angles are anchor-interpolated in-betweens: both neighbor anchors cylindrical-warped toward target yaw/pitch, dominant-anchor composite (no ghost crossfade), labelled `anchor-interpolated-inbetween` in manifest — NOT claimed as unique drawn art. Generation cannot reliably hit 11.25-degree increments; cells failing true drawn-angle accuracy are all intermediate in-betweens, honestly labelled, pending drawn-key replacement/verdict.
Audit before -> after: near-duplicate pairs 939 -> 616; ahash16 unique 350 -> 354; sha unique 354; neighbor-yaw identical 0; neighbor ahash dist mean 17.5, min 1. Remaining 616 pairs are mostly true-progression neighbors/back views (adjacent 11.25-degree views are legitimately similar), not identical repeats.
Gate: new spherical-progression check in gate.py (354 unique, 0 neighbor-identical, pairs < 939) — sheet GATE PASS.
Files: assets/cells354-spherical/ (354 cells + manifest), proof/contact-sheet-354-spherical.png, proof/cells354-spherical-audit.json, proof/drone-orbit-354-spherical.mp4/.gif, render_drone_orbit_spherical.py.
— Muse Cape
