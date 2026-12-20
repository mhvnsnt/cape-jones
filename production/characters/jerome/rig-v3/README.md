# Jerome rig v3 — NO CROP WINDOW, NOT APPROVED
Owner Dec 20 10:14 CST: Jerome wrists good and flush, cleanest, sets the
wrist standard for all characters. Square/invisible crop window around
him banned forever, any character, never again (said ~100 times).
Rig art/pivots unchanged from v2. Only fix: render pipeline.
Root cause v2: finish.py pasted 540x840 character at y=-70 into 720
canvas, cropping head/hands/feet. v3: oversized full-canvas alpha
2400x2000, border alpha asserted 0, margin >=40px (measured min 316px
over 69 frames incl arms-up/out/split extremes) before composite; whole
layer scaled to fit scene frame, positive offsets only, no character
box, no clip rect. Gate proof/gate-v3-nocrop.json PASS.
Wrist standard (Jerome): hand pivot at wrist cut end (front space
wrist_r 142,598 / wrist_l 438,598), hand under forearm, FK
shoulder>elbow>wrist single-axis Euler, native hand scale, flush
overlap. All characters measured against this.
Proof renders/jerome-rig-v3-nocrop-proof.mp4, proof/poses-v3-nocrop.jpg,
proof/zoom-wrists-v3.jpg. Concept sheet v3 NOT APPROVED, rig NOT
APPROVED pending owner verdict. v2 render SUPERSEDED (crop window).
