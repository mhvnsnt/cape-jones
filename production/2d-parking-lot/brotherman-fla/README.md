# BROTHERMAN Grease Pencil placement + anatomy correction — NOT APPROVED pending owner verdict (Dec 19, 2026)
Owner 14:36 CST: save front/3-4/side/back, Grease Pencil overlay on concept art place body parts better (were very off), universal feet/knees anatomy rule. 14:37-14:38: pivots never on actual FLA pieces (guide sheet with pivots OK labelled GUIDE, rig clean, pivots in rig data only).
- sheets/turnaround-{front,three-quarter,side,back}.png + turnaround-all-angles.webp
- sheets/fla-exploded-front-clean.webp regenerated clean no pivot dots; fla-exploded-front-GUIDE-pivots.webp guide only
- grease-pencil/brotherman-placement-grease-pencil.blend (Blender GP strokes over turnaround), overlay PNG, landmarks.json, make_blend.py
- rig2.py placement from GP landmarks, uniform scales only; idle toes opposite, walk/facing knees+feet same direction
- gate.py anatomy+pivot+border gate PASS; proof/poses-v2.jpg; renders/brotherman-gp-placement-anatomy-proof.mp4
Status NOT APPROVED until owner verdict.
