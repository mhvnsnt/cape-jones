# Dancers Chowder EXACT cold-open pattern (Dec 20, 2026)
Owner Dec 20 13:07 CST: use the actual patterns as in the cold open,
not random patterns; do not change the pattern under the mask or the
outfit color; pattern is consistent identity unless he orders a change.

## Root cause
Dec 20 12:44 lane changed the cold-open Chowder layer to a denser,
bigger, darker random layer (1100 ellipses, rx10-24/ry7-16, x0.80),
greying/darkening Sable white snow-leopard, Velvet yellow cheetah and
Roxie orange tiger. Rejected.

## Fix: exact cold-open layer restored, attached by default
Golden/cold-open layer exact: seed 19, count 300 scaled, rx7-16,
ry5-11, strength x0.93, screen-space Unmoving Plaid masked to outfit
only, in each rig SPEC chowder_outfit (default=True,
identity_locked=True) and render_character. Her own outfit print/color
unchanged: Velvet yellow cheetah, Roxie orange tiger, Sable white
snow-leopard. Never randomize/densify/recolor unless owner orders it.
Extracted layer asset: cold-open-exact-pattern-layer.png.
Gate: layer byte-exact vs cold-open reference all three, outside-
outfit 0, chowder_px Velvet 682 / Roxie 1122 / Sable 1413.
Proof: dancers-chowder-exact-dance.mp4, compare sheet, outfit zoom.
Status: NOT APPROVED pending owner verdict on improved version.
