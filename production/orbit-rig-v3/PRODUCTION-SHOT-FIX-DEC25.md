# Production Shot Fix — Dec 25
Owner defects: square crops hips/thighs, front pivots/joints wrong, parts floating.
Root cause: builder used assets/pieces-limb-isolated band-sliced pieces (square bands at hips/thighs) instead of approved front rig assets/pieces-front clean-alpha pieces; waist rotation not propagated to shoulders/hips/neck, pelvis half-rotation, cape resize squash.
Dance/episode rig evidence: cut-limbs-v7c joint-locked rig (JOINTS-FIX-20261220: same rot_vec upper/lower, gap 0, caps at joint centres; peg order cape-back < legs < pelvis/collar/torso/belt < snapped arms < neck/head), Motorcycle Version 1 locked dance.
Fix: pieces-front 12 clean-alpha pieces, body-pivots.json joints exact, waist FK propagation all anchors, pelvis full waist, cape rotate-only no resize, layering per laws, angles segment unchanged exact assemblies.
Gate: ffprobe 1280x720 24fps 288f; joint anchors exact by FK construction; no limb-isolated/square-band pieces in builder (grep).
Verdict owed. Gate PASS != approval.
— Muse Cape (production shot fix lane)
