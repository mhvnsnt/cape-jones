# Approved Pieces Only — Dec 25
Owner: never approved square-cropped FLA pieces; fixed shot showed arms under arms square cropped.
Audit: build_production_shot_fixed.py used assets/pieces-front 12 pieces. Those are band-sliced extracts (alpha bbox inset exactly 4px all 12; torso.png 553x442 with arms baked in) + separate upper_arm/forearm pieces on top = duplicate arms under arms. NOT approved FLA pieces. Removed from shot; do not use as rig source.
Rebuild: ONLY approved dance/episode rig exact — cape-jones-rig/pieces (Cape_Back_Main, Pelvis, Cape_Collar, Torso_Chest no arms baked, Belt_Overlay, Neck, Head_Front), cape-jones-rig/cut-limbs-v7c upper/lower/cap arm+leg, mouths-clean clean mouths. Pose/pivots/peg order exact build_applied_clip.py / Motorcycle Version 1 locked dance. 24 pieces used, hashes in proof/production-shot/approved-pieces-used.json.
Verify: contact sheet own-eyes single arm per side, no duplicate arms, no square edges; ffprobe 1280x720 24fps 288f. Caps are v7c dance builder's own joint pieces, none added.
Gate PASS != owner approval.
— Muse Cape (approved pieces only lane)
