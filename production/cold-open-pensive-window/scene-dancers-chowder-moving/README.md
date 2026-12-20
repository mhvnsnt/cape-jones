# Dancers Chowder MOVING pattern on clothes (Dec 20, 2026)
Owner Dec 20 14:46 CST: "it has to be the moving pattern like the chowder
patterns of what's on their clothes... keeping all their shadows and line
work... You're not making it move like the chowder patterns."

## Root cause of the miss
The print was BAKED into the torso art, so it moved with the body. The
screen-space layer on top was only a x0.93 darkening, invisible. That is
not Chowder. Chowder Unmoving Plaid: pattern fixed in screen space,
character moves through it, pattern slides across the clothes.

## Fix, in every dancer rig (attached to model, default on)
render_character now, by default:
1. Clean plate: baked print pixels (darker than local median of outfit)
   replaced by the local base colour, so outfit base colour, cel shadow
   gradient, ink linework, straps and trim stay exactly as drawn.
2. Identity print laid in SCREEN coordinates, masked to outfit only:
   Velvet dark-brown cheetah spots on yellow, Roxie near-black tiger
   stripes on orange, Sable grey snow-leopard spots on white. Seed 19,
   uniform jittered-grid density so the print reads everywhere.
3. Print shaded by the clean plate, so cel shadow stays over the print.
Identity pattern/colour never randomizes or changes unless owner orders.
Scenes compositing a sub-canvas pass
spots=chowder_pattern(final_canvas)[y0:y1, x0:x1] so the pattern stays
fixed to the final frame, never glued to the character.

## Gate (proof/gate.json)
Pattern layer byte-identical across pelvis travel -110/0/+110 while
outfit centroid travels 171-202px; pattern-on-outfit 1,632-6,530px;
changes outside outfit mask = 0px all girls all frames. Velvet baked
dark-print remnant outside pattern: 14-18px vs 393-410px before.
Proof: dancers-chowder-moving-dance.mp4 (dance + side-to-side travel,
pattern does not travel), slide-grid strip, zoom outfits.
Status: NOT APPROVED pending owner verdict.
