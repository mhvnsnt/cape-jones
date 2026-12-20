# NO CROP WINDOW LAW + JEROME WRIST STANDARD (owner Dec 20 10:14 CST)
Never put a square/invisible crop window, clip rect, or character box
around any clean-alpha character or rig, ever, unless owner says so.
When hands lift or parts move they must never crop off. Said ~100 times;
gate-enforced forever, no regression.
Method: character renders on oversized full-canvas alpha; border alpha
asserted 0 with >=40px margin on every frame incl extreme poses BEFORE
compositing; whole layer scaled to fit scene frame; positive offsets
only; scene frame is the only bounds. Negative paste, center-crop
resize, and fixed character boxes FAIL tools/rig/no_crop_window_gate.py.
Audit Dec 20: Jerome v2 finish.py FAIL (y=-70 paste, superseded by v3);
AfroBeatz v6/v7, BROTHERMAN v14/v15, intro scene v3, dancers golden
PASS (no crop patterns).
Wrist standard = Jerome (owner: wrists good flush cleanest): hand pivot
at wrist cut end, hand under forearm, FK shoulder>elbow>wrist
single-axis Euler, native/canonical hand scale measured, flush overlap,
no pinwheel pivot high in hand. Every character gated against this.
