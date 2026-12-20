# Pantera all6 in scene — no square crop (fixed 2026-12-20)

Mars 2026-12-20: previous "no square crop" version still showed crop windows / bodies cut off. He was right.

Root cause, verified frame by frame: the source grid render itself is cropped. Intro frames walk in cut at cell edges, heavy/win poses cut at cell right/top edges. Only walk segment frames 21-48 (of 94) are fully uncropped for all six attires.

This fixed clip uses ONLY those uncropped frames, flood-fill keyed (no window/box), all six full bodies in one parking-lot scene with margins on every edge, no burn-in labels. 1280x720, 12fps, 56 frames (walk loop x2), 4.67s.

Honest limit: full intro/heavy/win all6 in scene needs re-render from the six GLB rigs + move clips. Those GLBs (classic/snow/crimson/bronze/leo/leopard) and Tekken move pack are NOT in this repo — round7/8 builders point to another account's disc (cape-pantera-round7/8, laneA). Bannon-game has only pantera_attire03_2k26rig.glb, no animations. Push those rigs/moves to repo and re-render wide, no cell crop, per NO-SQUARE-CROP rule.
