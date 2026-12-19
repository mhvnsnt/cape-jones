# Chowder moving texture — style guide (owner direction Dec 18 21:31 CST)
Pattern stays fixed to screen/world while the shape moves through it. Owner: uncanny warmth/comfort/familiarity, especially sensual moments. Use MORE:
- Club hangout (original, GTA VI-inspired mood only): bead/velvet curtains Jones opens and walks through, curtain pattern screen-fixed while cloth parts.
- Dancers/people: animal prints and outfit patterns screen-fixed while bodies dance.
- Fancy suits: paisley/brocade screen-fixed on the cloth.
- Jewelry: grill, watch, chain, earrings — sparkly diamond pattern screen-fixed underneath, glinting as head/wrist moves.
- JEROME (new original character): Black man, diamond grill, watch, glasses, fancy suit, many different moving textures on him at once. Concept: characters/jerome/concept/jerome-concept-v1.webp. Rig next from approved concept (cut parts, measured pivots, Rig Jones 3 method).
Technique: sample pattern in screen coordinates, mask by moving shape (2D: cairo/PIL composite; 3D/Godot: screen-space UV shader). Never bake pattern to the moving UVs for these pieces.
